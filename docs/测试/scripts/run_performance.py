"""洪城漫游后端性能测量。

SRS NFR-PERF-05：3～15 个点位路线生成，P95 ≤ 300 ms。
本脚本用本地 FastAPI + SQLite 实测 100 次，并附带列表/筛选/详情接口的参考值。
"""

from __future__ import annotations

import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8000"
OUT = Path(__file__).resolve().parents[1] / "evidence" / "performance_results.json"
OUT.parent.mkdir(parents=True, exist_ok=True)


def request(method: str, path: str, body=None, timeout=15):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        BASE + urllib.parse.quote(path, safe="/?=&%"),
        data=data,
        method=method,
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            payload = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            payload = raw
        return exc.code, payload


def p95(values: list[float]) -> float:
    ordered = sorted(values)
    idx = max(0, math.ceil(len(ordered) * 0.95) - 1)
    return ordered[idx]


def measure(name: str, fn, n: int) -> dict:
    times = []
    for _ in range(n):
        start = time.perf_counter()
        fn()
        times.append((time.perf_counter() - start) * 1000)
    return {
        "name": name,
        "runs": n,
        "median_ms": round(statistics_median(times), 2),
        "p95_ms": round(p95(times), 2),
        "max_ms": round(max(times), 2),
    }


def statistics_median(values: list[float]) -> float:
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def main() -> None:
    status, payload = request("GET", "/api/pois?page_size=100")
    assert status == 200, payload
    pois = [p for p in payload["data"]["items"] if p["type"] != "facility"]
    ids15 = [p["poi_id"] for p in pois[:15]]
    assert len(ids15) == 15, ids15

    results = []
    results.append(measure("GET /api/pois?page_size=100", lambda: request("GET", "/api/pois?page_size=100"), 100))
    results.append(measure(
        "GET /api/pois?district=东湖区&type=spot&page_size=100",
        lambda: request("GET", "/api/pois?district=%E4%B8%9C%E6%B9%96%E5%8C%BA&type=spot&page_size=100"),
        100,
    ))

    # 创建 1 条路线用于详情读取计时，然后删除
    status, payload = request("POST", "/api/routes", {
        "name": "性能测量临时路线",
        "gen_mode": "smart",
        "poi_ids": ids15,
        "travel_mode": "driving",
    })
    assert status == 201, payload
    detail_id = payload["data"]["route_id"]
    results.append(measure(f"GET /api/routes/{detail_id}", lambda: request("GET", f"/api/routes/{detail_id}"), 100))
    request("DELETE", f"/api/routes/{detail_id}")

    # 15 点位生成，100 次；每次生成后删除，避免数据堆积
    errors = []

    def one_route():
        st, body = request("POST", "/api/routes", {
            "name": "性能测量临时路线",
            "gen_mode": "smart",
            "poi_ids": ids15,
            "travel_mode": "driving",
        })
        if st != 201:
            errors.append({"status": st, "body": body})
            return
        rid = body["data"]["route_id"]
        request("DELETE", f"/api/routes/{rid}")

    results.append(measure("POST /api/routes（15 点位，含删除清理）", one_route, 100))

    summary = {
        "executed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "base_url": BASE,
        "poi_count": len(pois),
        "ids15": ids15,
        "results": results,
        "errors": errors[:5],
        "error_count": len(errors),
        "thresholds": {
            "NFR-PERF-05": "P95 ≤ 300 ms（3～15 个点位路线生成）",
        },
    }
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("executed_at", "poi_count", "error_count")}, ensure_ascii=False))
    for item in results:
        print(json.dumps(item, ensure_ascii=False))


if __name__ == "__main__":
    main()
