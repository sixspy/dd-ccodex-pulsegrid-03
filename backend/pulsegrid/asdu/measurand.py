"""信息体元素译码：单双点、测量、命令限定词。"""

from __future__ import annotations

import struct
from dataclasses import dataclass

from pulsegrid.asdu.cp56 import parse_cp24, parse_cp56
from pulsegrid.asdu.quality import diq_text, qds_text, qos_text, siq_text
from pulsegrid.asdu.type_catalog import TypeSpec

_TIME_LEN = {0: 0, 24: 3, 56: 7}
_FLOAT_TYPES = {13, 14, 36, 50, 63, 112}
_SCALED_TYPES = {11, 12, 35, 49, 62, 111}
_NORM_TYPES = {9, 10, 34, 48, 61, 110}
ENGINEERING_TYPES = _FLOAT_TYPES | _SCALED_TYPES


@dataclass
class ElementView:
    value_text: str
    quality: str
    time_tag: str
    numeric: float | None = None


class ClockError(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


def _step_text(blob: bytes) -> tuple[str, str, float]:
    raw7 = blob[0] & 0x7F
    if raw7 & 0x40:
        raw7 -= 0x80
    transient = " 过渡" if blob[0] & 0x80 else ""
    quality = qds_text(blob[1]) if len(blob) > 1 else "正常"
    return f"档位{raw7}{transient}", quality, float(raw7)


def _float_text(blob: bytes) -> tuple[str, str, float]:
    number = struct.unpack_from("<f", blob)[0]
    quality = qds_text(blob[4]) if len(blob) > 4 else "正常"
    return f"{number:.3f}", quality, float(number)


def _norm_text(blob: bytes) -> tuple[str, str, float]:
    raw = struct.unpack_from("<h", blob)[0]
    number = raw / 32768.0
    quality = qds_text(blob[2]) if len(blob) > 2 else "正常"
    return f"{number:.4f}", quality, number


def _scaled_text(blob: bytes) -> tuple[str, str, float]:
    raw = struct.unpack_from("<h", blob)[0]
    quality = qds_text(blob[2]) if len(blob) > 2 else "正常"
    return str(raw), quality, float(raw)


def _counter_text(blob: bytes) -> tuple[str, str, float]:
    count = struct.unpack_from("<i", blob)[0]
    seq = blob[4] & 0x1F if len(blob) > 4 else 0
    carry = " 进位" if len(blob) > 4 and blob[4] & 0x20 else ""
    invalid = "无效" if len(blob) > 4 and blob[4] & 0x80 else "正常"
    return f"计数{count} 序{seq}{carry}", invalid, float(count)


def _command_bit(blob: bytes, labels: dict[int, str]) -> str:
    code = blob[0] & 0x03
    select = "选择" if blob[0] & 0x80 else "执行"
    qu = (blob[0] >> 2) & 0x1F
    name = labels.get(code, f"码{code}")
    return f"{select}{name} 限定词{qu}"


def render_value(type_id: int, blob: bytes) -> ElementView:
    if type_id in {1, 2, 30}:
        state, quality = siq_text(blob[0])
        return ElementView(state, quality, "")
    if type_id in {3, 4, 31}:
        state, quality = diq_text(blob[0])
        return ElementView(state, quality, "")
    if type_id in {5, 6, 32}:
        text, quality, number = _step_text(blob)
        return ElementView(text, quality, "", number)
    if type_id in {7, 8, 33, 51, 64}:
        bits = blob[:4].hex()
        quality = qds_text(blob[4]) if type_id in {7, 8, 33} and len(blob) > 4 else "正常"
        return ElementView(f"比特串{bits}", quality, "")
    if type_id in _NORM_TYPES:
        text, quality, number = _norm_text(blob)
        return ElementView(text, quality, "", number)
    if type_id in _SCALED_TYPES:
        text, quality, number = _scaled_text(blob)
        return ElementView(text, quality, "", number)
    if type_id in _FLOAT_TYPES:
        text, quality, number = _float_text(blob)
        return ElementView(text, quality, "", number)
    if type_id in {15, 16, 37}:
        text, quality, number = _counter_text(blob)
        return ElementView(text, quality, "", number)
    if type_id in {45, 58}:
        return ElementView(_command_bit(blob, {0: "分", 1: "合"}), "正常", "")
    if type_id in {46, 59}:
        return ElementView(_command_bit(blob, {0: "不许", 1: "分", 2: "合", 3: "不许"}), "正常", "")
    if type_id in {47, 60}:
        return ElementView(_command_bit(blob, {0: "不许", 1: "降", 2: "升", 3: "不许"}), "正常", "")
    if type_id == 70 and blob:
        coi = blob[0]
        after = "电源合上后" if coi & 0x7F == 0 else f"原因码{coi & 0x7F}"
        local = " 当地参数改变" if coi & 0x80 else ""
        return ElementView(f"初始化结束 {after}{local}", "正常", "")
    if type_id == 100 and blob:
        qoi = blob[0]
        if qoi == 20:
            text = "站召唤"
        elif 21 <= qoi <= 36:
            text = f"第{qoi - 20}组召唤"
        else:
            text = f"召唤限定词{qoi}"
        return ElementView(text, "正常", "")
    if type_id == 101 and blob:
        return ElementView(f"计数量冻结限定词{blob[0]}", "正常", "")
    if type_id == 102:
        return ElementView("读", "正常", "")
    if type_id == 103:
        return ElementView("对时", "正常", "")
    if type_id in {104, 107} and len(blob) >= 2:
        word = blob[0] | (blob[1] << 8)
        return ElementView(f"测试字{word:04X}", "正常", "")
    if type_id == 105 and blob:
        return ElementView(f"复位限定词{blob[0]}", "正常", "")
    if type_id == 113 and blob:
        return ElementView(f"参数激活限定词{blob[0]}", "正常", "")
    return ElementView(blob.hex() if blob else "空", "正常", "")


def render_element(spec: TypeSpec, blob: bytes) -> ElementView:
    time_len = _TIME_LEN.get(spec.has_time, 0)
    if len(blob) != spec.info_width:
        raise ValueError("信息体宽度与目录不一致")
    if spec.info_width < time_len:
        raise ValueError("时标比信息体还长")
    value = blob[: spec.info_width - time_len] if time_len else blob
    tbytes = blob[spec.info_width - time_len :] if time_len else b""
    time_tag = ""
    parsed = None
    if time_len == 3:
        parsed = parse_cp24(tbytes)
    elif time_len == 7:
        parsed = parse_cp56(tbytes)
    if parsed is not None:
        if not parsed.ok:
            raise ClockError(parsed.detail)
        time_tag = parsed.text
    if spec.info_width == time_len:
        view = render_value(spec.type_id, b"")
    else:
        view = render_value(spec.type_id, value)
        if spec.direction != "monitor" and spec.type_id in {48, 49, 61, 62, 110, 111} and len(value) >= 3:
            view = ElementView(view.value_text, qos_text(value[2]), "", view.numeric)
        if spec.direction != "monitor" and spec.type_id in {50, 63, 112} and len(value) >= 5:
            view = ElementView(view.value_text, qos_text(value[4]), "", view.numeric)
    return ElementView(view.value_text, view.quality, time_tag, view.numeric)
