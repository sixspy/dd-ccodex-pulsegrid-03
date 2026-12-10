"""ASDU 视图：类型、VSQ、传送原因、公共地址、信息体序列。"""

from __future__ import annotations

from dataclasses import dataclass, field

from pulsegrid.asdu.cot_book import cot_label
from pulsegrid.asdu.measurand import ClockError, render_element
from pulsegrid.asdu.type_catalog import TypeCatalog, TypeSpec


@dataclass
class InfoObject:
    ioa: int
    value_text: str
    quality: str
    time_tag: str
    numeric: float | None = None
    bay_code: str = ""
    raw_hex: str = ""


@dataclass
class AsduView:
    type_id: int = 0
    type_name: str = ""
    mnemonic: str = ""
    direction: str = ""
    formal: int = 1
    count: int = 0
    sequential: bool = False
    cot: int = 0
    cot_name: str = ""
    originator: int = 0
    common_addr: int = 0
    objects: list[InfoObject] = field(default_factory=list)
    error_code: str = ""
    error_text: str = ""


def ioa_bytes(ioa: int) -> bytes:
    if ioa < 0 or ioa > 0xFFFFFF:
        raise ValueError("IOA超出三字节")
    return bytes((ioa & 0xFF, (ioa >> 8) & 0xFF, (ioa >> 16) & 0xFF))


def read_ioa(blob: bytes) -> int:
    return blob[0] | (blob[1] << 8) | (blob[2] << 16)


def build_asdu(
    type_id: int,
    cot: int,
    common_addr: int,
    objects: list[tuple[int, bytes]],
    *,
    sequential: bool = False,
    origin: int = 0,
) -> bytes:
    if not objects:
        raise ValueError("至少要有一个信息体")
    if len(objects) > 127:
        raise ValueError("VSQ个数超出")
    vsq = len(objects) | (0x80 if sequential else 0)
    head = bytes((type_id & 0xFF, vsq, cot & 0xFF, origin & 0xFF, common_addr & 0xFF, (common_addr >> 8) & 0xFF))
    if sequential:
        first_ioa, first_el = objects[0]
        width = len(first_el)
        blob = ioa_bytes(first_ioa) + first_el
        for _ioa, element in objects[1:]:
            if len(element) != width:
                raise ValueError("顺序信息体宽度不一致")
            blob += element
        return head + blob
    blob = b""
    for ioa, element in objects:
        blob += ioa_bytes(ioa) + element
    return head + blob


def _fail(view: AsduView, code: str, text: str) -> AsduView:
    view.error_code = code
    view.error_text = text
    view.objects = []
    return view


def _one_object(spec: TypeSpec, ioa: int, element: bytes) -> InfoObject:
    rendered = render_element(spec, element)
    return InfoObject(ioa, rendered.value_text, rendered.quality, rendered.time_tag, rendered.numeric, "", element.hex())


def decode_asdu(payload: bytes, catalog: TypeCatalog) -> AsduView:
    view = AsduView()
    if len(payload) < 6:
        return _fail(view, "ASDU_HEAD", "ASDU头部不足6字节")
    view.type_id = payload[0]
    vsq = payload[1]
    view.count = vsq & 0x7F
    view.sequential = bool(vsq & 0x80)
    view.cot = payload[2]
    view.originator = payload[3]
    view.cot_name = cot_label(view.cot)
    view.common_addr = payload[4] | (payload[5] << 8)
    if view.count <= 0:
        return _fail(view, "ASDU_HEAD", "VSQ信息体个数为0")
    spec = catalog.get(view.type_id)
    if spec is None:
        return _fail(view, "TYPE_UNREG", f"类型{view.type_id}未在目录登记")
    view.type_name = spec.title_zh
    view.mnemonic = spec.mnemonic
    view.direction = spec.direction
    view.formal = spec.formal
    body = payload[6:]
    width = spec.info_width
    try:
        if view.sequential:
            need = 3 + view.count * width
            if len(body) < need:
                return _fail(view, "INFO_HALF", f"顺序信息体需要{need}字节，实有{len(body)}")
            if len(body) > need:
                return _fail(view, "INFO_TAIL", f"顺序信息体多出{len(body) - need}字节")
            base = read_ioa(body[:3])
            for offset in range(view.count):
                start = 3 + offset * width
                view.objects.append(_one_object(spec, base + offset, body[start : start + width]))
        else:
            cursor = 0
            for _index in range(view.count):
                if len(body) - cursor < 3 + width:
                    return _fail(view, "INFO_HALF", "信息体在地址或元素处被截断")
                ioa = read_ioa(body[cursor : cursor + 3])
                cursor += 3
                view.objects.append(_one_object(spec, ioa, body[cursor : cursor + width]))
                cursor += width
            if cursor != len(body):
                return _fail(view, "INFO_TAIL", f"信息体后仍有{len(body) - cursor}字节")
    except ClockError as exc:
        return _fail(view, "CLOCK_BAD", exc.detail)
    except ValueError as exc:
        return _fail(view, "INFO_HALF", str(exc))
    return view
