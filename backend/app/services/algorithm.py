"""路线生成算法与时长估算（详细设计文档的代码实现）。"""
import math
from typing import List

from app.services.transit import plan_transit_leg


def haversine_km(a, b) -> float:
    """两点间球面距离（公里），a/b 为含 latitude/longitude 的对象。"""
    lat1, lng1 = float(a.latitude), float(a.longitude)
    lat2, lng2 = float(b.latitude), float(b.longitude)
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    h = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lng / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(h))


def nearest_neighbor(pois: List) -> List:
    """顺路最优：最近邻启发式排序，起点取清单第一个。

    同距（差值不超过 1e-6 km）时按 poi_id 升序，保证结果可复现。
    """
    remaining = list(pois)
    ordered = [remaining.pop(0)]
    while remaining:
        current = ordered[-1]
        best = None
        best_km = float("inf")
        for poi in remaining:
            km = haversine_km(current, poi)
            if km < best_km - 1e-6 or (
                abs(km - best_km) <= 1e-6 and poi.poi_id < best.poi_id
            ):
                best, best_km = poi, km
        ordered.append(best)
        remaining.remove(best)
    return ordered


def estimate_total_minutes(ordered_pois, travel_mode: str = "driving") -> int:
    """总时长 = 停留时长之和 + 通勤估算。

    driving/walking 使用原有直线距离与平均速度兜底估算；
    transit 表示“步行 + 地铁”，逐段与纯步行比较后取更快方案。
    """
    stay = sum(p.stay_minutes or 0 for p in ordered_pois)
    commute = 0
    for a, b in zip(ordered_pois, ordered_pois[1:]):
        if travel_mode == "transit":
            commute += plan_transit_leg(a, b)["minutes"]
        else:
            speed_kmh = 30 if travel_mode == "driving" else 5
            km = haversine_km(a, b)
            commute += round(km / speed_kmh * 60)
    return stay + commute


def estimate_route_legs(ordered_pois, travel_mode: str = "driving") -> List[dict]:
    """返回相邻点位之间的通勤明细，供路线卡逐段展示。"""
    legs = []
    for index, (a, b) in enumerate(zip(ordered_pois, ordered_pois[1:])):
        km = haversine_km(a, b)
        if travel_mode == "transit":
            plan = plan_transit_leg(a, b)
            legs.append(
                {
                    "from_seq": index + 1,
                    "to_seq": index + 2,
                    "mode": plan["mode"],
                    "minutes": int(plan["minutes"]),
                    "distance_km": round(km, 2),
                    "detail": plan["detail"],
                }
            )
            continue
        speed_kmh = 30 if travel_mode == "driving" else 5
        minutes = int(round(km / speed_kmh * 60))
        label = "驾车" if travel_mode == "driving" else "步行"
        legs.append(
            {
                "from_seq": index + 1,
                "to_seq": index + 2,
                "mode": "drive" if travel_mode == "driving" else "walk",
                "minutes": minutes,
                "distance_km": round(km, 2),
                "detail": f"{label}约 {minutes} 分钟（{km:.1f} 公里）",
            }
        )
    return legs


def format_duration(minutes: int) -> str:
    h, m = divmod(minutes, 60)
    if h:
        return f"{h}小时" + (f"{m}分钟" if m else "")
    return f"{m}分钟"
