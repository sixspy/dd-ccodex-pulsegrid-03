"""冷启动演示批次。只覆盖已启动的青浦远动，张江保持停传。"""

from __future__ import annotations

import struct

from pulsegrid.asdu.decode import build_asdu
from pulsegrid.link.assemble import encode_i


def demo_batches() -> list[dict]:
    spi = build_asdu(1, 3, 11, [(1011, bytes((1,)))])
    voltage = build_asdu(13, 3, 11, [(1001, struct.pack("<f", 110.2) + bytes((0,)))])
    live = encode_i(0, 0, spi) + encode_i(1, 0, voltage)
    lied_src = encode_i(0, 0, spi)
    lied = bytes((0x68, 0x2A)) + lied_src[2:]
    return [
        {"batch_no": "SEED-QP-LIVE", "hex_body": live.hex(), "note": "青浦母线电压与接地刀"},
        {"batch_no": "SEED-QP-LIE", "hex_body": lied.hex(), "note": "长度字节大于实收"},
    ]
