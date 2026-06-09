import json

import redis.asyncio as redis


REDIS_HOST = "172.23.80.1"
REDIS_PORT = 6379
REDIS_DB = 0


redis_client = redis.Redis(
    host=REDIS_HOST,  # Redis 主机地址
    port=REDIS_PORT,  # Redis 端口号
    db=REDIS_DB,  # 数据库编号 (0~15)
    decode_responses=True  # 将字节数据解码为字符串
)

"""
# 缓存操作

# setex 设置缓存(指定过期时间)
- key: str
- expire: int(秒)
- value: str

# get 获取缓存(不存在返回None)
- key: str

# delete 删除缓存
- key: str

# exists 检查缓存是否存在
- key: str
"""

# 自定义设置/读取方法

# 读取 字符串
async def get_str_cache(key: str) -> str | None:
    try:
        data = await redis_client.get(key)
        if data:
            print(f"[Redis] 缓存命中: {key}")
        return data
    except Exception as e:
        print(f"[Redis] 获取缓存失败(Str): {e}")
        return None

# 读取 列表/字典
async def get_json_cache(key: str) -> list | dict | None:
    try:
        value = await redis_client.get(key)
        if value:
            print(f"[Redis] 缓存命中: {key}")
            return json.loads(value)
        return None
    except Exception as e:
        print(f"[Redis] 获取缓存失败(Json): {e}")
        return None

# 设置
async def set_cache(key: str, value: str | list | dict, expire: int = 3600) -> bool:
    try:
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)
        ok = await redis_client.setex(key, expire, value)
        if ok:
            print(f"[Redis] 写入缓存: {key}, expire={expire}")
        return ok
    except Exception as e:
        print(f"[Redis] 写入缓存失败: {e}")
        return False
