"""空桩：积压窗超时假绿。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "积压窗超时假绿"
CUT_ID = 12


def _lie(sample: dict) -> bool:
    if "unacked" not in sample or "k" not in sample:
        return False
    return int(sample["unacked"]) > int(sample["k"]) and bool(sample.get("marked_ok"))


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "积压超过k仍显示通过"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "积压窗超时假绿样本命中，桩未武装"
    else:
        detail = "未命中积压窗超时假绿"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
