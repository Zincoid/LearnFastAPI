from fastapi import Header, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.crud import users as users_crud
from P1_Headlines项目.src.config.db_conf import get_db


security_scheme = HTTPBearer(
    scheme_name="Token",
    description="请输入Token [格式: Bearer]"
)


async def get_current_user(
        # authorization: str = Header(..., alias="Authorization"),
        credentials: HTTPAuthorizationCredentials = Security(security_scheme),
        db: AsyncSession = Depends(get_db)
):
    token = credentials.credentials  # authorization[7:]
    user = await users_crud.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="令牌无效")
    return user
