"""南昌地铁线网数据与“步行 + 地铁”估算。

数据文件：app/data/nanchang_metro.json
说明：站间距按平均 2.5 分钟估算，同站换乘 5 分钟、候车 3 分钟，
步行接驳按 5 km/h 估算；结果为规划参考，不代表实时运营时刻。
"""
import heapq
import json
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Optional

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "nanchang_metro.json"

WALK_SPEED_KMH = 5.0
MINUTES_PER_STOP = 2.5
WAIT_MINUTES = 3
TRANSFER_MINUTES = 5
MAX_ACCESS_KM = 2.5


def _km(lng1: float, lat1: float, lng2: float, lat2: float) -> float:
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    h = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lng / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(h))


@lru_cache(maxsize=1)
def metro_data() -> dict:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    stations = {
        name: (float(coord[0]), float(coord[1]))
        for name, coord in raw["stations"].items()
    }
    lines = []
    adjacency = defaultdict(list)
    for line in raw["lines"]:
        line_id = str(line["id"])
        names = list(line["station_names"])
        lines.append(
            {
                "id": line_id,
                "name": line["name"],
                "color": line["color"],
                "station_names": names,
            }
        )
        for a, b in zip(names, names[1:]):
            adjacency[a].append((b, line_id))
            adjacency[b].append((a, line_id))
    line_names = {line["id"]: line["name"] for line in lines}
    return {
        "lines": lines,
        "stations": stations,
        "adjacency": adjacency,
        "line_names": line_names,
    }


def public_transit_payload() -> dict:
    """给前端地图图层使用的线网结构。"""
    data = metro_data()
    stations = data["stations"]
    return {
        "city": "南昌",
        "note": "南昌地铁 1/2/3/4 号线主要站点与走向示意，仅供行程规划参考",
        "station_count": len(stations),
        "lines": [
            {
                "id": line["id"],
                "name": line["name"],
                "color": line["color"],
                "stations": [
                    {
                        "name": name,
                        "longitude": stations[name][0],
                        "latitude": stations[name][1],
                    }
                    for name in line["station_names"]
                ],
            }
            for line in data["lines"]
        ],
    }


def _shortest_path(start: str, end: str) -> Optional[dict]:
    """地铁站间最短路：状态为 (站点, 当前线路)，换线计 5 分钟。"""
    if start == end:
        return {
            "ride_minutes": 0.0,
            "transfers": 0,
            "segments": [],
        }
    data = metro_data()
    adjacency = data["adjacency"]
    line_names = data["line_names"]

    start_state = (start, None)
    dist = {start_state: 0.0}
    parent = {}
    heap = [(0.0, 0, start, None)]
    end_state = None

    while heap:
        cost, _, station, line = heapq.heappop(heap)
        state = (station, line)
        if cost > dist.get(state, float("inf")) + 1e-9:
            continue
        if station == end:
            end_state = state
            break
        for neighbor, next_line in adjacency.get(station, []):
            transfer = 0.0 if line in (None, next_line) else TRANSFER_MINUTES
            next_cost = cost + MINUTES_PER_STOP + transfer
            next_state = (neighbor, next_line)
            if next_cost < dist.get(next_state, float("inf")) - 1e-9:
                dist[next_state] = next_cost
                parent[next_state] = (state, next_line)
                heapq.heappush(heap, (next_cost, len(parent), neighbor, next_line))

    if end_state is None:
        return None

    steps = []
    cur = end_state
    while cur in parent:
        prev, line_id = parent[cur]
        steps.append((prev[0], cur[0], line_id))
        cur = prev
    steps.reverse()

    segments = []
    for a, b, line_id in steps:
        if segments and segments[-1]["line_id"] == line_id:
            segments[-1]["station_names"].append(b)
            segments[-1]["stop_count"] += 1
        else:
            segments.append(
                {
                    "line_id": line_id,
                    "line_name": line_names.get(line_id, f"地铁{line_id}号线"),
                    "station_names": [a, b],
                    "stop_count": 1,
                }
            )
    ride_minutes = sum(seg["stop_count"] for seg in segments) * MINUTES_PER_STOP
    return {
        "ride_minutes": round(ride_minutes, 1),
        "transfers": max(0, len(segments) - 1),
        "segments": segments,
    }


def _nearest_stations(lng: float, lat: float, limit: int = 3) -> list:
    data = metro_data()
    candidates = []
    for name, (slng, slat) in data["stations"].items():
        km = _km(lng, lat, slng, slat)
        if km <= MAX_ACCESS_KM:
            candidates.append((km, name))
    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[:limit]


def plan_transit_leg(a, b) -> dict:
    """估算两点间“步行 + 地铁”的最优接驳方式，并与纯步行比较。"""
    lng1, lat1 = float(a.longitude), float(a.latitude)
    lng2, lat2 = float(b.longitude), float(b.latitude)
    km = _km(lng1, lat1, lng2, lat2)
    walk_minutes = int(round(km / WALK_SPEED_KMH * 60))
    direct = {
        "mode": "walk",
        "minutes": walk_minutes,
        "distance_km": round(km, 2),
        "detail": f"步行约 {walk_minutes} 分钟（{km:.1f} 公里）",
    }
    if km < 1.2:
        return direct

    near_a = _nearest_stations(lng1, lat1)
    near_b = _nearest_stations(lng2, lat2)
    if not near_a or not near_b:
        return direct

    best = None
    for access_km, station_a in near_a:
        for egress_km, station_b in near_b:
            if station_a == station_b:
                continue
            path = _shortest_path(station_a, station_b)
            if not path:
                continue
            access_min = max(1, int(round(access_km / WALK_SPEED_KMH * 60))) if access_km > 0.03 else 0
            egress_min = max(1, int(round(egress_km / WALK_SPEED_KMH * 60))) if egress_km > 0.03 else 0
            transfer_min = path["transfers"] * TRANSFER_MINUTES
            total = access_min + WAIT_MINUTES + path["ride_minutes"] + transfer_min + egress_min
            if total >= walk_minutes - 2:
                continue
            if best is None or total < best["total"]:
                best = {
                    "total": total,
                    "station_a": station_a,
                    "station_b": station_b,
                    "access_km": access_km,
                    "egress_km": egress_km,
                    "path": path,
                }

    if best is None:
        return direct

    seg_parts = []
    for seg in best["path"]["segments"]:
        first, last = seg["station_names"][0], seg["station_names"][-1]
        seg_parts.append(
            f"{seg['line_name']}（{first}→{last}，{seg['stop_count']}站）"
        )
    route_desc = "换乘 ".join(seg_parts)
    total_minutes = int(round(best["total"]))
    access_text = (
        f"步行约 {max(1, int(round(best['access_km'] * 1000)))} 米"
        if best["access_km"] > 0.03
        else "就近进站"
    )
    egress_text = (
        f"步行约 {max(1, int(round(best['egress_km'] * 1000)))} 米"
        if best["egress_km"] > 0.03
        else "出站即达"
    )
    detail = f"{access_text} → {route_desc} → {egress_text}，约 {total_minutes} 分钟"
    return {
        "mode": "metro",
        "minutes": total_minutes,
        "distance_km": round(km, 2),
        "detail": detail,
        "access_km": round(best["access_km"], 2),
        "egress_km": round(best["egress_km"], 2),
        "transfers": best["path"]["transfers"],
    }