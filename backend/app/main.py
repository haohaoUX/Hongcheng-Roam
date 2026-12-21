"""FastAPI 应用入口。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.api import poi, route, transit
from app.core.config import settings
from app.core.database import Base, engine

# 开发期自动建表；正式环境改用数据库迁移脚本
Base.metadata.create_all(bind=engine)


def ensure_route_travel_mode() -> None:
    """给旧库补 route.travel_mode 列（SQLite/MySQL 通用）。"""
    columns = {col["name"] for col in inspect(engine).get_columns("route")}
    if "travel_mode" in columns:
        return
    with engine.begin() as conn:
        conn.execute(
            text(
                "ALTER TABLE route ADD COLUMN travel_mode "
                "VARCHAR(20) NOT NULL DEFAULT 'driving'"
            )
        )


ensure_route_travel_mode()

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.CORS_ORIGINS.split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(poi.router)
app.include_router(route.router)
app.include_router(transit.router)


@app.get("/", tags=["系统"])
def root():
    return {
        "code": 0,
        "message": settings.APP_NAME,
        "data": {"api_docs": "/docs"},
    }
