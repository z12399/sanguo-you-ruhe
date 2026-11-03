# 魔王研究查詢 v2

輸入目標 ID，可以同時看到完整配序、每個研究階段的種子與傷害、選定重播的配置和路線。v2 加入週四曹仁、邪張遼陸遜推拿與週五左慈站位三批結果。使用的平台是 Google 國際 Android 0.43.3／102，使用 2026-10-31 凍結配置及研究收據所列持有卡來源。工具只讀公開檔案。 [v2 查詢程式](../tools/boss_research_query_v2.py)、[v2 增量索引](../models/boss-research-index-20261103-v2.json)

```powershell
python tools/boss_research_query_v2.py list
python tools/boss_research_query_v2.py target 1101
python tools/boss_research_query_v2.py --json target 1003
python tools/boss_research_query_v2.py --json card card75
```

| 研究 | 查詢能回答的問題 |
| --- | --- |
| 週四 1003／1013 | 兩場各有四隊 × 8 帶篩選，A、C 再各用 32 條新帶複驗。曹仁 C 早場平均 121,116、晚場 123,027.375，兩場各 0/32 到 UI40。早場 C9000 的完整重播在篩選階段，晚場 C9129 才是從驗證低例選出的完整重播。 [週四結果](thursday-result-20261103.md) |
| 邪張遼 1101 | 先跑 9200–9215 篩選，選 B 後回查 1046、1047、1058、1059 四條舊帶，最後用 9300–9331 比 A／B。新 32 帶 B−A 平均 +229,744.8125，17 高、15 低，常態近似半寬約 335,401。B 的完整假設配置重播分別是舊帶 1046、1058 和新帶 9306，推拿 5 仍屬候選。 [邪張遼結果](guild-boss1101-result-20261103.md) |
| 週五 1004／1014 | 保留第一批三隊結果。第二批 8600–8614 比的是前輪 C 控制與左慈提前首張。新 B 早場 1/15 條高於 A、晚場 0/15。兩場各有三份選後完整重播，沒有 8700–8731 驗證資料。 [週五站位結果](friday-position-result-20261103.md) |

`card card75` 會顯示陸遜持有銘文 2050、B 測試銘文 2054，以及各階段整隊均值。`direct_full_CP` 列這個研究階段、精確牌序和 seed 的完整重播，並標出 `normal-owned` 或 `hypothesis-loadout`。舊 A1046 的正常重播另列 `other_epoch_matching_lineup_seed_round_and_subtotal`，表示配置、種子、終局回合和原王小計可對照。這些重播新增的獨立樣本數都是 0。 [持有與假設配置欄位](boss-research-query-20261103.md)

v2 保留 v1 的 14 個公開來源，另固定 10 個增量來源。基礎索引的 Git LF 原件及原工作區 CRLF 原件有各自的 byte 數與 SHA-256。讀取時分別驗證這兩個精確版本，再依 v1 的來源核對原記錄。v2 新增 10 個配置、26 個階段記錄、11 份選定重播及 5 個成對比較。合併後有 14 個目標、30 個配置、67 個階段記錄及 23 份選定重播。 [v1 索引](../models/boss-research-index-20261103-v1.json)、[v1 說明](boss-research-query-20261103.md)

每次查詢均核對來源雜湊，沿 JSON pointer 重建配裝與各 seed 的原王小計、UI 終局、均值、中位數與 P10。張遼回歸的 1046、1058 是事前選定的舊低例，1047、1059 是連續帶排程的相鄰舊例。週五兩輪的同名 A／B 有各自的研究與配置識別。收據中的本機 raw 只在機制研究中使用，可攜查詢所需檔案均列於索引。 [張遼回歸收據](../evidence/guild-boss1101-regression-result-20261103.json)、[週五根審收據](../evidence/friday-position-root-review-20261103.json)

```powershell
python -m unittest discover -s tests -p 'test_boss_research_query*.py' -v
```

測試用 Git 中的 v1 blob 和公開增量建立乾淨副本並實際查詢，也核對歷史回歸、配裝假設、選定 CP 與來源變更的拒絕條件。 [v2 測試](../tests/test_boss_research_query_v2.py)
