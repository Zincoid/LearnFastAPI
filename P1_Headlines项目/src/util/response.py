from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def success(message: str = "success", data: Any = None):
    content = {
        "code": 200,
        "message": message,
        "data": data
    }
    # 转换任何 FastAPI/Pydantic/ORM 对象为 JSON
    # jsonable_encoder: 用于将对象转换为可 JSON 序列化的字典格式
    return JSONResponse(content=jsonable_encoder(content))

    # 直接返回 content FastAPI 内部会自动使用 jsonable_encoder 处理响应数据
    # return content
