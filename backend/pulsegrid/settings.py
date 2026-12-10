"""运行路径与 HMAC 密钥位置。环境变量在每次 load_settings 时读取。"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _as_bool(name: str, default: str) -> bool:
    raw = os.environ.get(name, default).strip().lower()
    return raw not in {"0", "false", "no", "off"}


def _read_secret(path: Path, env_key: str) -> bytes:
    if env_key:
        return env_key.encode("utf-8")
    if path.is_file():
        data = path.read_bytes().strip()
        if data:
            return data
    path.parent.mkdir(parents=True, exist_ok=True)
    generated = secrets.token_hex(32).encode("ascii")
    path.write_bytes(generated)
    return generated


@dataclass(frozen=True)
class Settings:
    root: Path
    db_path: Path
    fixture_dir: Path
    hmac_secret: bytes
    token_ttl: int
    demo: bool


def load_settings() -> Settings:
    db_path = Path(os.environ.get("PULSEGRID_DB", str(ROOT / "data" / "pulsegrid.sqlite")))
    fixture_dir = Path(os.environ.get("PULSEGRID_FIXTURES", str(ROOT / "fixtures")))
    hmac_path = Path(os.environ.get("PULSEGRID_HMAC_PATH", str(ROOT / "data" / "hmac.secret")))
    env_key = os.environ.get("PULSEGRID_HMAC_KEY", "").strip()
    ttl_raw = os.environ.get("PULSEGRID_TOKEN_TTL", "43200").strip()
    try:
        ttl = max(300, int(ttl_raw))
    except ValueError:
        ttl = 43200
    return Settings(
        root=ROOT,
        db_path=db_path,
        fixture_dir=fixture_dir,
        hmac_secret=_read_secret(hmac_path, env_key),
        token_ttl=ttl,
        demo=_as_bool("PULSEGRID_DEMO", "1"),
    )
