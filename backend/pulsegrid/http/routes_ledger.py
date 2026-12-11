"""遥测册、隔离廊、链路窗。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from pulsegrid.http.deps import get_principal
from pulsegrid.security.hmac_session import Principal

router = APIRouter()


@router.get("/telemetry")
def telemetry(
    request: Request,
    bay: str = "",
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_telemetry(limit=limit, bay=bay.strip())}


@router.get("/quarantine")
def quarantine(
    request: Request,
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_quarantine(limit=limit)}


@router.get("/reject-journal")
def reject_journal(
    request: Request,
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    # COT 错绑无状态拒收的摘要册（甲路径），与隔离廊严格分开，杜绝混读假绿。
    del principal
    return {"rows": request.app.state.store.list_reject_journal(limit=limit), "policy": "STATELESS_REJECT"}


@router.get("/link-board")
def link_board(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    del principal
    return {"rows": request.app.state.store.list_link_board()}
