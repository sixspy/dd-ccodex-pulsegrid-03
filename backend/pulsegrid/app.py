"""调度台进程。拆开的路由在这里挂上，静态页只服务控制台。"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pulsegrid.asdu.type_catalog import TypeCatalog
from pulsegrid.http.routes_gate import router as gate_router
from pulsegrid.http.routes_ledger import router as ledger_router
from pulsegrid.http.routes_stream import router as stream_router
from pulsegrid.pipeline.dispatch import Dispatcher
from pulsegrid.pipeline.samples import demo_batches
from pulsegrid.security.hmac_session import HmacSessionIssuer
from pulsegrid.settings import load_settings
from pulsegrid.store.sqlite_store import SqliteStore
from pulsegrid.yard.catalog import YardBook

_cached: FastAPI | None = None


def _mount_console(app: FastAPI, root: Path) -> None:
    assets = root / "static" / "assets"
    index = root / "static" / "index.html"

    @app.get("/")
    def home() -> FileResponse:
        return FileResponse(index)

    app.mount("/assets", StaticFiles(directory=assets), name="assets")


def create_app() -> FastAPI:
    settings = load_settings()
    store = SqliteStore(settings.db_path)
    store.connect()
    store.ensure_schema()
    yard = YardBook.load(settings.fixture_dir / "yard.json")
    duties = json.loads((settings.fixture_dir / "duty_roster.json").read_text(encoding="utf-8"))
    store.seed_reference(duties, TypeCatalog.builtin().rows(), yard.peer_rows())
    catalog = TypeCatalog.from_rows(store.list_types())
    issuer = HmacSessionIssuer(settings.hmac_secret, settings.token_ttl)
    pipeline = Dispatcher(store, yard, catalog)
    if settings.demo and store.count_inbox() == 0:
        for batch in demo_batches():
            pipeline.ingest(badge="grid01", **batch)
    app = FastAPI(title="脉冲网远动调度台", version="2.0.0")
    app.state.settings = settings
    app.state.store = store
    app.state.yard = yard
    app.state.catalog = catalog
    app.state.issuer = issuer
    app.state.pipeline = pipeline
    app.include_router(gate_router, prefix="/api/gate")
    app.include_router(stream_router, prefix="/api/stream")
    app.include_router(ledger_router, prefix="/api/ledger")
    _mount_console(app, settings.root)
    return app


def __getattr__(name: str):
    global _cached
    if name == "app":
        if _cached is None:
            _cached = create_app()
        return _cached
    raise AttributeError(name)
