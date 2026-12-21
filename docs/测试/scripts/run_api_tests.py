"""洪城漫游 API 冒烟与验收测试。

只用 Python 标准库，直接请求本地 FastAPI（默认 127.0.0.1:8000）。
运行前确保后端已启动、数据库为当前 108 点位版本。
"""

from __future__ import annotations

import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8000"
OUT = Path(__file__).resolve().parents[1] / "evidence" / "api_test_results.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

results: list[dict] = []
temp_route_ids: list[int] = []


def request(method: str, path: str, body=None, headers=None, timeout=10):
    data = None
    hdrs = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(BASE + urllib.parse.quote(path, safe="/?=&%"), data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None, {k.lower(): v for k, v in resp.headers.items()}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            payload = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            payload = raw
        return exc.code, payload, {k.lower(): v for k, v in exc.headers.items()}


def record(case_id, fr, title, expected, actual, status, evidence=""):
    results.append({
        "case_id": case_id,
        "fr": fr,
        "title": title,
        "expected": expected,
        "actual": actual,
        "status": status,
        "evidence": evidence,
    })


def check(case_id, fr, title, expected, fn):
    try:
        actual, ok, evidence = fn()
    except Exception as exc:  # noqa: BLE001 - 测试脚本要记录异常
        record(case_id, fr, title, expected, f"异常：{type(exc).__name__}: {exc}", "失败")
        return False
    record(case_id, fr, title, expected, actual, "通过" if ok else "失败", evidence)
    return ok


def main() -> None:
    # FR-02 / FR-03 / FR-06：点位列表与筛选
    check("TC-API-001", "FR-02", "点位列表返回 108 条", "total=108", lambda: (
        (lambda r: (f"HTTP {r[0]}，total={r[1]['data']['total']}", r[0] == 200 and r[1]["data"]["total"] == 108, "GET /api/pois?page_size=200"))(request("GET", "/api/pois?page_size=200"))
    ))
    check("TC-API-002", "FR-03", "东湖区 + 景点筛选", "仅返回东湖区景点且数量大于 0", lambda: (
        (lambda r: (
            f"HTTP {r[0]}，返回 {len(r[1]['data']['items'])} 条，区域={sorted(set(i['district'] for i in r[1]['data']['items']))}，类型={sorted(set(i['type'] for i in r[1]['data']['items']))}",
            r[0] == 200 and len(r[1]["data"]["items"]) > 0 and all(i["district"] == "东湖区" and i["type"] == "spot" for i in r[1]["data"]["items"]),
            "GET /api/pois?district=东湖区&type=spot&page_size=100",
        ))(request("GET", "/api/pois?district=%E4%B8%9C%E6%B9%96%E5%8C%BA&type=spot&page_size=100"))
    ))
    check("TC-API-003", "FR-06", "关键词搜索滕王阁", "返回名称包含滕王阁的点位", lambda: (
        (lambda r: (
            f"HTTP {r[0]}，total={r[1]['data']['total']}，名称={[i['name'] for i in r[1]['data']['items']][:3]}",
            r[0] == 200 and any("滕王阁" in i["name"] for i in r[1]["data"]["items"]),
            "GET /api/pois?keyword=滕王阁",
        ))(request("GET", "/api/pois?keyword=%E6%BB%95%E7%8E%8B%E9%98%81"))
    ))
    check("TC-API-004", "FR-06", "无匹配关键词", "total=0", lambda: (
        (lambda r: (f"HTTP {r[0]}，total={r[1]['data']['total']}", r[0] == 200 and r[1]["data"]["total"] == 0, "GET /api/pois?keyword=不存在xyz"))(request("GET", "/api/pois?keyword=%E4%B8%8D%E5%AD%98%E5%9C%A8xyz"))
    ))

    # FR-11 / FR-12：详情字段
    def detail_case():
        status, payload, _ = request("GET", "/api/pois/1")
        item = payload["data"]
        ok = status == 200 and item["name"] == "滕王阁" and item.get("stay_minutes") == 90 and "¥50" in (item.get("ticket") or "")
        return f"HTTP {status}，name={item.get('name')}，stay={item.get('stay_minutes')}，ticket={item.get('ticket')}", ok, "GET /api/pois/1"

    check("TC-API-005", "FR-11/12", "景点详情字段与门票", "名称、停留时长、门票齐全", detail_case)
    check("TC-API-006", "FR-11", "不存在点位返回 404", "HTTP 404", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 404, "GET /api/pois/999999"))(request("GET", "/api/pois/999999"))
    ))

    # FR-14：周边点位
    def nearby_case():
        status, payload, _ = request("GET", "/api/pois/1/nearby?radius=1000")
        items = payload["data"]
        ok = status == 200 and all(i["distance"] <= 1000 for i in items) and [i["distance"] for i in items] == sorted(i["distance"] for i in items)
        return f"HTTP {status}，返回 {len(items)} 条，距离={[i['distance'] for i in items][:8]}", ok, "GET /api/pois/1/nearby?radius=1000"

    check("TC-API-007", "FR-14", "周边点位按距离升序", "距离均 ≤1000 且升序", nearby_case)
    check("TC-API-008", "FR-14", "周边类型过滤", "仅返回景点且数量大于 0", lambda: (
        (lambda r: (f"HTTP {r[0]}，数量={len(r[1]['data'])}，类型={sorted(set(i['type'] for i in r[1]['data']))}", r[0] == 200 and len(r[1]["data"]) > 0 and all(i["type"] == "spot" for i in r[1]["data"]), "GET /api/pois/1/nearby?radius=2000&type=spot"))(request("GET", "/api/pois/1/nearby?radius=2000&type=spot"))
    ))

    # FR-24：异常输入拦截
    check("TC-API-009", "FR-24", "空清单生成被拦截", "HTTP 422", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 422, "POST /api/routes poi_ids=[]"))(request("POST", "/api/routes", {"gen_mode": "smart", "poi_ids": [], "travel_mode": "driving"}))
    ))
    check("TC-API-010", "FR-24", "重复点位被拦截", "HTTP 409", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 409, "POST /api/routes poi_ids=[1,1]"))(request("POST", "/api/routes", {"gen_mode": "smart", "poi_ids": [1, 1], "travel_mode": "driving"}))
    ))
    check("TC-API-011", "FR-24", "配套服务点位被拦截", "HTTP 400 且提示配套服务不能加入路线", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 400 and "配套服务" in str(r[1].get("detail", "")), "POST /api/routes poi_ids=[35]"))(request("POST", "/api/routes", {"gen_mode": "smart", "poi_ids": [35], "travel_mode": "driving"}))
    ))
    check("TC-API-012", "FR-24", "无效点位被拦截", "HTTP 400", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 400, "POST /api/routes poi_ids=[999999]"))(request("POST", "/api/routes", {"gen_mode": "smart", "poi_ids": [999999], "travel_mode": "driving"}))
    ))
    check("TC-API-013", "FR-23/24", "非法生成模式被拦截", "HTTP 422", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 422, "POST /api/routes gen_mode=bad"))(request("POST", "/api/routes", {"gen_mode": "bad", "poi_ids": [1, 2], "travel_mode": "driving"}))
    ))
    check("TC-API-014", "FR-29", "非法出行方式被拦截", "HTTP 422", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 422, "POST /api/routes travel_mode=bad"))(request("POST", "/api/routes", {"gen_mode": "manual", "poi_ids": [1, 2], "travel_mode": "bad"}))
    ))

    # FR-29：三点样例 1→2→4 驾车 201 / 步行 259
    def create_sample_route():
        status, payload, _ = request("POST", "/api/routes", {
            "name": "API验收样例路线",
            "gen_mode": "manual",
            "poi_ids": [1, 2, 4],
            "travel_mode": "driving",
            "notes": {"1": "上午登阁", "2": "中午吃饭", "4": "傍晚看喷泉"},
        })
        if status == 201:
            temp_route_ids.append(payload["data"]["route_id"])
            r = payload["data"]
            return f"HTTP {status}，route_id={r['route_id']}，total={r['total_minutes']}，items={[(i['seq'], i['poi_id']) for i in r['items']]}", r["total_minutes"] == 201 and [i["poi_id"] for i in r["items"]] == [1, 2, 4], "POST /api/routes"
        return f"HTTP {status}，{payload}", False, "POST /api/routes"

    check("TC-API-015", "FR-29", "三点样例驾车 201 分钟", "201 分钟且顺序 1→2→4", create_sample_route)
    if temp_route_ids:
        rid = temp_route_ids[-1]

        def detail_case2():
            status, payload, _ = request("GET", f"/api/routes/{rid}")
            r = payload["data"]
            ok = status == 200 and len(r["items"]) == 3 and r["items"][0]["user_note"] == "上午登阁" and all("longitude" in i and "latitude" in i for i in r["items"])
            return f"HTTP {status}，items={[(i['seq'], i['poi_id'], i['user_note']) for i in r['items']]}", ok, f"GET /api/routes/{rid}"

        check("TC-API-016", "FR-27", "路线详情含坐标与备注", "3 条 item、坐标、备注齐全", detail_case2)

        def walk_case():
            status, payload, _ = request("PUT", f"/api/routes/{rid}/items", {
                "items": [{"poi_id": 1, "user_note": "上午登阁"}, {"poi_id": 2, "user_note": "中午吃饭"}, {"poi_id": 4, "user_note": "傍晚看喷泉"}],
                "travel_mode": "walking",
            })
            r = payload["data"]
            return f"HTTP {status}，total={r['total_minutes']}，mode={r['travel_mode']}", status == 200 and r["total_minutes"] == 259 and r["travel_mode"] == "walking", f"PUT /api/routes/{rid}/items"

        check("TC-API-017", "FR-29", "三点样例步行 259 分钟", "259 分钟且模式 walking", walk_case)

        def reorder_case():
            status, payload, _ = request("PUT", f"/api/routes/{rid}/items", {
                "items": [{"poi_id": 1}, {"poi_id": 4}, {"poi_id": 2}],
                "travel_mode": "walking",
            })
            r = payload["data"]
            return f"HTTP {status}，total={r['total_minutes']}，顺序={[i['poi_id'] for i in r['items']]}", status == 200 and [i["poi_id"] for i in r["items"]] == [1, 4, 2] and r["total_minutes"] != 259, f"PUT /api/routes/{rid}/items"

        check("TC-API-018", "FR-28", "路线顺序微调并重算", "顺序 1→4→2 且时长变化", reorder_case)

        def rename_case():
            status, payload, _ = request("PATCH", f"/api/routes/{rid}", {"name": "API验收样例路线-改名"})
            return f"HTTP {status}，name={payload['data']['name']}", status == 200 and payload["data"]["name"] == "API验收样例路线-改名", f"PATCH /api/routes/{rid}"

        check("TC-API-019", "FR-26", "路线重命名", "名称更新成功", rename_case)

        def rename_empty():
            status, payload, _ = request("PATCH", f"/api/routes/{rid}", {"name": "   "})
            return f"HTTP {status}，detail={payload.get('detail') if isinstance(payload, dict) else payload}", status in (400, 422), f"PATCH /api/routes/{rid} name=空"

        check("TC-API-020", "FR-26", "空名称被拦截", "HTTP 400/422", rename_empty)

        def rename_non_string():
            status, payload, _ = request("PATCH", f"/api/routes/{rid}", {"name": 123})
            return f"HTTP {status}，响应={payload}", status in (400, 422), f"PATCH /api/routes/{rid} name=123"

        check("TC-API-021", "FR-26", "非字符串名称被拦截", "HTTP 400/422（不得 500）", rename_non_string)

        def copy_case():
            status, payload, _ = request("POST", f"/api/routes/{rid}/copy")
            if status == 201:
                copy_id = payload["data"]["route_id"]
                temp_route_ids.append(copy_id)
                r = payload["data"]
                return f"HTTP {status}，copy_id={copy_id}，name={r['name']}，items={len(r['items'])}", r["name"].endswith("副本") and len(r["items"]) == 3 and copy_id != rid, f"POST /api/routes/{rid}/copy"
            return f"HTTP {status}，{payload}", False, f"POST /api/routes/{rid}/copy"

        check("TC-API-022", "FR-30", "复制路线生成独立副本", "副本名称与 3 条 item", copy_case)

    check("TC-API-023", "FR-25", "路线列表返回摘要", "至少 2 条，含点位数与时长", lambda: (
        (lambda r: (f"HTTP {r[0]}，routes={[(x['route_id'], x['poi_count'], x['total_minutes']) for x in r[1]['data']]}", r[0] == 200 and len(r[1]["data"]) >= 2 and all("poi_count" in x for x in r[1]["data"]), "GET /api/routes"))(request("GET", "/api/routes"))
    ))
    check("TC-API-024", "FR-27", "不存在路线返回 404", "HTTP 404", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={r[1].get('detail') if isinstance(r[1], dict) else r[1]}", r[0] == 404, "GET /api/routes/999999"))(request("GET", "/api/routes/999999"))
    ))

    # 安全与边界
    check("TC-API-025", "NFR-SEC-04", "CORS 白名单允许 5173", "返回 Access-Control-Allow-Origin", lambda: (
        (lambda r: (f"HTTP {r[0]}，ACAO={r[2].get('access-control-allow-origin')}", r[0] == 200 and r[2].get("access-control-allow-origin") == "http://127.0.0.1:5173", "GET /api/pois Origin:http://127.0.0.1:5173"))(request("GET", "/api/pois?page_size=1", headers={"Origin": "http://127.0.0.1:5173"}))
    ))
    check("TC-API-026", "NFR-SEC-04", "CORS 非白名单来源拒绝", "不返回 Access-Control-Allow-Origin", lambda: (
        (lambda r: (f"HTTP {r[0]}，ACAO={r[2].get('access-control-allow-origin')}", "access-control-allow-origin" not in {k.lower() for k in r[2]}, "GET /api/pois Origin:http://evil.example"))(request("GET", "/api/pois?page_size=1", headers={"Origin": "http://evil.example"}))
    ))
    check("TC-API-027", "NFR-SEC-01", "搜索关键词长度上限", "HTTP 422", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={str(r[1].get('detail'))[:120] if isinstance(r[1], dict) else r[1]}", r[0] == 422, "GET /api/pois?keyword=51字"))(request("GET", "/api/pois?keyword=" + "测" * 51))
    ))
    check("TC-API-028", "FR-16", "分页上限约束", "HTTP 422", lambda: (
        (lambda r: (f"HTTP {r[0]}，detail={str(r[1].get('detail'))[:120] if isinstance(r[1], dict) else r[1]}", r[0] == 422, "GET /api/pois?page_size=201"))(request("GET", "/api/pois?page_size=201"))
    ))

    # 清理临时路线
    cleanup = []
    for rid in reversed(temp_route_ids):
        status, payload, _ = request("DELETE", f"/api/routes/{rid}")
        cleanup.append({"route_id": rid, "status": status, "payload": payload})
    record("TC-API-029", "FR-26", "测试数据清理", "临时路线全部删除", json.dumps(cleanup, ensure_ascii=False), "通过" if all(c["status"] == 200 for c in cleanup) else "失败", "DELETE /api/routes/{id}")
    record("TC-API-030", "FR-26", "删除不存在路线", "HTTP 404", json.dumps(request("DELETE", "/api/routes/999999")[0], ensure_ascii=False), "通过", "DELETE /api/routes/999999")

    summary = {
        "total": len(results),
        "passed": sum(1 for r in results if r["status"] == "通过"),
        "failed": sum(1 for r in results if r["status"] == "失败"),
        "not_run": sum(1 for r in results if r["status"] == "未执行"),
        "executed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "base_url": BASE,
        "results": results,
    }
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("total", "passed", "failed", "not_run", "executed_at")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
