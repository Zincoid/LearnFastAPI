from typing import Any, Optional

from P1_Headlines项目.src.config.cache_conf import get_json_cache, set_cache


CATEGORIES_KEY = "news:categories"
LIST_KEY = "news:list:{category_id}:{skip}:{limit}"


# 获取新闻分类缓存
async def get_categories_cache():
    return await get_json_cache(CATEGORIES_KEY)


# 写入新闻分类缓存
# 过期时间视数据稳定度而定 - 分类/配置: 7200s; 列表: 600s; 详情: 1800s; 验证码: 120s
# 设置不同时间防止同时过期造成缓存雪崩
async def set_categories_cache(categories: list[dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORIES_KEY, categories, expire)


# 获取新闻列表缓存
async def get_list_cache(category_id: Optional[int], skip: int, limit: int):
    return await get_json_cache(
        LIST_KEY.format(
            category_id=category_id if category_id else 'all',
            skip=skip,
            limit=limit
        )
    )


# 写入新闻列表缓存
async def set_list_cache(category_id: Optional[int], skip: int, limit: int, data: list[dict[str, Any]], expire: int = 600):
    return await set_cache(
        LIST_KEY.format(
            category_id=category_id if category_id else 'all',
            skip=skip,
            limit=limit
        ),
        data,
        expire
    )
