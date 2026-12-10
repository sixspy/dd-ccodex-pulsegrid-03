"""厂站间隔树。一个厂站一个公共地址，点号落在间隔上。"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

YX_TYPES = {1, 2, 30}
YX2_TYPES = {3, 4, 31}
YC_TYPES = {5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 32, 33, 34, 35, 36, 37}
YK_TYPES = {45, 46, 47, 48, 49, 50, 51, 58, 59, 60, 61, 62, 63, 64}


def kind_accepts(kind: str, type_id: int) -> bool:
    if kind == "yx":
        return type_id in YX_TYPES
    if kind == "yx2":
        return type_id in YX2_TYPES
    if kind == "yc":
        return type_id in YC_TYPES
    if kind == "yk":
        return type_id in YK_TYPES
    return False


def _optional_float(value):
    if value is None or value == "":
        return None
    return float(value)


@dataclass
class Point:
    ioa: int
    name: str
    kind: str
    unit: str
    low: float | None
    high: float | None

    def public(self) -> dict:
        return {"ioa": self.ioa, "name": self.name, "kind": self.kind, "unit": self.unit, "low": self.low, "high": self.high}


@dataclass
class Bay:
    code: str
    name: str
    voltage_kv: int
    points: dict[int, Point] = field(default_factory=dict)

    def public(self) -> dict:
        ordered = [self.points[key].public() for key in sorted(self.points)]
        return {"code": self.code, "name": self.name, "voltage_kv": self.voltage_kv, "points": ordered}


@dataclass
class Station:
    code: str
    name: str
    region: str
    common_addr: int
    link_phase: str
    k_max: int
    w_max: int
    bays: list[Bay]

    def public(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "region": self.region,
            "common_addr": self.common_addr,
            "link_phase": self.link_phase,
            "k_max": self.k_max,
            "w_max": self.w_max,
            "bays": [bay.public() for bay in self.bays],
        }


class YardBook:
    def __init__(self, stations: list[Station]):
        self.stations = stations
        self.by_ca: dict[int, Station] = {}
        self.points: dict[tuple[int, int], tuple[Bay, Point]] = {}
        for station in stations:
            if station.common_addr in self.by_ca:
                raise RuntimeError(f"公共地址重复: {station.common_addr}")
            self.by_ca[station.common_addr] = station
            for bay in station.bays:
                for point in bay.points.values():
                    key = (station.common_addr, point.ioa)
                    if key in self.points:
                        raise RuntimeError(f"点号重复: CA{station.common_addr} IOA{point.ioa}")
                    self.points[key] = (bay, point)

    def has_ca(self, common_addr: int) -> bool:
        return common_addr in self.by_ca

    def peer_name(self, common_addr: int) -> str:
        station = self.by_ca.get(common_addr)
        if station is None:
            return f"公共地址{common_addr}"
        return f"{station.name}远动"

    def phase_of(self, common_addr: int) -> str:
        station = self.by_ca.get(common_addr)
        if station is None:
            return "传输中"
        return station.link_phase

    def window_of(self, common_addr: int) -> tuple[int, int]:
        station = self.by_ca.get(common_addr)
        if station is None:
            return 12, 8
        return station.k_max, station.w_max

    def point_at(self, common_addr: int, ioa: int) -> Point | None:
        found = self.points.get((common_addr, ioa))
        if found is None:
            return None
        return found[1]

    def allow(self, common_addr: int, ioa: int, direction: str) -> tuple[bool, str, str]:
        station = self.by_ca.get(common_addr)
        if station is None:
            return False, "CA_UNKNOWN", ""
        if ioa == 0 and direction != "monitor":
            return True, "", station.code
        found = self.points.get((common_addr, ioa))
        if found is None:
            return False, "IOA_OOB", ""
        bay, _point = found
        return True, "", bay.code

    def peer_rows(self) -> list[dict]:
        rows = [{"common_addr": 0, "peer_name": "链路广播", "phase": "传输中", "k_max": 12, "w_max": 8}]
        for station in self.stations:
            rows.append(
                {
                    "common_addr": station.common_addr,
                    "peer_name": f"{station.name}远动",
                    "phase": station.link_phase,
                    "k_max": station.k_max,
                    "w_max": station.w_max,
                }
            )
        return rows

    def to_tree(self) -> dict:
        return {"stations": [station.public() for station in self.stations]}

    @classmethod
    def load(cls, path: Path) -> "YardBook":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        stations: list[Station] = []
        for item in raw["stations"]:
            bays: list[Bay] = []
            for bay_raw in item["bays"]:
                points: dict[int, Point] = {}
                for point_raw in bay_raw["points"]:
                    point = Point(
                        ioa=int(point_raw["ioa"]),
                        name=str(point_raw["name"]),
                        kind=str(point_raw["kind"]),
                        unit=str(point_raw.get("unit") or ""),
                        low=_optional_float(point_raw.get("low")),
                        high=_optional_float(point_raw.get("high")),
                    )
                    points[point.ioa] = point
                bays.append(Bay(str(bay_raw["code"]), str(bay_raw["name"]), int(bay_raw["voltage_kv"]), points))
            stations.append(
                Station(
                    code=str(item["code"]),
                    name=str(item["name"]),
                    region=str(item.get("region") or ""),
                    common_addr=int(item["common_addr"]),
                    link_phase=str(item.get("link_phase") or "传输中"),
                    k_max=int(item.get("k_max") or 12),
                    w_max=int(item.get("w_max") or 8),
                    bays=bays,
                )
            )
        if not stations:
            raise RuntimeError("间隔树为空")
        return cls(stations)
