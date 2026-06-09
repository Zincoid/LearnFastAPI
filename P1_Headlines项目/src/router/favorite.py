from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.params import Query
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.config.db_conf import get_db
from P1_Headlines项目.src.model.users import User
from P1_Headlines项目.src.crud import favorite as favorite_crud
from P1_Headlines项目.src.schema.favorite import FavoriteCheckResponse, FavoriteModifyRequest, FavoriteListResponse
from P1_Headlines项目.src.util import auth, response


router = APIRouter(prefix="/api/favorite", tags=["favorite"])


@router.get("/check")
async def check_favorite(
        news_id: int = Query(..., alias="newsId"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    检查新闻收藏状态
    """
    is_favorite = await favorite_crud.check_favorite(db, user.id, news_id)
    return response.success(message="收藏状态获取成功", data=FavoriteCheckResponse(isFavorite=is_favorite))


@router.post("/add")
async def add_favorite(
        req_data: FavoriteModifyRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    添加新闻收藏
    """
    added_favorite = await favorite_crud.add_favorite(db, user.id, req_data.news_id)
    if not added_favorite:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="收藏添加失败")
    return response.success(message="新闻收藏添加成功", data=added_favorite)


@router.get("/list")
async def get_list(
        page: int = Query(1, gt=0),
        page_size: int = Query(10, gt=0, le=100, alias="pageSize"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    获取新闻收藏列表
    """
    total = await favorite_crud.get_total(db, user.id)
    offset = (page - 1) * page_size
    favorite_list = await favorite_crud.get_list(db, user.id, offset, page_size)
    favorite_list = [{
        **news.__dict__,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    } for news, favorite_time, favorite_id in favorite_list]
    has_more = total > offset + len(favorite_list)

    res_data = FavoriteListResponse(list=favorite_list, total=total, hasMore=has_more)  # 字典自动转换对象
    return response.success(message="新闻收藏列表获取成功", data=res_data)


@router.delete("/remove")
async def remove_favorite(
        req_data: FavoriteModifyRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    取消新闻收藏
    """
    removed = await favorite_crud.remove_favorite(db, user.id, req_data.news_id)
    if not removed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="收藏取消失败")
    return response.success(message="新闻收藏取消成功")


@router.delete("/clear")
async def clear_favorite(
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    清空新闻收藏
    """
    deleted_count = await favorite_crud.clear_favorite(db, user.id)
    return response.success(message=f"新闻收藏清空成功: 共{deleted_count}条")
