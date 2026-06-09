from datetime import datetime

from pydantic import BaseModel, Field
from sqlalchemy import DateTime, func, String, Integer, Float
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.testing.schema import mapped_column


##########################  普通数据类  ##########################

class UserBase(BaseModel):
    id: int = Field(None, description="用户ID")
    username: str = Field(..., min_length=1, max_length=10, description="用户名")
    password: str = Field(..., min_length=1, max_length=10, description="密码")

##########################  ORM数据类  ##########################

class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), default=func.now(), comment="创建时间")
    update_time: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), default=func.now(), onupdate=func.now(), comment="修改时间")

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True, comment="用户ID")
    username: Mapped[str] = mapped_column(String(255), comment="用户名")
    password: Mapped[str] = mapped_column(String(255), comment="密码")

class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True, comment="物品ID")
    name: Mapped[str] = mapped_column(String(255), comment="物品名")
    price: Mapped[float] = mapped_column(Float, comment="单价")
    stock: Mapped[int] = mapped_column(Integer, comment="存量")

########################  数据库引擎与工厂  ########################

ASYNC_DATABASE_URL = "mysql+aiomysql://root:root@172.23.80.1:3306/learn_fast_api?charset=utf8"

orm_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,  # 打印SQL日志
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
)

AsyncSessionLocal = async_sessionmaker(  # 异步会话工厂
    bind=orm_engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后会话不过期 不重查数据库
)

##########################   工具方法   ##########################

async def init_db():
    async with orm_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()
