"""当班口令只落哈希，登录时做定长比较。"""

from __future__ import annotations

import hashlib
import hmac


def seal_pin(badge: str, pin: str) -> str:
    material = f"pulsegrid|{badge}|{pin}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def pin_matches(badge: str, pin: str, stored: str) -> bool:
    actual = seal_pin(badge, pin)
    if len(actual) != len(stored):
        return False
    return hmac.compare_digest(actual, stored)
