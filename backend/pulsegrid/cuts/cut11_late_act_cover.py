"""空桩：激活确认迟到覆盖。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "激活确认迟到覆盖"
CUT_ID = 11


def _lie(sample: dict) -> bool:
    if "act_at" not in sample or "cover_at" not in sample:
        return False
    return int(sample["cover_at"]) < int(sample["act_at"]) and bool(sample.get("wrote_over"))


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "更早的激活确认盖住新值"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "激活确认迟到覆盖样本命中，桩未武装"
    else:
        detail = "未命中激活确认迟到覆盖"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
