"""空桩：信息体半截。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "信息体半截"
CUT_ID = 8


def _lie(sample: dict) -> bool:
    if "need" not in sample or "got" not in sample:
        return False
    return int(sample["got"]) < int(sample["need"])


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "信息体实收短于目录宽度"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "信息体半截样本命中，桩未武装"
    else:
        detail = "未命中信息体半截"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
