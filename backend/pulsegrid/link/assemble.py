"""组 104 APDU，供种子批次与测试夹具使用。"""

from __future__ import annotations


def pack_seq(number: int) -> tuple[int, int]:
    if number < 0 or number > 32767:
        raise ValueError("序列号超出15位")
    word = number << 1
    return word & 0xFF, (word >> 8) & 0xFF


def encode_i(ns: int, nr: int, asdu: bytes) -> bytes:
    a, b = pack_seq(ns)
    c, d = pack_seq(nr)
    body = bytes((a, b, c, d)) + asdu
    if len(body) > 253:
        raise ValueError("APDU超长")
    return bytes((0x68, len(body))) + body


def encode_s(nr: int) -> bytes:
    c, d = pack_seq(nr)
    return bytes((0x68, 4, 0x01, 0x00, c, d))


def encode_u(control: int) -> bytes:
    return bytes((0x68, 4, control & 0xFF, 0, 0, 0))
