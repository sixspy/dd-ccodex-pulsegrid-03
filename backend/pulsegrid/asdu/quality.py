"""SIQ、DIQ、QDS 品质位的中文读法。"""

from __future__ import annotations


def _join(flags: list[str]) -> str:
    if not flags:
        return "正常"
    return "、".join(flags)


def siq_text(byte: int) -> tuple[str, str]:
    state = "合" if byte & 0x01 else "分"
    flags: list[str] = []
    if byte & 0x10:
        flags.append("闭锁")
    if byte & 0x20:
        flags.append("取代")
    if byte & 0x40:
        flags.append("非当前")
    if byte & 0x80:
        flags.append("无效")
    return state, _join(flags)


def diq_text(byte: int) -> tuple[str, str]:
    dpi = byte & 0x03
    state = {0: "中间态", 1: "分", 2: "合", 3: "不定"}.get(dpi, "不定")
    flags: list[str] = []
    if byte & 0x10:
        flags.append("闭锁")
    if byte & 0x20:
        flags.append("取代")
    if byte & 0x40:
        flags.append("非当前")
    if byte & 0x80:
        flags.append("无效")
    return state, _join(flags)


def qds_text(byte: int) -> str:
    flags: list[str] = []
    if byte & 0x01:
        flags.append("溢出")
    if byte & 0x10:
        flags.append("闭锁")
    if byte & 0x20:
        flags.append("取代")
    if byte & 0x40:
        flags.append("非当前")
    if byte & 0x80:
        flags.append("无效")
    return _join(flags)


def qos_text(byte: int) -> str:
    ql = byte & 0x7F
    select = "选择" if byte & 0x80 else "执行"
    return f"{select} 限定词{ql}"
