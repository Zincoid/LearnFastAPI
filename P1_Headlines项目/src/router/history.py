from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from P1_Headlines项目.src.config.db_conf import get_db
from P1_Headlines项目.src.crud import history as history_crud
from P1_Headlines项目.src.model.users import User
from P1_Headlines项目.src.schema.history import HistoryAddRequest, HistoryNewsResponse, HistoryListResponse
from P1_Headlines项目.src.util import auth, response


router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
        req_data: HistoryAddRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    添加历史记录
    """
    history = await history_crud.add_history(db, user.id, req_data.news_id)
    return response.success(message="历史添加成功", data=history)


@router.get("/list")
async def get_history_list(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    获取历史记录列表
    """
    total = await history_crud.get_total(db, user.id)
    offset = (page - 1) * page_size
    history_list = await history_crud.get_list(db, user.id, offset, page_size)
    has_more = total > offset + len(history_list)
    history_list = [{
        **news.__dict__,
        "view_time": view_time,
        "history_id": history_id
    } for news, view_time, history_id in history_list]

    # history_list = [HistoryNewsResponse.model_validate({
    #     **news.__dict__,
    #     "view_time": view_time,
    #     "history_id": history_id
    # }) for news, view_time, history_id in history_list]

    res_data = HistoryListResponse(list=history_list, total=total, hasMore=has_more)
    return response.success(message="历史列表获取成功", data=res_data)


@router.delete("/remove/{history_id}")
async def remove_history(
        history_id: int,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    删除历史记录
    """
    deleted = await history_crud.remove_history(db, user.id, history_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="历史删除失败")
    return response.success(message="历史删除成功")


@router.delete("/clear")
async def clear_history(
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """
    清空历史记录
    """
    deleted_count = await history_crud.clear_history(db, user.id)
    return response.success(message=f"历史清空成功: 共{deleted_count}条")
