"""单帧裁决，供入册、隔离或仅记链路。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FrameVerdict:
    index: int
    kind: str
    disposition: str
    summary: str
    reason_code: str = ""
    reason_text: str = ""
    type_id: int | None = None
    type_name: str = ""
    cot: int | None = None
    cot_name: str = ""
    common_addr: int | None = None
    ioa: int | None = None
    ns: int | None = None
    nr: int | None = None
    hex_slice: str = ""
    bay_code: str = ""
    objects: list[dict] = field(default_factory=list)
    # 仅 disposition == "rejected" 时填写，标明 COT 错绑的处置口径（甲路径 STATELESS_REJECT）。
    policy: str = ""

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "kind": self.kind,
            "disposition": self.disposition,
            "summary": self.summary,
            "reason_code": self.reason_code,
            "reason_text": self.reason_text,
            "type_id": self.type_id,
            "type_name": self.type_name,
            "cot": self.cot,
            "cot_name": self.cot_name,
            "common_addr": self.common_addr,
            "ioa": self.ioa,
            "ns": self.ns,
            "nr": self.nr,
            "hex_slice": self.hex_slice,
            "bay_code": self.bay_code,
            "objects": self.objects,
            "policy": self.policy,
        }
