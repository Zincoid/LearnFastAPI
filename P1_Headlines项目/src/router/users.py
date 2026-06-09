from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.config.db_conf import get_db
from P1_Headlines项目.src.crud import users as users_crud
from P1_Headlines项目.src.model.users import User
from P1_Headlines项目.src.schema.users import UserRequest, UserAuthResponse, UserInfoResponse, UserUpdateRequest, \
    UserUpdatePasswordRequest
from P1_Headlines项目.src.util import security, response, auth


router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("/register")
async def register(
        req_data: UserRequest,
        db: AsyncSession = Depends(get_db)
):
    """
    用户注册
    """
    existing_user = await users_crud.get_user_by_username(db, req_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    created_user = await users_crud.create_user(db, req_data.username, req_data.password)
    token = await users_crud.create_token(db, created_user.id)
    # return {
    #     "code": 200,
    #     "message": "用户注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": created_user.id,
    #             "username": created_user.username,
    #             "bio": created_user.bio,
    #             "avatar": created_user.avatar
    #         }
    #     }
    # }
    res_data = UserAuthResponse(token=token, userInfo=UserInfoResponse.model_validate(created_user))
    return response.success(message="用户注册成功", data=res_data)


@router.post("/login")
async def login(
        req_data: UserRequest,
        db: AsyncSession = Depends(get_db)
):
    """
    用户登录
    """
    existing_user = await users_crud.get_user_by_username(db, req_data.username)
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
    if not security.verify_password(req_data.password, existing_user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="密码错误")
    token = await users_crud.create_token(db, existing_user.id)
    res_data = UserAuthResponse(token=token, userInfo=UserInfoResponse.model_validate(existing_user))
    return response.success(message="用户登录成功", data=res_data)


@router.get("/info")
async def get_info(
        user: User = Depends(auth.get_current_user)
):
    """
    获取用户信息
    """
    return response.success(message="用户信息获取成功", data=UserInfoResponse.model_validate(user))


@router.put("/update_info")
async def update_info(
        req_data: UserUpdateRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    更新用户信息
    """
    updated_user = await users_crud.update_user(db, user.id, req_data)
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="信息更新失败")
    return response.success(message="用户信息更新成功", data=UserInfoResponse.model_validate(updated_user))

@router.put("/update_password")
async def update_password(
        req_data: UserUpdatePasswordRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    修改用户密码
    """
    updated = await users_crud.update_password(db, user.id, req_data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="密码修改失败")
    return response.success(message="用户密码修改成功")
