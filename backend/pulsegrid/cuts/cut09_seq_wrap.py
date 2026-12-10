"""空桩：序列号回绕。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "序列号回绕"
CUT_ID = 9


def _lie(sample: dict) -> bool:
    if "expected" not in sample or "got" not in sample:
        return False
    expected = int(sample["expected"]) % 32768
    got = int(sample["got"]) % 32768
    wrapped = expected > 32700 and got < 128
    return got != expected and not wrapped


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "15位序号跨过32767"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "序列号回绕样本命中，桩未武装"
    else:
        detail = "未命中序列号回绕"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
