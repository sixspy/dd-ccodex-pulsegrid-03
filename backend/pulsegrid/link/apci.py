"""IEC 60870-5-104 APCI。起始 0x68，长度，四字节控制域，I/S/U。"""

from __future__ import annotations

from dataclasses import dataclass

U_NAMES = {
    0x07: "STARTDT_ACT",
    0x0B: "STARTDT_CON",
    0x13: "STOPDT_ACT",
    0x23: "STOPDT_CON",
    0x43: "TESTFR_ACT",
    0x83: "TESTFR_CON",
}

U_LABELS = {
    "STARTDT_ACT": "启动传输激活",
    "STARTDT_CON": "启动传输确认",
    "STOPDT_ACT": "停止传输激活",
    "STOPDT_CON": "停止传输确认",
    "TESTFR_ACT": "测试帧激活",
    "TESTFR_CON": "测试帧确认",
}


@dataclass
class ApciView:
    kind: str
    length: int
    ns: int | None
    nr: int | None
    u_name: str
    asdu: bytes
    error: str
    raw: bytes

    @property
    def u_label(self) -> str:
        return U_LABELS.get(self.u_name, self.u_name)


def _blank(frame: bytes) -> ApciView:
    return ApciView("BAD", 0, None, None, "", b"", "", frame)


def _seq(lo: int, hi: int) -> int:
    return ((hi << 8) | lo) >> 1


def parse_apci(frame: bytes) -> ApciView:
    view = _blank(frame)
    if len(frame) < 6 or frame[0] != 0x68:
        view.error = "APCI_START"
        return view
    length = frame[1]
    view.length = length
    if length < 4 or length > 253 or length != len(frame) - 2:
        view.error = "APCI_LEN"
        return view
    c0, c1, c2, c3 = frame[2], frame[3], frame[4], frame[5]
    view.asdu = frame[6:]
    if c0 & 0x01 == 0:
        view.kind = "I"
        view.ns = _seq(c0, c1)
        view.nr = _seq(c2, c3)
        return view
    if c0 & 0x03 == 0x01:
        if length != 4:
            view.error = "S_TAIL"
            return view
        if c1 != 0:
            view.error = "S_FORM"
            return view
        view.kind = "S"
        view.nr = _seq(c2, c3)
        return view
    if length != 4 or c1 or c2 or c3:
        view.error = "U_TAIL"
        return view
    name = U_NAMES.get(c0, "")
    if not name:
        view.error = "U_UNKNOWN"
        return view
    view.kind = "U"
    view.u_name = name
    return view
