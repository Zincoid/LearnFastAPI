from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, String, DateTime, func, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase


class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), default=func.now(), comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), default=func.now(), onupdate=func.now(), comment="修改时间")


class Category(Base):
    """
    新闻分类表ORM模型
    """
    __tablename__ = "news_category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="分类ID")
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="分类名称")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="分类排序")

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name}, sort_order={self.sort_order})>"


class News(Base):
    """
    新闻表ORM模型
    """
    __tablename__ = "news"

    __table_args__ = (
        Index('fk_news_category_idx', 'category_id'),  # 高频查询场景
        Index('publish_time_idx', 'publish_time')  # 时间排序场景
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻ID")
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="新闻描述")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    image: Mapped[Optional[str]] = mapped_column(String(255), comment="新闻图片")
    author: Mapped[Optional[str]] = mapped_column(String(50), comment="新闻作者")
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("news_category.id"), nullable=False, comment="新闻分类ID")
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="新闻浏览量")
    publish_time: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), default=func.now(), comment="新闻发布时间")

    def __repr__(self):
        return f"<News(id={self.id}, title={self.title}, views={self.views}, publish_time={self.publish_time})>"
