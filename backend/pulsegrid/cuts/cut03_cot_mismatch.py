"""空桩：COT错绑。不写遥测册，调度台也不挂这条。"""

from __future__ import annotations

TITLE = "COT错绑"
CUT_ID = 3


def _lie(sample: dict) -> bool:
    direction = sample.get("direction")
    cot = sample.get("cot")
    if direction is None or cot is None:
        return False
    cot = int(cot)
    if direction == "monitor":
        return cot in {6, 7, 8, 9, 10}
    if direction == "control":
        return cot in {1, 2, 3}
    return False


def describe() -> dict:
    return {"id": CUT_ID, "title": TITLE, "armed": False, "watches": "传送原因与方向"}


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "COT错绑样本命中，桩未武装"
    else:
        detail = "未命中COT错绑"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "detail": detail}
