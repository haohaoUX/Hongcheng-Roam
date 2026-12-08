"""把现有点位库扩展到 37 条，保留已有路线引用。

策略：
1. 前 16 个 poi_id 按顺序原地更新字段，保证 route_item 引用不失效；
2. 第 17 条起按名称判断，不存在则插入；
3. 可重复执行，不会产生重复点位。

运行方式（在 backend 目录下）：
    python scripts/migrate_poi_expand.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal  # noqa: E402
from app.models import POI  # noqa: E402
from scripts.init_data import RAW_POIS  # noqa: E402


def migrate():
    db = SessionLocal()
    try:
        rows = db.query(POI).order_by(POI.poi_id).all()
        by_id = {p.poi_id: p for p in rows}
        by_name = {p.name: p for p in rows}
        updated = 0
        inserted = 0
        for idx, data in enumerate(RAW_POIS, start=1):
            poi = by_id.get(idx) or by_name.get(data["name"])
            if poi is not None:
                for key, value in data.items():
                    setattr(poi, key, value)
                poi.status = 1
                updated += 1
            else:
                db.add(POI(**data, status=1))
                inserted += 1
        db.commit()
        total = db.query(POI).count()
        print(f"updated={updated} inserted={inserted} total={total}")
        return total
    finally:
        db.close()


if __name__ == "__main__":
    migrate()
