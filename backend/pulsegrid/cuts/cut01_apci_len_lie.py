"""空桩：APCI长度谎称。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "APCI长度谎称"
CUT_ID = 1


def _lie(sample: dict) -> bool:
    if "declared" not in sample or "actual" not in sample:
        return False
    return int(sample["declared"]) != int(sample["actual"])


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "比较声明长度和缓冲实长"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "APCI长度谎称样本命中，桩未武装"
    else:
        detail = "未命中APCI长度谎称"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
