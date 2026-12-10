"""空桩：ASDU类型未登记。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "ASDU类型未登记"
CUT_ID = 2


def _lie(sample: dict) -> bool:
    type_id = sample.get("type_id")
    registered = sample.get("registered") or []
    if type_id is None:
        return False
    return int(type_id) not in {int(item) for item in registered}


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "类型标识是否落在目录"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "ASDU类型未登记样本命中，桩未武装"
    else:
        detail = "未命中ASDU类型未登记"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
