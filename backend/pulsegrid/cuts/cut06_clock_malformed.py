"""空桩：时钟同步畸形。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "时钟同步畸形"
CUT_ID = 6


def _lie(sample: dict) -> bool:
    if "millis" not in sample:
        return False
    millis = int(sample.get("millis", 0))
    minute = int(sample.get("minute", 0))
    hour = int(sample.get("hour", 0))
    day = int(sample.get("day", 1))
    month = int(sample.get("month", 1))
    return millis > 59999 or minute > 59 or hour > 23 or day < 1 or day > 31 or month < 1 or month > 12


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "CP56字段范围"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "时钟同步畸形样本命中，桩未武装"
    else:
        detail = "未命中时钟同步畸形"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
