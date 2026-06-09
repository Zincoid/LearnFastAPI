from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from fastapi.params import Path, Query
from fastapi.responses import HTMLResponse, FileResponse

from P0_FastAPI基础.orm import init_db, UserBase
from P0_FastAPI基础.test import router as test_router


##########################  初始化  ##########################

# @app.on_event("startup")
# async def startup():
#     await init_db()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

########################## 创建应用 ##########################

"""
This is a simple FastAPI application.
"""
app = FastAPI(lifespan=lifespan)
app.include_router(test_router)

@app.get("/")
async def root():
    return {"message": "Hello FastAPI"}

########################## 响应类型 ##########################

@app.get("/json")
async def json():
    return {"message": "Hello Json"}

@app.get("/html", response_class=HTMLResponse)
async def html():
    return """
    <html>
        <head>
            <title>FastAPI</title>
        </head>
        <body>
            <h1>Hello FastAPI</h1>
        </body>
    </html>
    """

@app.get("/file")
async def file():
    return FileResponse("static/video.mp4")

@app.get("/custom", response_model=UserBase)
async def custom():
    return {"username": "admin", "password": "password"}

########################## 请求方式 ##########################

@app.get("/path_test/{data_1}/{data_2}")
async def path_test(data_1: int = Path(..., gt=0, le=100, description="路径参数1"),  # ... 代表无默认值必填
                    data_2: str = Path(..., min_length=1, max_length=10, description="路径参数2")):
    return {"int": data_1, "str": data_2}

@app.get("/query_test")
async def query_test(data_1: int = Query(1, gt=0, le=100, description="查询参数1"),  # 1 代表默认值
                     data_2: str = Query(..., min_length=1, max_length=10, description="查询参数2")):
    return {"int": data_1, "str": data_2}

@app.post("/post_test")
async def post_test(user: UserBase):
    return {"user": user}

########################## 异常处理 ##########################

@app.get("/exception")
async def exception(error: bool = Query(False)):
    if error:
        raise HTTPException(status_code=404, detail="Custom HTTPException")
    return {"message": "Success"}

##########################  中间件  ##########################

@app.middleware("http")  # 后
async def middleware_1(request, call_next):
    print("[Middleware 1] Start")
    response = await call_next(request)
    print("[Middleware 1] End")
    return response

@app.middleware("http")  # 先
async def middleware_2(request, call_next):
    print("[Middleware 2] Start")
    response = await call_next(request)
    print("[Middleware 2] End")
    return response

########################## 依赖注入 ##########################

async def func_dependency(a: int = Query(0), b: int = Query(0)):
    return a + b

@app.get("/func_1")
async def func_1(c = Depends(func_dependency)):
    return {"res": c}

@app.get("/func_2")
async def func_2(c = Depends(func_dependency)):
    return {"res": c}
