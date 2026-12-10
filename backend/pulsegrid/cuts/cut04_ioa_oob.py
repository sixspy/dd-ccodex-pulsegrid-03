"""空桩：IOA越界。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "IOA越界"
CUT_ID = 4


def _lie(sample: dict) -> bool:
    if "ioa" not in sample:
        return False
    low = int(sample.get("low", 0))
    high = int(sample.get("high", 16777215))
    ioa = int(sample["ioa"])
    return ioa < low or ioa > high


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "信息体地址是否落在点表"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "IOA越界样本命中，桩未武装"
    else:
        detail = "未命中IOA越界"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
