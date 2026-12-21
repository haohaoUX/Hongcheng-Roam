"""公共交通接口：返回南昌地铁线路与站点，供热力图图层与行程规划使用。"""
from fastapi import APIRouter

from app.schemas.schemas import ApiResponse
from app.services.transit import public_transit_payload

router = APIRouter(prefix="/api/transit", tags=["交通"])


@router.get("", response_model=ApiResponse[dict])
def transit_lines():
    return ApiResponse(data=public_transit_payload())