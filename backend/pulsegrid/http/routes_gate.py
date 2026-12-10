"""工牌门：登录与当班身份。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from pulsegrid.http.deps import get_principal
from pulsegrid.security.hmac_session import Principal
from pulsegrid.security.pin_seal import pin_matches

router = APIRouter()


class LoginBody(BaseModel):
    badge: str = Field(min_length=1, max_length=32)
    pin: str = Field(min_length=1, max_length=32)


@router.post("/login")
def login(body: LoginBody, request: Request) -> dict:
    badge = body.badge.strip()
    duty = request.app.state.store.duty_by_badge(badge)
    if duty is None or not pin_matches(badge, body.pin, duty["pin_hash"]):
        raise HTTPException(status_code=401, detail="工牌或口令不对")
    token = request.app.state.issuer.issue(duty["badge"], duty["display"])
    return {"token": token, "display": duty["display"]}


@router.get("/me")
def me(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    duty = request.app.state.store.duty_by_badge(principal.badge)
    if duty is None:
        raise HTTPException(status_code=401, detail="工牌已撤出当班表")
    return {
        "badge": duty["badge"],
        "display": duty["display"],
        "shift_name": duty["shift_name"],
        "bay_scope": duty["bay_scope"],
    }
