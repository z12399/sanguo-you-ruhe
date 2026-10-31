# 原生地牢狀態v2：卡位向量與戰鬥卡分開

日期：2026-10-31。這是獨立的`NativeRogStateV2`，不修改原[NativeRogState](native-rog-state.md)或其六種response收據。原生UI的空槽0來源見[LiveRog v2](live-rog-snapshot-v2.md)與其layout：儲存的八格可能含0，原生current-deck getter只把在pool找到的卡放進回傳向量。

原v1的人工fixture只接受正CardID，`resolve_current_deck`也將原始卡位向量直接和壓縮後的卡向量比較，因此不支援合法空格。新[模組](../src/sanguo/native_rog_state_v2.py)保持原始signed64 wire向量與完整Card pool不變，只在操作域中承認有源的0及正signed32 ID。負數／超出該域的值仍阻擋，不截去高32bits，也不把找不到的非零卡當空格。

```python
from sanguo.native_rog_state_v2 import NativeRogStateV2
```

原`create_rog_fixture`／`parse_rog_body`接口及完整來源要求保持不變。`resolve_current_deck`新增`raw_slot_ids`、`active_card_ids`與`empty_slot_indices`；原生Card結果必須與正ID的完整順序相符，並逐張比較pool的64-byte欄位。回傳的`raw_strategy_id`保留原值；無兵法0時，原getter的UID／ID／level／exp欄／locked欄必須全0，另標`strategy_enabled=False`。策略start-turn仍按來源及原getter回查，不因無兵法自行改寫。

本版[兩項測試](../tests/test_native_rog_state_v2.py)通過、80.396秒：在原包與快取候選各跑四格人工狀態，共八次原生RogGet create→parse完整wire roundtrip。卡位分別為七卡加末0、中間穿插0、八個0及空向量；人工pool中的CardUID明示0並經原JSON解析，沒有讀取帳號。每格原生current-deck／strategy／turn查詢均保持來源不變，另各有一對查詢結果的checkpoint精確重播。

收據見[native-rog-state-v2-zero-slot](../evidence/native-rog-state-v2-zero-slot-20261031.json)。這輪只實跑`rog_get`空槽回歸，沒有重跑v1六種response大套件、沒有執行戰鬥，也沒有將這些人工訊息稱為server回覆或跨層狀態。缺失正ID、負sentinel、未知費用／HP／命數與server轉移仍不代填。
