"""从 HMAC 会话还原当班工牌。"""

from __future__ import annotations

from fastapi import Header, HTTPException, Request

from pulsegrid.security.hmac_session import Principal, SessionError


def get_principal(request: Request, authorization: str | None = Header(default=None)) -> Principal:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="缺少调度会话")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = request.app.state.issuer.verify(token)
    except SessionError as exc:
        raise HTTPException(status_code=401, detail=exc.message) from exc
    return Principal(badge=payload["badge"], display=payload["display"])
