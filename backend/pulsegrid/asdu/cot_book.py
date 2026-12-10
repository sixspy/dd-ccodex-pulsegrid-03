"""传送原因名称，以及原因与类型方向是否说得通。"""

from __future__ import annotations

COT_NAME = {
    1: "周期",
    2: "背景扫描",
    3: "突发",
    4: "初始化",
    5: "请求",
    6: "激活",
    7: "激活确认",
    8: "停止激活",
    9: "停止激活确认",
    10: "激活终止",
    11: "远方命令返送",
    12: "当地命令返送",
    13: "文件传输",
    20: "响应站召唤",
    37: "响应计数量总召唤",
    38: "响应第1组计数量",
    39: "响应第2组计数量",
    40: "响应第3组计数量",
    41: "响应第4组计数量",
    44: "未知类型标识",
    45: "未知传送原因",
    46: "未知公共地址",
    47: "未知信息体地址",
}

for _group in range(1, 17):
    COT_NAME[20 + _group] = f"响应第{_group}组召唤"


def cot_label(cot: int) -> str:
    if cot in COT_NAME:
        return COT_NAME[cot]
    if 14 <= cot <= 19:
        return f"保留原因{cot}"
    return f"原因{cot}"


def cot_fits(direction: str, cot: int) -> bool:
    if cot < 1 or cot > 47:
        return False
    if direction == "monitor":
        if cot in {1, 2, 3, 4, 5, 11, 12}:
            return True
        return 20 <= cot <= 41
    if direction == "control":
        return cot in {6, 7, 8, 9, 10, 44, 45, 46, 47}
    if direction == "system":
        return cot in {3, 4, 5, 6, 7, 8, 9, 10, 44, 45, 46, 47}
    if direction == "parameter":
        return cot in {3, 6, 7, 8, 9, 10, 44, 45, 46, 47}
    return False
