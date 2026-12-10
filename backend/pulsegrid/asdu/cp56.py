"""CP24 / CP56 时标。无效位或越界都不当成可用时间。"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TimeTag:
    ok: bool
    text: str
    detail: str


def _ms_parts(raw: int) -> tuple[int, int]:
    return raw // 1000, raw % 1000


def parse_cp24(blob: bytes) -> TimeTag:
    if len(blob) != 3:
        return TimeTag(False, "", "CP24长度不是3字节")
    millis = blob[0] | (blob[1] << 8)
    minute = blob[2] & 0x3F
    if blob[2] & 0x80:
        return TimeTag(False, "", "CP24无效位已置")
    if millis > 59999 or minute > 59:
        return TimeTag(False, "", "CP24毫秒或分钟越界")
    second, milli = _ms_parts(millis)
    return TimeTag(True, f"{minute:02d}:{second:02d}.{milli:03d}", "")


def parse_cp56(blob: bytes) -> TimeTag:
    if len(blob) != 7:
        return TimeTag(False, "", "CP56长度不是7字节")
    millis = blob[0] | (blob[1] << 8)
    if blob[2] & 0x80:
        return TimeTag(False, "", "CP56无效位已置")
    minute = blob[2] & 0x3F
    hour = blob[3] & 0x1F
    day = blob[4] & 0x1F
    month = blob[5] & 0x0F
    year = blob[6] & 0x7F
    if millis > 59999 or minute > 59 or hour > 23:
        return TimeTag(False, "", "CP56时分秒越界")
    if day < 1 or day > 31 or month < 1 or month > 12 or year > 99:
        return TimeTag(False, "", "CP56日期越界")
    second, milli = _ms_parts(millis)
    text = f"{2000 + year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{second:02d}.{milli:03d}"
    return TimeTag(True, text, "")


def pack_cp56(year: int, month: int, day: int, hour: int, minute: int, second: int, millis: int = 0, invalid: bool = False) -> bytes:
    total = second * 1000 + millis
    minute_byte = minute & 0x3F
    if invalid:
        minute_byte |= 0x80
    year_byte = (year - 2000) & 0x7F if year >= 2000 else year & 0x7F
    return bytes((total & 0xFF, (total >> 8) & 0xFF, minute_byte, hour & 0x1F, day & 0x1F, month & 0x0F, year_byte))
