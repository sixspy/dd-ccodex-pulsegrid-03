# PulseGrid 十五刀（IEC 60870-5-104）

| # | 切口 | 模块 |
| --- | --- | --- |
| 1 | APCI长度谎称 | `cuts/cut01_apci_len_lie.py` |
| 2 | ASDU类型未登记 | `cuts/cut02_asdu_type_unreg.py` |
| 3 | COT错绑 | `cuts/cut03_cot_mismatch.py` |
| 4 | IOA越界 | `cuts/cut04_ioa_oob.py` |
| 5 | I/S/U乱序 | `cuts/cut05_isu_disorder.py` |
| 6 | 时钟同步畸形 | `cuts/cut06_clock_malformed.py` |
| 7 | 双主站争用 | `cuts/cut07_dual_master.py` |
| 8 | 信息体半截 | `cuts/cut08_info_half.py` |
| 9 | 序列号回绕 | `cuts/cut09_seq_wrap.py` |
| 10 | 测试帧冒充正式 | `cuts/cut10_test_as_formal.py` |
| 11 | 激活确认迟到覆盖 | `cuts/cut11_late_act_cover.py` |
| 12 | 积压窗超时假绿 | `cuts/cut12_backlog_green.py` |
| 13 | 远动日志半写 | `cuts/cut13_journal_half.py` |
| 14 | 负载板越阈齐套 | `cuts/cut14_load_green.py` |
| 15 | 拒收廊混读假绿 | `cuts/cut15_reject_mixed.py` |
