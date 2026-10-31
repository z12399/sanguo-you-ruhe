# 地牢快照v2：保留空卡槽

日期：2026-10-31。這次更正只補上原生布陣producer已明示的空槽0；原[v1快照](live-rog-snapshot.md)、原收據及先前實收檔案完全保留。根代理回報儲存七張陣容成功後，v1因卡位向量含空槽而回傳`deck_identifier_outside_proven_domain`，沒有接受部分state。本批不讀實機或原失敗私有檔，也不將猜測的-1加入支援域。

## 原生來源

`RogDeckNode::setDeckInfo(0x771f0c)`將找不到pool卡的格寫為signed64的0，最多處理八格，較短向量補0到八格。移除卡回呼`0x773144`同樣只把該索引寫0。`RogDeckLayer::onSave(0x92d9e8)`逐項複製完整向量，包括中間或末尾0；只有所有項目皆0才縮成空向量。成功response的`onWebUpdateDeck(0x92e0fc)`再透過`DeckNode::getDeckInfo(0x7785dc)`保存相同位置向量至Client內的RogInfo。

無兵法的producer也是0：Rog的`setDeckInfo`在查不到指定策略時選0；再次選取相同策略會切回0；`Deck::reset`清為0。本批沒有找到Rog以-1表示空卡或無兵法的來源。`Deck::isEmpty`雖以`<1`判定非有效卡，這不能證明任意負數都是UI可產生的sentinel。

戰鬥用的`RogInfo::getPlayerCurrentDeckInfo(0xa96470)`會按每格CardID搜尋pool，只把找到的Card放入回傳向量。因此儲存的八個卡位和壓縮後的戰鬥Card vector是兩種結構；不能要求兩者長度或索引完全相等。原生wire仍把每個卡位及strategy各寫八bytes，v2讀取後不改變其數值。

完整函數與25個新增指令錨點見[layout v2](../evidence/native-live-rog-layout-v2-0433-20261031.json)。讀取時驗證原17個與新增10個完整函數bytes，合計27個。八槽證據只描述此Rog編輯器：顯示格數另取`min(Client+0x5c,8)`；本reader保存實際儲存向量長度，不替空向量自行補八格，也不把八格當戰場容量。

## 接口與輸出

```python
from sanguo.live_rog_snapshot_v2 import LiveRogStateSnapshotV2

result = LiveRogStateSnapshotV2(reader, library_base).snapshot(
    includePrivate=False, retries=0,
)
```

每個Deck的`card_ids`仍是按signed64讀取的原始位置向量，包含0；`strategy_id`保留原始signed64。v2只支援有源的0及正signed32 ID域，負數或超出此域的值仍明確阻擋，不能截去高32bits後假稱成功。

新增`slots`逐格列出原索引、`raw_identifier`、`kind`與`card_id`；0對應`empty`及null。`active_card_ids`只列正ID，方便與原生pool解析結果比較，但不表示每個正ID已在pool中找到。`strategy_projection`把0標為`none`及null，其餘值保持有源ID。這些衍生視圖不回寫、不刪除或重排原向量。

其餘隱私及一致性契約不變：角色與Deck名稱從未讀取，CardUID匿名且0保持0，兩DateTime／opaque欄位僅私有，所有實際讀取區與code bytes均雙讀。`completed`只表示觀測窗口安穩，不是原子快照或已收到server資料；`server_response_received_verified=False`及所有未知模式欄位繼續保留。

## 驗證與版本界線

[19項純mock測試](../tests/test_live_rog_snapshot_v2.py)通過、1.038秒：保留v1的15項隱私、根、函數指紋、界限及torn回歸，另加入八格含中間／末尾0、全0與空向量原值區別、未證負數／large64拒絕及最後空格第二讀變化。沒有VM或實機讀取。來源SHA與逐檔QA見[v2收據](../evidence/live-rog-snapshot-v2-check-20261031.json)。

本版新source／layout雜湊不會回標舊capture。舊`NativeRogContext`刻意綁v1來源，不能直接接v2而假稱原先已驗新版本；其條件數值收據保持凍結。`NativeRogState`原正ID-only fixture／resolve亦需獨立版本才能保留完整空槽，本版沒有修改它或任何戰鬥核心。
