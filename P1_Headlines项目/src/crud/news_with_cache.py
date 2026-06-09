from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.cache import news as news_cache
from P1_Headlines项目.src.model.news import Category, News
from P1_Headlines项目.src.schema.base import NewsBase


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    cache = await news_cache.get_categories_cache()
    if cache:
        # return cache
        return [Category(**item) for item in cache]
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()
    if categories:
        await news_cache.set_categories_cache(jsonable_encoder(categories))
    return categories


async def get_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    cache = await news_cache.get_list_cache(category_id, skip, limit)
    if cache:
        # return cache
        return [News(**item) for item in cache]
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    data = result.scalars().all()
    if data:
        await news_cache.set_list_cache(category_id, skip, limit, jsonable_encoder(data))
        # dict_data = [NewsBase.model_validate(item).model_dump(mode="json", by_alias=False) for item in data]
        # await news_cache.set_list_cache(category_id, skip, limit, dict_data)
    return data


async def get_total(db: AsyncSession, category_id: int):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_news(db: AsyncSession, news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):
    stmt = (
        select(News)
        .where(News.category_id == category_id, News.id != news_id)
        .order_by(News.views.desc(),News.publish_time.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    # return result.scalars().all()
    return [{
        "id": news.id,
        "title": news.title,
        "image": news.image,
        "author": news.author,
        "publishTime": news.publish_time
    } for news in result.scalars().all()]


async def increase_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    # await db.commit()  # 立即提交
    return result.rowcount > 0
