from pathlib import Path

from pulsegrid.asdu.cp56 import pack_cp56, parse_cp56
from pulsegrid.asdu.decode import build_asdu
from pulsegrid.link.apci import parse_apci
from pulsegrid.link.assemble import encode_i, encode_s, encode_u
from pulsegrid.link.seq_window import SeqWindow

ROOT = Path(__file__).resolve().parents[1]


def spi_hex(ns=0, ca=11, ioa=1011, cot=3, spi=1):
    asdu = build_asdu(1, cot, ca, [(ioa, bytes((spi,)))])
    return encode_i(ns, 0, asdu).hex()


def test_known_spi_hex_and_kinds():
    frame = bytes.fromhex(spi_hex())
    assert frame.hex() == "680e00000000010103000b00f3030001"
    view = parse_apci(frame)
    assert view.kind == "I" and view.ns == 0 and view.error == ""
    s_view = parse_apci(encode_s(5))
    assert s_view.kind == "S" and s_view.nr == 5
    u_view = parse_apci(encode_u(0x07))
    assert u_view.kind == "U" and u_view.u_name == "STARTDT_ACT"


def test_seq_window_wrap_and_backlog():
    window = SeqWindow(32767, 0, 0, "传输中", k_max=12, w_max=8)
    assert window.observe_i(32767, 0).ok
    assert window.expected_ns == 0
    assert window.observe_i(0, 1).ok
    gap = window.observe_i(5, 0)
    assert not gap.ok and gap.reason == "SEQ_GAP"
    blocked = SeqWindow(0, 12, 0, "传输中", k_max=12)
    assert blocked.observe_i(0, 0).reason == "BACKLOG"
    stopped = SeqWindow(0, 0, 0, "停传")
    assert stopped.observe_i(0, 0).reason == "LINK_STOPPED"


def test_cp56_invalid_and_roundtrip():
    bad = parse_cp56(b"\xff\xff\x00\x00\x01\x01\x00")
    assert not bad.ok
    raw = pack_cp56(2026, 12, 9, 21, 40, 1, 32)
    parsed = parse_cp56(raw)
    assert parsed.ok
    assert parsed.text.startswith("2026-12-09 21:40:01")


def test_login_and_me(client, auth):
    bad = client.post("/api/gate/login", json={"badge": "grid01", "pin": "nope"})
    assert bad.status_code == 401
    naked = client.get("/api/gate/me")
    assert naked.status_code == 401
    me = client.get("/api/gate/me", headers=auth)
    assert me.status_code == 200
    body = me.json()
    assert body["badge"] == "grid01"
    assert body["display"] == "值班员甲"


def test_ingest_ledger_and_quarantine(client, auth):
    before = client.get("/api/ledger/telemetry", headers=auth).json()["rows"]
    preview = client.post("/api/stream/preview", headers=auth, json={"hex_body": spi_hex(), "note": ""})
    assert preview.status_code == 200
    assert preview.json()["frames"][0]["disposition"] == "ledger"
    after_preview = client.get("/api/ledger/telemetry", headers=auth).json()["rows"]
    assert len(after_preview) == len(before)
    ingested = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-SPI", "hex_body": spi_hex(), "note": "公共地址11"},
    )
    assert ingested.status_code == 200, ingested.text
    assert ingested.json()["ledger_rows"] == 1
    rows = client.get("/api/ledger/telemetry", headers=auth).json()["rows"]
    hit = [row for row in rows if row["batch_no"] == "B-SPI"]
    assert hit and hit[0]["ioa"] == 1011 and "合" in hit[0]["value_text"]
    lied = bytes.fromhex(spi_hex())
    lied = bytes((0x68, 0x2A)) + lied[2:]
    bad = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-LIE", "hex_body": lied.hex(), "note": ""},
    )
    assert bad.status_code == 200
    quar = client.get("/api/ledger/quarantine", headers=auth).json()["rows"]
    assert any(row["batch_no"] == "B-LIE" and row["reason_code"] == "APCI_LEN" for row in quar)
    board = client.get("/api/ledger/link-board", headers=auth).json()["rows"]
    assert any(row["common_addr"] == 11 and row["i_frames"] >= 1 for row in board)


def test_unreg_cot_and_stopped_link(client, auth):
    unknown = build_asdu(200, 3, 11, [(1011, bytes((1,)))])
    response = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-TYPE", "hex_body": encode_i(0, 0, unknown).hex(), "note": ""},
    )
    assert response.json()["frames"][0]["reason_code"] == "TYPE_UNREG"
    mismatch = build_asdu(1, 6, 11, [(1011, bytes((1,)))])
    response = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-COT", "hex_body": encode_i(1, 0, mismatch).hex(), "note": ""},
    )
    assert response.json()["frames"][0]["reason_code"] == "COT_MISMATCH"
    zj = build_asdu(1, 3, 12, [(12011, bytes((1,)))])
    stopped = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-STOP", "hex_body": encode_i(0, 0, zj).hex(), "note": ""},
    )
    assert stopped.json()["frames"][0]["reason_code"] == "LINK_STOPPED"
    started = encode_u(0x07) + encode_i(0, 0, zj)
    opened = client.post(
        "/api/stream/ingest",
        headers=auth,
        json={"batch_no": "B-START", "hex_body": started.hex(), "note": "公共地址12"},
    )
    kinds = [frame["disposition"] for frame in opened.json()["frames"]]
    assert kinds == ["link", "ledger"]


def test_yard_inbox_and_no_cut_route(client, auth):
    yard = client.get("/api/stream/yard", headers=auth)
    assert yard.status_code == 200
    names = [item["name"] for item in yard.json()["stations"]]
    assert "青浦变" in names and "张江变" in names
    inbox = client.get("/api/stream/inbox", headers=auth)
    assert inbox.status_code == 200
    spec = client.get("/openapi.json").json()
    assert all("/cut" not in path for path in spec["paths"])


def test_no_isomorphic_pair_and_loader():
    pkg = ROOT / "backend" / "pulsegrid"
    assert not (pkg / "services" / "feed.py").exists()
    assert not (pkg / "services" / "formal.py").exists()
    assert not (pkg / "auth.py").exists()
    assert not (pkg / "db.py").exists()
    assert not (pkg / "cut_registry.py").exists()
    assert not (pkg / "routes" / "api.py").exists()
    from pulsegrid.cuts.loader import load_cut_modules

    modules = load_cut_modules()
    titles = [module.describe()["title"] for module in modules]
    assert titles == [
        "APCI长度谎称",
        "ASDU类型未登记",
        "COT错绑",
        "IOA越界",
        "I/S/U乱序",
        "时钟同步畸形",
        "双主站争用",
        "信息体半截",
        "序列号回绕",
        "测试帧冒充正式",
        "激活确认迟到覆盖",
        "积压窗超时假绿",
        "远动日志半写",
        "负载板越阈齐套",
        "拒收廊混读假绿",
    ]
    for module in modules:
        report = module.run_stub({})
        assert report["armed"] is False
        assert "telemetry_ledger" not in Path(module.__file__).read_text(encoding="utf-8")
