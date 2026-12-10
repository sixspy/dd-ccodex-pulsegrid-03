"""工牌登录签发 HMAC 会话。校验靠签名与到期时间，不在内存里记一张令牌表。"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass


class SessionError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


@dataclass(frozen=True)
class Principal:
    badge: str
    display: str


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64d(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


class HmacSessionIssuer:
    def __init__(self, secret: bytes, ttl_seconds: int = 43200):
        if not secret:
            raise ValueError("HMAC 密钥为空")
        self._secret = secret
        self._ttl = ttl_seconds

    def issue(self, badge: str, display: str) -> str:
        now = int(time.time())
        payload = {
            "badge": badge,
            "display": display,
            "iat": now,
            "exp": now + self._ttl,
            "nonce": secrets.token_urlsafe(8),
        }
        raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        sig = hmac.new(self._secret, raw, hashlib.sha256).hexdigest()
        return f"{_b64e(raw)}.{sig}"

    def verify(self, token: str) -> dict:
        if not token or token.count(".") != 1:
            raise SessionError("会话格式不对")
        body_b64, sig = token.split(".", 1)
        if not sig or any(ch not in "0123456789abcdef" for ch in sig.lower()):
            raise SessionError("会话格式不对")
        try:
            raw = _b64d(body_b64)
        except Exception as exc:
            raise SessionError("会话格式不对") from exc
        expect = hmac.new(self._secret, raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expect, sig.lower()):
            raise SessionError("会话签名不符")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SessionError("会话格式不对") from exc
        if not isinstance(payload, dict):
            raise SessionError("会话格式不对")
        badge = payload.get("badge")
        display = payload.get("display")
        exp = payload.get("exp")
        if not isinstance(badge, str) or not isinstance(display, str) or not isinstance(exp, int):
            raise SessionError("会话格式不对")
        if exp < int(time.time()):
            raise SessionError("会话已过期")
        return payload
