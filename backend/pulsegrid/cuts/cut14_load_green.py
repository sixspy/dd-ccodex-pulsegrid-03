"""空桩：负载板越阈齐套。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "负载板越阈齐套"
CUT_ID = 14


def _lie(sample: dict) -> bool:
    if "value" not in sample or "high" not in sample:
        return False
    return float(sample["value"]) > float(sample["high"]) and bool(sample.get("suite_ok"))


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "越限仍被标成齐套"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "负载板越阈齐套样本命中，桩未武装"
    else:
        detail = "未命中负载板越阈齐套"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
