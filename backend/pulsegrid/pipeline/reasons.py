"""入册与隔离的原因文案。"""

from __future__ import annotations

TEXT = {
    "APCI_START": "起始字节不是68",
    "APCI_LEN": "APCI长度与实收字节不符",
    "APCI_SHORT": "控制域不足四字节",
    "S_TAIL": "S帧带了不该有的应用数据",
    "S_FORM": "S帧控制域第二字节非零",
    "U_TAIL": "U帧带了不该有的应用数据",
    "U_UNKNOWN": "U帧功能码无法识别",
    "ASDU_SHORT": "I帧缺少ASDU",
    "ASDU_HEAD": "ASDU头部不完整",
    "TYPE_UNREG": "类型标识未在目录登记",
    "INFO_HALF": "信息体长度不足",
    "INFO_TAIL": "信息体尾部仍有多余字节",
    "COT_MISMATCH": "传送原因与类型方向不匹配",
    "COT_BIND_REJECT": "传送原因与消息类/对象地址错绑，无状态拒收，待远动端重发",
    "FRAME_FAULT": "帧译码内部异常，已隔离本帧，进程未中断",
    "IOA_OOB": "信息体地址不在间隔点表内",
    "CA_UNKNOWN": "公共地址不在厂站间隔树",
    "KIND_CLASH": "点表种类与类型标识不符",
    "CLOCK_BAD": "时标字段越界或无效",
    "SEQ_GAP": "发送序列号不在接收窗口",
    "SEQ_DUP": "发送序列号重复",
    "BACKLOG": "未确认I帧超过窗口k",
    "DUAL_MASTER": "另一工牌仍占用未确认窗口",
    "LINK_STOPPED": "链路停传期间收到I帧",
}


def explain(code: str, detail: str = "") -> str:
    base = TEXT.get(code, code)
    if detail and detail != base:
        return f"{base}（{detail}）"
    return base
