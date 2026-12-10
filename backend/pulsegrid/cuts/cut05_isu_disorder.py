"""空桩：I/S/U乱序。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "I/S/U乱序"
CUT_ID = 5


def _lie(sample: dict) -> bool:
    kinds = sample.get("kinds") or []
    if not kinds:
        return False
    seen_start = False
    for kind in kinds:
        if kind in {"STARTDT_ACT", "STARTDT_CON", "U"}:
            seen_start = True
        if kind == "I" and not seen_start and sample.get("require_start"):
            return True
    return False


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "I帧是否出现在启动之前"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "I/S/U乱序样本命中，桩未武装"
    else:
        detail = "未命中I/S/U乱序"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
