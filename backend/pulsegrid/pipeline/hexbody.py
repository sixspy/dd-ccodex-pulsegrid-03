"""十六进制切帧。按 0x68 与长度字节行走，长度对不上就整段停下。"""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEX = set("0123456789abcdefABCDEF")
_CA = re.compile(r"(?:公共地址|CA)\s*(\d{1,5})", re.IGNORECASE)


class HexSyntax(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


@dataclass
class FrameSlice:
    raw: bytes
    garbage: bool = False
    broken: bool = False
    declared: int | None = None


def parse_hex(text: str) -> bytes:
    cleaned: list[str] = []
    for char in text.strip():
        if char in " \t\r\n,:":
            continue
        if char not in _HEX:
            raise HexSyntax("含有非十六进制字符")
        cleaned.append(char)
    if not cleaned:
        raise HexSyntax("十六进制为空")
    if len(cleaned) % 2:
        raise HexSyntax("十六进制长度为奇数")
    if len(cleaned) > 16384:
        raise HexSyntax("十六进制过长")
    return bytes.fromhex("".join(cleaned))


def split_apdu(buf: bytes) -> list[FrameSlice]:
    slices: list[FrameSlice] = []
    index = 0
    size = len(buf)
    while index < size:
        if buf[index] != 0x68:
            end = index + 1
            while end < size and buf[end] != 0x68:
                end += 1
            slices.append(FrameSlice(raw=buf[index:end], garbage=True))
            index = end
            continue
        if index + 1 >= size:
            slices.append(FrameSlice(raw=buf[index:], broken=True))
            break
        declared = buf[index + 1]
        need = 2 + declared
        if declared < 4 or declared > 253 or index + need > size:
            slices.append(FrameSlice(raw=buf[index:], broken=True, declared=declared))
            break
        slices.append(FrameSlice(raw=buf[index : index + need], declared=declared))
        index += need
    return slices


def ca_hint(note: str) -> int | None:
    match = _CA.search(note or "")
    if not match:
        return None
    value = int(match.group(1))
    if value > 65535:
        return None
    return value
