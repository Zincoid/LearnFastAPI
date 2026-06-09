from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict

from P1_Headlines项目.src.schema.base import NewsBase


class FavoriteCheckResponse(BaseModel):
    is_favorite: bool = Field(..., alias="isFavorite")


class FavoriteModifyRequest(BaseModel):
    news_id: int = Field(..., alias="newsId")


class FavoriteNewsResponse(NewsBase):
    favorite_id: int = Field(alias="favoriteId")
    favorite_time: datetime = Field(alias="favoriteTime")

    # model_config = ConfigDict(
    #     populate_by_name=True,
    #     from_attributes=True
    # )


class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    # model_config = ConfigDict(
    #     populate_by_name=True,
    #     from_attributes=True
    # )
