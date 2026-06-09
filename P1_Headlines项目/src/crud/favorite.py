from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.model.favorite import Favorite
from P1_Headlines项目.src.model.news import News


async def check_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    """
    检查新闻收藏状态
    """
    stmt = select(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.news_id == news_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None


async def add_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    """
    添加新闻收藏
    """
    favorite = Favorite(user_id=user_id, news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite


async def remove_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    """
    取消新闻收藏
    """
    stmt = delete(Favorite).where(
        Favorite.user_id == user_id,
        Favorite.news_id == news_id
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def get_list(
        db: AsyncSession,
        user_id: int,
        skip: int,
        limit: int
):
    """
    获取新闻收藏列表
    """
    stmt = (
        select(News, Favorite.created_at.label("favorite_time"), Favorite.id.label("favorite_id"))  # 同名列别名
        .join(Favorite, Favorite.news_id == News.id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.all()  # [(News对象, 收藏时间, 收藏ID), ...]


async def get_total(
        db: AsyncSession,
        user_id: int
):
    """
    获取新闻收藏总数
    """
    stmt = select(func.count(Favorite.id)).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def clear_favorite(
        db: AsyncSession,
        user_id: int
):
    """
    清空新闻收藏
    """
    stmt = delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount | 0
