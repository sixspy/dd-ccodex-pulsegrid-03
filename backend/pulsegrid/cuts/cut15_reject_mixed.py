"""空桩：拒收廊混读假绿。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "拒收廊混读假绿"
CUT_ID = 15


def _lie(sample: dict) -> bool:
    return bool(sample.get("quarantine")) and bool(sample.get("shown_as_pass"))


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "隔离帧被读成通过"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "拒收廊混读假绿样本命中，桩未武装"
    else:
        detail = "未命中拒收廊混读假绿"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
