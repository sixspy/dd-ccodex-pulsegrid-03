"""本地文件库。表：duty_ops、apdu_inbox、telemetry_ledger、quarantine_lane、link_counters、type_catalog。"""

from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from pulsegrid.security.pin_seal import seal_pin

SCHEMA = """
CREATE TABLE IF NOT EXISTS duty_ops (
    badge TEXT PRIMARY KEY,
    display TEXT NOT NULL,
    pin_hash TEXT NOT NULL,
    shift_name TEXT NOT NULL,
    bay_scope TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS apdu_inbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_no TEXT NOT NULL,
    hex_body TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    received_at TEXT NOT NULL,
    frame_count INTEGER NOT NULL,
    operator_badge TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS telemetry_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inbox_id INTEGER NOT NULL,
    batch_no TEXT NOT NULL,
    frame_index INTEGER NOT NULL,
    type_id INTEGER NOT NULL,
    type_name TEXT NOT NULL,
    cot INTEGER NOT NULL,
    cot_name TEXT NOT NULL,
    common_addr INTEGER NOT NULL,
    ioa INTEGER NOT NULL,
    value_text TEXT NOT NULL,
    quality TEXT NOT NULL,
    time_tag TEXT NOT NULL,
    ns INTEGER NOT NULL,
    nr INTEGER NOT NULL,
    bay_code TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (inbox_id) REFERENCES apdu_inbox(id)
);
CREATE TABLE IF NOT EXISTS quarantine_lane (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inbox_id INTEGER NOT NULL,
    batch_no TEXT NOT NULL,
    frame_index INTEGER NOT NULL,
    reason_code TEXT NOT NULL,
    reason_text TEXT NOT NULL,
    hex_slice TEXT NOT NULL,
    type_id INTEGER,
    common_addr INTEGER,
    ioa INTEGER,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (inbox_id) REFERENCES apdu_inbox(id)
);
CREATE TABLE IF NOT EXISTS reject_journal_lane (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inbox_id INTEGER NOT NULL,
    batch_no TEXT NOT NULL,
    frame_index INTEGER NOT NULL,
    reason_code TEXT NOT NULL,
    reason_text TEXT NOT NULL,
    type_id INTEGER,
    cot INTEGER,
    common_addr INTEGER,
    ioa INTEGER,
    policy TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (inbox_id) REFERENCES apdu_inbox(id)
);
CREATE TABLE IF NOT EXISTS link_counters (
    common_addr INTEGER PRIMARY KEY,
    peer_name TEXT NOT NULL,
    expected_ns INTEGER NOT NULL,
    unacked INTEGER NOT NULL,
    last_nr INTEGER NOT NULL,
    phase TEXT NOT NULL,
    k_max INTEGER NOT NULL,
    w_max INTEGER NOT NULL,
    u_startdt INTEGER NOT NULL,
    u_stopdt INTEGER NOT NULL,
    u_testfr INTEGER NOT NULL,
    s_frames INTEGER NOT NULL,
    i_frames INTEGER NOT NULL,
    holder_badge TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    window_state TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS type_catalog (
    type_id INTEGER PRIMARY KEY,
    mnemonic TEXT NOT NULL,
    title_zh TEXT NOT NULL,
    group_name TEXT NOT NULL,
    info_width INTEGER NOT NULL,
    has_time INTEGER NOT NULL,
    direction TEXT NOT NULL,
    formal INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_inbox_batch ON apdu_inbox(batch_no);
CREATE INDEX IF NOT EXISTS idx_tel_bay ON telemetry_ledger(bay_code, common_addr);
CREATE INDEX IF NOT EXISTS idx_quar_reason ON quarantine_lane(reason_code);
CREATE INDEX IF NOT EXISTS idx_reject_reason ON reject_journal_lane(reason_code);
"""


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class SqliteStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._conn: sqlite3.Connection | None = None
        # 单连接跨线程共享：写事务串行化，避免并发 ingest 时 lastrowid 串号与写锁互踩。
        self._tx_lock = threading.RLock()

    def connect(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path, check_same_thread=False, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        # 错绑报文集中轰炸/双通道并发时，WAL 允许读写并发，busy_timeout 避免瞬时写锁直接报错。
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA busy_timeout = 30000")
        conn.execute("PRAGMA synchronous = NORMAL")
        self._conn = conn

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    @property
    def conn(self) -> sqlite3.Connection:
        if self._conn is None:
            raise RuntimeError("文件库尚未连接")
        return self._conn

    def ensure_schema(self) -> None:
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def _count(self, table: str) -> int:
        allowed = {
            "duty_ops",
            "apdu_inbox",
            "telemetry_ledger",
            "quarantine_lane",
            "reject_journal_lane",
            "link_counters",
            "type_catalog",
        }
        if table not in allowed:
            raise ValueError("未知表")
        row = self.conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()
        return int(row["n"])

    def count_inbox(self) -> int:
        return self._count("apdu_inbox")

    def seed_reference(self, duties: list[dict], type_rows: list[dict], peers: list[dict]) -> None:
        if self._count("type_catalog") == 0:
            self.conn.executemany(
                """
                INSERT INTO type_catalog (
                    type_id, mnemonic, title_zh, group_name, info_width, has_time, direction, formal
                ) VALUES (
                    :type_id, :mnemonic, :title_zh, :group_name, :info_width, :has_time, :direction, :formal
                )
                """,
                type_rows,
            )
        if self._count("duty_ops") == 0:
            for item in duties:
                self.conn.execute(
                    """
                    INSERT INTO duty_ops (badge, display, pin_hash, shift_name, bay_scope)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        item["badge"],
                        item["display"],
                        seal_pin(item["badge"], item["pin"]),
                        item["shift_name"],
                        item["bay_scope"],
                    ),
                )
        if self._count("link_counters") == 0:
            stamp = utc_stamp()
            for peer in peers:
                self.save_link(
                    {
                        "common_addr": peer["common_addr"],
                        "peer_name": peer["peer_name"],
                        "expected_ns": 0,
                        "unacked": 0,
                        "last_nr": 0,
                        "phase": peer["phase"],
                        "k_max": peer["k_max"],
                        "w_max": peer["w_max"],
                        "u_startdt": 0,
                        "u_stopdt": 0,
                        "u_testfr": 0,
                        "s_frames": 0,
                        "i_frames": 0,
                        "holder_badge": "",
                        "last_seen": stamp,
                        "window_state": peer["phase"],
                    }
                )
        self.conn.commit()

    def duty_by_badge(self, badge: str) -> dict | None:
        row = self.conn.execute("SELECT * FROM duty_ops WHERE badge = ?", (badge,)).fetchone()
        return dict(row) if row else None

    def list_types(self) -> list[dict]:
        return [dict(row) for row in self.conn.execute("SELECT * FROM type_catalog ORDER BY type_id")]

    def list_link_board(self) -> list[dict]:
        return [dict(row) for row in self.conn.execute("SELECT * FROM link_counters ORDER BY common_addr")]

    def list_inbox(self, limit: int = 40) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT id, batch_no, hex_body, note, received_at, frame_count, operator_badge
            FROM apdu_inbox ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def list_telemetry(self, limit: int = 200, bay: str = "") -> list[dict]:
        if bay:
            rows = self.conn.execute(
                "SELECT * FROM telemetry_ledger WHERE bay_code = ? ORDER BY id DESC LIMIT ?",
                (bay, limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM telemetry_ledger ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def list_quarantine(self, limit: int = 200) -> list[dict]:
        rows = self.conn.execute(
            "SELECT * FROM quarantine_lane ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def list_reject_journal(self, limit: int = 200) -> list[dict]:
        # 甲路径拒译册：只有摘要字段，没有坏帧载荷列。
        rows = self.conn.execute(
            "SELECT * FROM reject_journal_lane ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def insert_inbox(self, batch_no: str, hex_body: str, note: str, frame_count: int, badge: str) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO apdu_inbox (batch_no, hex_body, note, received_at, frame_count, operator_badge)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (batch_no, hex_body, note, utc_stamp(), frame_count, badge),
        )
        return int(cur.lastrowid)

    def insert_telemetry(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO telemetry_ledger (
                inbox_id, batch_no, frame_index, type_id, type_name, cot, cot_name,
                common_addr, ioa, value_text, quality, time_tag, ns, nr, bay_code, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["inbox_id"],
                row["batch_no"],
                row["frame_index"],
                row["type_id"],
                row["type_name"],
                row["cot"],
                row["cot_name"],
                row["common_addr"],
                row["ioa"],
                row["value_text"],
                row["quality"],
                row["time_tag"],
                row["ns"],
                row["nr"],
                row["bay_code"],
                utc_stamp(),
            ),
        )

    def insert_quarantine(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO quarantine_lane (
                inbox_id, batch_no, frame_index, reason_code, reason_text, hex_slice,
                type_id, common_addr, ioa, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["inbox_id"],
                row["batch_no"],
                row["frame_index"],
                row["reason_code"],
                row["reason_text"],
                row["hex_slice"],
                row.get("type_id"),
                row.get("common_addr"),
                row.get("ioa"),
                utc_stamp(),
            ),
        )

    def insert_reject_journal(self, row: dict) -> None:
        # 甲路径：拒译册刻意不设载荷列，坏帧字节不落库，只留可核定的摘要。
        self.conn.execute(
            """
            INSERT INTO reject_journal_lane (
                inbox_id, batch_no, frame_index, reason_code, reason_text,
                type_id, cot, common_addr, ioa, policy, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["inbox_id"],
                row["batch_no"],
                row["frame_index"],
                row["reason_code"],
                row["reason_text"],
                row.get("type_id"),
                row.get("cot"),
                row.get("common_addr"),
                row.get("ioa"),
                row["policy"],
                utc_stamp(),
            ),
        )

    def save_link(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO link_counters (
                common_addr, peer_name, expected_ns, unacked, last_nr, phase,
                k_max, w_max, u_startdt, u_stopdt, u_testfr, s_frames, i_frames,
                holder_badge, last_seen, window_state
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(common_addr) DO UPDATE SET
                peer_name = excluded.peer_name,
                expected_ns = excluded.expected_ns,
                unacked = excluded.unacked,
                last_nr = excluded.last_nr,
                phase = excluded.phase,
                k_max = excluded.k_max,
                w_max = excluded.w_max,
                u_startdt = excluded.u_startdt,
                u_stopdt = excluded.u_stopdt,
                u_testfr = excluded.u_testfr,
                s_frames = excluded.s_frames,
                i_frames = excluded.i_frames,
                holder_badge = excluded.holder_badge,
                last_seen = excluded.last_seen,
                window_state = excluded.window_state
            """,
            (
                row["common_addr"],
                row["peer_name"],
                row["expected_ns"],
                row["unacked"],
                row["last_nr"],
                row["phase"],
                row["k_max"],
                row["w_max"],
                row["u_startdt"],
                row["u_stopdt"],
                row["u_testfr"],
                row["s_frames"],
                row["i_frames"],
                row["holder_badge"],
                row["last_seen"],
                row["window_state"],
            ),
        )

    @contextmanager
    def transaction(self):
        # 整批入册（inbox + 遥测/隔离/拒译 + 链路计数）在同一把锁内原子提交。
        with self._tx_lock:
            try:
                yield
                self.conn.commit()
            except Exception:
                self.conn.rollback()
                raise
