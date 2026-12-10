"""空桩：双主站争用。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "双主站争用"
CUT_ID = 7


def _lie(sample: dict) -> bool:
    holders = sample.get("holders") or []
    unacked = int(sample.get("unacked", 0))
    if unacked <= 0 or len(holders) < 2:
        return False
    return len({str(item) for item in holders if item}) > 1


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "未确认窗口上的第二张工牌"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "双主站争用样本命中，桩未武装"
    else:
        detail = "未命中双主站争用"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
