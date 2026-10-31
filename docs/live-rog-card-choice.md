# Rog 初選候選的唯讀視窗

[LiveRogCardChoiceSnapshot](../src/sanguo/live_rog_card_choice.py) 只接受 `memory_reader(address, size)` 與已確認的 library base。它沿已核的 Director → currentScene → Cocos children 做有界 BFS，要求唯一 RogLayer，然後循 `RogLayer+0x228` 找到同場景的 RogCardPopupLayer 並核對 primary vptr。這個入口沒有 ADB、UI、native call 或寫記憶體能力。

來源是 [native-live-rog-card-choice-layout](../evidence/native-live-rog-card-choice-layout-0433-20261031.json) 中的十四個原 ELF 完整函式與 bytes/hash。RogLayer 成功收到 GetCard response 後，原生 `onWebRogGetCard` 將 response+0x18 的 `vector<int>` 與 response+0x30 的選取數交給 popup；`init` 再將其存入 popup+0x168 及 +0x198。候選整數經 RewardIcon tag 傳給 `Card.makeInfo` 的 CardID 參數，故能綁定為 template CardID，沒有依數值外觀或候選數量猜測。

輸出有序 `candidate_card_ids`、`selected_card_ids`、raw signed32 `required_count` 及兩個 count。已選項來自 popup+0x180，原生 detail callback 將選取的 Card.id 放入其中；onConfirm 複製這份向量回 callback，RogLayer 再放入 MessageRogSelectCard 的來源欄位。這是當下選卡 UI 的來源，不表示伺服端接受、玩家持有或建議配隊。

它與 [RogInfo cache](native-rog-state.md) 的 Card pool、兩個尚未綁定的 int 向量 +0x60/+0x78 是不同物件／來源。不能將 popup 的二十個候選填入其中，亦不能由 popup 中有卡推定 RogInfo 已持有這些卡。兩個不明向量仍維持未知。

```python
from sanguo.live_rog_card_choice import LiveRogCardChoiceSnapshot
view = LiveRogCardChoiceSnapshot(reader, library_base).snapshot(retries=0)
```

只有所有根、children headers、popup pointer/type、候選及已選 vector headers/payload、required count 重新讀取相同，且前後原函式 bytes 都符合，才回 `completed` 與 `state`。無 RogLayer 回 `not_rog_scene`；沒有 popup 回 `not_card_choice_popup`。循環、歧義、錯誤型別、越界、讀取失敗或預算超限回固定 error；撕裂回 `torn`，不附 state。可重試次數與跨次累計讀取預算皆有界。

公開輸出不含實體 pointer/address、UID、名字或 Card object。這是雙讀穩定窗，不是原子 capture；ABA、callback 內部的撕裂與 server chronology 仍無法由它證明。工具不會代選第八張或送出候選。

[七個純記憶體測試](../tests/test_live_rog_card_choice.py) 覆蓋二十候選／七已選、無場景或 popup、循環／歧義、vptr／scene membership、header／payload torn、空向量／畸形邊界、callback 失敗及 code／讀量預算。這批實作測試沒有讀取真 process、操作帳號或執行 native VM；後續 live capture 應由另份收據保留時間與 transport 來源。
