"""空桩：远动日志半写。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "远动日志半写"
CUT_ID = 13


def _lie(sample: dict) -> bool:
    if "inbox_frames" not in sample or "ledger_rows" not in sample:
        return False
    frames = int(sample["inbox_frames"])
    rows = int(sample["ledger_rows"])
    if frames <= 0:
        return False
    return rows not in {0, frames}


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "入箱帧数和册上行数对不齐"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "远动日志半写样本命中，桩未武装"
    else:
        detail = "未命中远动日志半写"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
