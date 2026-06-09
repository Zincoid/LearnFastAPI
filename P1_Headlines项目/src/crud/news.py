from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.model.news import Category, News


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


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
    return result.rowcount > 0 if hasattr(result, "rowcount") else False
