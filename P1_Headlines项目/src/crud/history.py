from datetime import datetime

from sqlalchemy import delete, select, func
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.model.history import History
from P1_Headlines项目.src.model.news import News


async def add_history(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    """
    添加历史记录
    """
    stmt = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    existing_history = result.scalar_one_or_none()
    if existing_history:
        existing_history.view_time = datetime.now()
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    history = History(user_id=user_id, news_id=news_id)
    db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def get_list(
        db: AsyncSession,
        user_id: int,
        offset: int,
        limit: int
):
    """
    获取历史记录列表
    """
    stmt = (
        select(News, History.view_time.label("view_time"), History.id.label("history_id"))
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.all()


async def get_total(
        db: AsyncSession,
        user_id: int,
):
    """
    获取历史记录总数
    """
    stmt = select(func.count(History.id)).where(History.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one()


async def remove_history(
        db: AsyncSession,
        user_id: int,
        history_id: int
):
    """
    删除历史记录
    """
    stmt = delete(History).where(History.user_id == user_id, History.id == history_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def clear_history(
        db: AsyncSession,
        user_id: int
):
    """
    清空历史记录
    """
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount | 0
