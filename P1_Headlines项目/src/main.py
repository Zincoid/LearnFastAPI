from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.middleware.cors import CORSMiddleware

from P1_Headlines项目.src.router import news, users, favorite, history
from P1_Headlines项目.src.util.exception import http_exception_handler, integrity_error_handler, \
    sqlalchemy_error_handler, general_exception_handler

app = FastAPI()

# 注册异常处理器
app.add_exception_handler(HTTPException, http_exception_handler)  # 业务
app.add_exception_handler(IntegrityError, integrity_error_handler)  # 数据完整性约束
app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)  # 数据库
app.add_exception_handler(Exception, general_exception_handler)  # 全局

# 注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)

# 注册中间件
origins = [
    "*"  # 前端访问地址
]
app.add_middleware(
    CORSMiddleware,  # CORS中间件
    allow_origins=origins,  # 允许访问源
    allow_credentials=True,  # 允许Cookie
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有请求头
)


@app.get("/")
async def root():
    return {"message": "Hello Headlines"}

