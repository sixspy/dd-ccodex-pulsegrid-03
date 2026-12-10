"""空桩：测试帧冒充正式。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "测试帧冒充正式"
CUT_ID = 10


def _lie(sample: dict) -> bool:
    kind = str(sample.get("frame_kind") or "")
    booked = bool(sample.get("booked_formal"))
    return booked and kind in {"TESTFR", "C_TS_NA_1", "C_TS_TA_1"}


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "测试帧被记成正式遥测"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "测试帧冒充正式样本命中，桩未武装"
    else:
        detail = "未命中测试帧冒充正式"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
