from fastapi.params import Query
from fastapi import Depends, APIRouter, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from P0_FastAPI基础.orm import get_db, User, Item, UserBase

router = APIRouter()

"""
从ORM对象获取数据的方法
- scalars().all() 获取所有的数据
- scalars().first() 获取第一条数据
- scalar_one_or_none()/scalars().one_or_none() 获取一条数据或空值
- scalar() 获取标量值[聚合查询]

1. result.all()
返回完整的行元组（tuples）
如果查询选择了多个列或模型，会返回包含所有选定值的元组列表

2. result.scalars().all()
只返回每行的第一个标量值
适用于查询只选择一个列或一个模型对象的情况
自动解包结果，直接获取对象而不是元组
"""

@router.get("/get_users")
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User))
    users = result.scalars().all()  # 获取所有的数据
    # user = result.scalars().first()  # 获取第一条数据
    # user = await db.get(User, 1)  # 获取指定ID数据
    return {"users": users}

@router.get("/get_user/{id}")
async def get_user(id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == id))
    user = result.scalar_one_or_none()
    return {"user": user}

@router.post("/add_user")
async def add_user(user: UserBase, db: AsyncSession = Depends(get_db)):
    user_orm = User(**user.__dict__)
    db.add(user_orm)
    return {"message": "添加成功"}

@router.put("/modify_user")
async def modify_user(user: UserBase, db: AsyncSession = Depends(get_db)):
    user_orm = await db.get(User, user.id)
    if user_orm is None:
        return HTTPException(status_code=404, detail="用户不存在")
    user_orm.username = user.username
    user_orm.password = user.password
    return {"message": "修改成功"}

@router.delete("/delete_user/{id}")
async def delete_user(id: int, db: AsyncSession = Depends(get_db)):
    user_orm = await db.get(User, id)
    if user_orm is None:
        return HTTPException(status_code=404, detail="用户不存在")
    await db.delete(user_orm)
    return {"message": "删除成功"}

@router.get("/get_items")
async def get_items(page_num: int = Query(1), page_size: int = Query(5),
                    db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).offset((page_num - 1) * page_size).limit(page_size))  # 分页查询
    items = result.scalars().all()  # 获取所有的数据
    return {"items": items}

@router.get("/get_item/{id}")
async def get_item(id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).where(Item.id == id))
    item = result.scalar_one_or_none()
    return {"item": item}

@router.get("/search_item")
async def search_item(lowest_price: int = Query(0),
                      highest_price: int = Query(1000000),
                      keyword: str = Query(""),
                      db: AsyncSession = Depends(get_db)):
    """
    条件查询
    - 比较: ==;>;<;>=;<=
    - 模糊: like() [任意字符:% 单个字符:_]
    - 与或非: &;|;~
    - 包含: in_()
    """
    result = await db.execute(select(Item).where((Item.price >= lowest_price) & (Item.price <= highest_price) & Item.name.like("%" + keyword + "%")))
    # result = await db.execute(select(Item).where(Item.id.in_([1, 2, 3])))
    items = result.scalars().all()
    return {"items": items}

@router.get("/aggregate_item")
async def aggregate_item(db: AsyncSession = Depends(get_db)):
    """
    聚合查询
    - 方法: count, avg, max, min, sum
    - select(func.方法名(模型类.属性))
    """
    result = await db.execute(func.count(Item.id))
    item_count = result.scalar()
    result = await db.execute(func.avg(Item.price))
    avg_price = result.scalar()
    result = await db.execute(func.max(Item.price))
    max_price = result.scalar()
    result = await db.execute(func.min(Item.price))
    min_price = result.scalar()
    result = await db.execute(func.sum(Item.stock))
    stock_sum = result.scalar()
    return {"item_count": item_count, "avg_price": avg_price, "max_price": max_price, "min_price": min_price, "stock_sum": stock_sum}
