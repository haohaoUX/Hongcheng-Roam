"""Pydantic 请求/响应模型。"""
from typing import Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "success"
    data: Optional[T] = None


class Page(BaseModel, Generic[T]):
    total: int
    page: int
    page_size: int
    items: List[T]


# ---------- 点位 ----------
class POIOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    poi_id: int
    name: str
    type: str
    district: str
    address: Optional[str] = None
    longitude: float
    latitude: float
    description: Optional[str] = None
    open_time: Optional[str] = None
    stay_minutes: Optional[int] = None
    ticket: Optional[str] = None
    cost: Optional[str] = None


class NearbyPOI(BaseModel):
    poi_id: int
    name: str
    type: str
    district: str
    distance: int
    stay_minutes: Optional[int] = None


# ---------- 路线 ----------
class RouteCreate(BaseModel):
    name: Optional[str] = None
    gen_mode: str = Field(pattern="^(smart|manual)$")
    poi_ids: List[int]
    travel_mode: str = Field(
        default="driving", pattern="^(driving|walking|transit)$"
    )
    # 生成前在待选清单里填写的备注：{poi_id: 备注}
    notes: Dict[int, str] = Field(default_factory=dict)


class RouteItemOut(BaseModel):
    seq: int
    poi_id: int
    name: str
    poi_type: str = "spot"
    stay_minutes: Optional[int] = None
    user_note: Optional[str] = None
    longitude: float
    latitude: float


class RouteLegOut(BaseModel):
    from_seq: int
    to_seq: int
    mode: str
    minutes: int
    distance_km: float
    detail: str


class RouteOut(BaseModel):
    route_id: int
    name: str
    gen_mode: str
    travel_mode: str
    total_minutes: Optional[int] = None
    items: List[RouteItemOut]
    legs: List[RouteLegOut] = Field(default_factory=list)


class RouteSummary(BaseModel):
    route_id: int
    name: str
    gen_mode: str
    travel_mode: str
    poi_count: int
    total_minutes: Optional[int] = None
    created_at: Optional[str] = None


class RouteRename(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class ItemUpdate(BaseModel):
    poi_id: int
    user_note: Optional[str] = Field(default=None, max_length=50)


class RouteItemsUpdate(BaseModel):
    items: List[ItemUpdate]
    # 微调后总时长需按出行方式重算，缺省与 create_route 一致
    travel_mode: str = Field(
        default="driving", pattern="^(driving|walking|transit)$"
    )
