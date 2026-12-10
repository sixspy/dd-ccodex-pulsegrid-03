"""已登记的 ASDU 类型标识。运行时以库内 type_catalog 为准，缺表时用这份内置目录灌入。"""

from __future__ import annotations

from dataclasses import dataclass

_BUILTIN: tuple[tuple[int, str, str, str, int, int, int], ...] = (
    (1, "M_SP_NA_1", "单点信息", "monitor", 1, 0, 1),
    (2, "M_SP_TA_1", "带短时标的单点信息", "monitor", 4, 24, 1),
    (3, "M_DP_NA_1", "双点信息", "monitor", 1, 0, 1),
    (4, "M_DP_TA_1", "带短时标的双点信息", "monitor", 4, 24, 1),
    (5, "M_ST_NA_1", "步位置信息", "monitor", 2, 0, 1),
    (6, "M_ST_TA_1", "带短时标的步位置", "monitor", 5, 24, 1),
    (7, "M_BO_NA_1", "32比特串", "monitor", 5, 0, 1),
    (8, "M_BO_TA_1", "带短时标的32比特串", "monitor", 8, 24, 1),
    (9, "M_ME_NA_1", "归一化测量值", "monitor", 3, 0, 1),
    (10, "M_ME_TA_1", "带短时标的归一化测量值", "monitor", 6, 24, 1),
    (11, "M_ME_NB_1", "标度化测量值", "monitor", 3, 0, 1),
    (12, "M_ME_TB_1", "带短时标的标度化测量值", "monitor", 6, 24, 1),
    (13, "M_ME_NC_1", "短浮点测量值", "monitor", 5, 0, 1),
    (14, "M_ME_TC_1", "带短时标的短浮点测量值", "monitor", 8, 24, 1),
    (15, "M_IT_NA_1", "累计量", "monitor", 5, 0, 1),
    (16, "M_IT_TA_1", "带短时标的累计量", "monitor", 8, 24, 1),
    (30, "M_SP_TB_1", "带长时标的单点信息", "monitor", 8, 56, 1),
    (31, "M_DP_TB_1", "带长时标的双点信息", "monitor", 8, 56, 1),
    (32, "M_ST_TB_1", "带长时标的步位置", "monitor", 9, 56, 1),
    (33, "M_BO_TB_1", "带长时标的32比特串", "monitor", 12, 56, 1),
    (34, "M_ME_TD_1", "带长时标的归一化测量值", "monitor", 10, 56, 1),
    (35, "M_ME_TE_1", "带长时标的标度化测量值", "monitor", 10, 56, 1),
    (36, "M_ME_TF_1", "带长时标的短浮点测量值", "monitor", 12, 56, 1),
    (37, "M_IT_TB_1", "带长时标的累计量", "monitor", 12, 56, 1),
    (45, "C_SC_NA_1", "单点命令", "control", 1, 0, 1),
    (46, "C_DC_NA_1", "双点命令", "control", 1, 0, 1),
    (47, "C_RC_NA_1", "步调节命令", "control", 1, 0, 1),
    (48, "C_SE_NA_1", "设点归一化命令", "control", 3, 0, 1),
    (49, "C_SE_NB_1", "设点标度化命令", "control", 3, 0, 1),
    (50, "C_SE_NC_1", "设点短浮点命令", "control", 5, 0, 1),
    (51, "C_BO_NA_1", "32比特串命令", "control", 4, 0, 1),
    (58, "C_SC_TA_1", "带长时标的单点命令", "control", 8, 56, 1),
    (59, "C_DC_TA_1", "带长时标的双点命令", "control", 8, 56, 1),
    (60, "C_RC_TA_1", "带长时标的步调节命令", "control", 8, 56, 1),
    (61, "C_SE_TA_1", "带长时标的归一化设点", "control", 10, 56, 1),
    (62, "C_SE_TB_1", "带长时标的标度化设点", "control", 10, 56, 1),
    (63, "C_SE_TC_1", "带长时标的短浮点设点", "control", 12, 56, 1),
    (64, "C_BO_TA_1", "带长时标的比特串命令", "control", 11, 56, 1),
    (70, "M_EI_NA_1", "初始化结束", "system", 1, 0, 1),
    (100, "C_IC_NA_1", "站召唤", "system", 1, 0, 1),
    (101, "C_CI_NA_1", "计数量召唤", "system", 1, 0, 1),
    (102, "C_RD_NA_1", "读命令", "system", 0, 0, 1),
    (103, "C_CS_NA_1", "时钟同步", "system", 7, 56, 1),
    (104, "C_TS_NA_1", "测试命令", "system", 2, 0, 0),
    (105, "C_RP_NA_1", "复位进程", "system", 1, 0, 1),
    (107, "C_TS_TA_1", "带时标的测试命令", "system", 9, 56, 0),
    (110, "P_ME_NA_1", "参数归一化值", "parameter", 3, 0, 1),
    (111, "P_ME_NB_1", "参数标度化值", "parameter", 3, 0, 1),
    (112, "P_ME_NC_1", "参数短浮点值", "parameter", 5, 0, 1),
    (113, "P_AC_NA_1", "参数激活", "parameter", 1, 0, 1),
)

_GROUP = {"monitor": "监视", "control": "控制", "system": "系统", "parameter": "参数"}


@dataclass(frozen=True)
class TypeSpec:
    type_id: int
    mnemonic: str
    title_zh: str
    group_name: str
    info_width: int
    has_time: int
    direction: str
    formal: int

    def as_row(self) -> dict:
        return {
            "type_id": self.type_id,
            "mnemonic": self.mnemonic,
            "title_zh": self.title_zh,
            "group_name": self.group_name,
            "info_width": self.info_width,
            "has_time": self.has_time,
            "direction": self.direction,
            "formal": self.formal,
        }


class TypeCatalog:
    def __init__(self, specs: list[TypeSpec]):
        self._by_id = {item.type_id: item for item in specs}

    def get(self, type_id: int) -> TypeSpec | None:
        return self._by_id.get(type_id)

    def ids(self) -> list[int]:
        return sorted(self._by_id)

    def rows(self) -> list[dict]:
        return [self._by_id[key].as_row() for key in self.ids()]

    def __len__(self) -> int:
        return len(self._by_id)

    @classmethod
    def builtin(cls) -> "TypeCatalog":
        specs = [
            TypeSpec(type_id, mnemonic, title, _GROUP[direction], width, has_time, direction, formal)
            for type_id, mnemonic, title, direction, width, has_time, formal in _BUILTIN
        ]
        return cls(specs)

    @classmethod
    def from_rows(cls, rows: list[dict]) -> "TypeCatalog":
        specs = [
            TypeSpec(
                type_id=int(row["type_id"]),
                mnemonic=str(row["mnemonic"]),
                title_zh=str(row["title_zh"]),
                group_name=str(row["group_name"]),
                info_width=int(row["info_width"]),
                has_time=int(row["has_time"]),
                direction=str(row["direction"]),
                formal=int(row["formal"]),
            )
            for row in rows
        ]
        if not specs:
            raise RuntimeError("type_catalog 为空")
        return cls(specs)
