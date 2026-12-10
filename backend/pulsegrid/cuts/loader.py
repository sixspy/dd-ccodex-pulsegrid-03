"""按文件名扫描切口模块。不维护集中登记表。"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType


def load_cut_modules(folder: Path | None = None) -> list[ModuleType]:
    base = folder or Path(__file__).resolve().parent
    found: list[ModuleType] = []
    for path in sorted(base.glob("cut*.py")):
        if not path.is_file():
            continue
        spec = importlib.util.spec_from_file_location(f"pulsegrid_cutfile_{path.stem}", path)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if not callable(getattr(module, "describe", None)):
            continue
        if not callable(getattr(module, "run_stub", None)):
            continue
        found.append(module)
    return found


def describe_all(folder: Path | None = None) -> list[dict]:
    rows = []
    for module in load_cut_modules(folder):
        info = module.describe()
        if isinstance(info, dict) and "title" in info:
            rows.append(info)
    return rows
