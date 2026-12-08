"""导出测试环境数据库快照，作为测试报告证据。"""

import json
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[3] / "backend" / "nanchang_trip.sqlite3"
OUT = Path(__file__).resolve().parents[1] / "evidence" / "db_snapshot.json"

conn = sqlite3.connect(DB)
cur = conn.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
poi_total = cur.execute("SELECT COUNT(*) FROM poi").fetchone()[0]
types = dict(cur.execute("SELECT type, COUNT(*) FROM poi GROUP BY type").fetchall())
districts = dict(cur.execute("SELECT district, COUNT(*) FROM poi GROUP BY district").fetchall())
routes = [
    {"route_id": r[0], "name": r[1], "gen_mode": r[2], "travel_mode": r[3], "total_minutes": r[4], "items": r[5]}
    for r in cur.execute(
        "SELECT r.route_id, r.name, r.gen_mode, r.travel_mode, r.total_minutes, COUNT(i.item_id) "
        "FROM route r LEFT JOIN route_item i ON i.route_id = r.route_id "
        "GROUP BY r.route_id ORDER BY r.route_id"
    )
]
conn.close()
summary = {
    "db_path": str(DB),
    "tables": tables,
    "table_count": len(tables),
    "poi_total": poi_total,
    "poi_types": types,
    "poi_districts": districts,
    "routes": routes,
}
OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
