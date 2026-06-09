import uuid
from datetime import datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.model.users import User, UserToken
from P1_Headlines项目.src.schema.users import UserUpdateRequest, UserUpdatePasswordRequest
from P1_Headlines项目.src.util import security


async def get_user_by_username(db: AsyncSession, username: str):
    """
    查询用户 (根据用户名)
    """
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int):
    """
    查询用户 (根据用户ID)
    """
    return await db.get(User, user_id)


async def create_user(db: AsyncSession, username: str, password: str):
    """
    创建用户
    """
    encoded_password = security.encode_password(password)
    user = User(username=username, password=encoded_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)  # 读回最新数据
    return user


async def create_token(db: AsyncSession, user_id: int):
    """
    创建用户
    """
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    stmt = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(stmt)
    existing_token = result.scalar_one_or_none()
    if existing_token:
        existing_token.token = token
        existing_token.expires_at = expires_at
    else:
        new_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(new_token)
    return token


async def get_user_by_token(db: AsyncSession, token: str):
    """
    查询用户 (根据Token)
    """
    stmt = select(UserToken).where(UserToken.token == token)
    result = await db.execute(stmt)
    user_token = result.scalar_one_or_none()
    if not user_token or user_token.expires_at < datetime.now():
        return None
    stmt = select(User).where(User.id == user_token.user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_user(db: AsyncSession, user_id: int, req_data: UserUpdateRequest):
    """
    更新用户信息
    """
    stmt = update(User).where(User.id == user_id).values(**req_data.model_dump(exclude_none=True, exclude_unset=True))  # pydantic 模型转字典
    result = await db.execute(stmt)
    await db.commit()
    if result.rowcount == 0:
        return None
    user = await get_user_by_id(db, user_id)
    return user


async def update_password(db: AsyncSession, user_id: int, req_data: UserUpdatePasswordRequest):
    """
    修改用户密码
    """
    user = await get_user_by_id(db, user_id)
    if not user:
        return False
    if not security.verify_password(req_data.old_password, user.password):
        return False
    user.password = security.encode_password(req_data.new_password)
    db.add(user)  # 由 SQLAlchemy 接管对象 规避 Session 过期或关闭导致不能提交的问题
    await db.commit()
    await db.refresh(user)
    return True
