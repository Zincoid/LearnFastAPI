from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.params import Query, Path
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.config.db_conf import get_db
from P1_Headlines项目.src.crud import news_with_cache as news_crud  # 带缓存CRUD


router = APIRouter(prefix="/api/news", tags=["news"])  # tags: ApiDoc分组标签


@router.get("/categories")
async def get_categories(
        skip: int = 0,
        limit: int = 100,
        db: AsyncSession = Depends(get_db)
):
    """
    获取新闻分类
    """
    categories = await news_crud.get_categories(db, skip, limit)
    return {
        "code": 200,
        "message": "新闻分类获取成功",
        "data": categories
    }


@router.get("/list")
async def get_list(
        category_id: int = Query(..., alias="categoryId", title="新闻分类ID"),
        page: int = Query(1, gt=0, title="页码"),
        page_size: int = Query(10, gt=0, le=100, alias="pageSize", title="每页数量"),
        db: AsyncSession = Depends(get_db)
):
    """
    获取新闻列表
    """
    offset = (page - 1) * page_size
    news_list = await news_crud.get_list(db, category_id, offset, page_size)
    total = await news_crud.get_total(db, category_id)
    return {
        "code": 200,
        "message": "新闻列表获取成功",
        "data": {
            "total": total,
            "list": news_list,
            "hasMore": total > offset + len(news_list)
        }
    }


@router.get("/detail/{news_id}")
async def get_detail(
        news_id: int = Path(..., title="新闻ID"),
        db: AsyncSession = Depends(get_db)
):
    """
    获取新闻详情
    """
    news_detail = await news_crud.get_news(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="新闻不存在")
    updated = await news_crud.increase_views(db, news_id)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="新闻不存在")
    related_news = await news_crud.get_related_news(db, news_id, news_detail.category_id)
    return {
        "code": 200,
        "message": "新闻详情获取成功",
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "publishTime": news_detail.publish_time,
            "relatedNews": related_news
        }
    }
