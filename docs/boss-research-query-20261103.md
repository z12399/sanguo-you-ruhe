# 魔王研究結果的可攜查詢

2026-11-03。用[研究索引](../models/boss-research-index-20261103-v1.json)查詢本輪完整配序、每卡星級／等級／銘文、持有基準與假設變更、逐帶樣本及選定正常 main／完整 coldCP。程式為[獨立只讀入口](../tools/boss_research_query.py)，只用Python標準庫與儲存庫公開的 `docs/`、`evidence/`、`models/`，不需要 `outputs/`、ELF、原生套件、帳號或網路。

在專案根目錄執行：

```powershell
python tools/boss_research_query.py list
python tools/boss_research_query.py target 1005
python tools/boss_research_query.py card card212
python tools/boss_research_query.py card CardID:35
python tools/boss_research_query.py --json target 1100
```

`card212`是持有實例別名，對應本輪的甄姬；`CardID:35`是圖鑑卡ID查詢。裸數字如`card 35`會被拒絕，避免把兩種編號混用。卡牌查詢列出各目標、各階段與各配置中的實際測試配裝，不會用最後一筆假設配裝覆蓋全域持有資料。整隊傷害均值也不會標成這張卡的個別貢獻。

## 兩個查詢例

`target 1005`會分別列出8條篩選帶及32條新種子驗證。H3的驗證均值為442,694.1875；完整配序是宋朝、鮑三娘、于吉、廖化、太史慈、曹操、李儒、甄姬，成本161。只有seed7411另有正常main／完整coldCP，其餘31條仍明列為僅fast觀測。這個CP不增加第33條獨立樣本，也不讓其餘31條自動取得相同重播覆蓋。

`card card161`會同時列出法正4星與5星假設配置，而持有基準維持4星。董白D的5星／70級／藍瞳2243只屬該實驗配置；週三B／D雖也測過五星，不會因此變成董白已接受配置或取得額外驗證。每筆都保留目標與實驗的配對識別，不能把不同王的同號seed當作同一比較。

## 索引分層

| 欄位 | 用途與邊界 |
| --- | --- |
| `targets` | 固定列14目標。週一為`user-fixed`且無新增本輪實驗；其餘未納結果者明列pending／無本輪epoch。 |
| `sources` | 公開檔案相對路徑、byte數與SHA-256。每次查詢先核對全部登錄來源。 |
| `observed_cards` | 選定持有來源中的實例別名與CardID、星級、等級、銘文、符文基準。 |
| `configurations` | 自含完整牌序和配裝，另列`observed_vs_hypothetical_changes`。JSON pointer回查來源後須完全一致。 |
| `records` | 每一個目標／epoch／配置的逐seed傷害與統計；`screening`和`validation`分開。 |
| `selected_replays` | 精確目標、配置、seed的正常main／coldCP。新增獨立樣本固定0；歷史診斷不組成新均值。 |
| `native_observation_coverage` | 查詢時明列完整CP種子、其餘fast-only種子及是否覆蓋全部測試seed。 |

自含資料不是不經核對的快取。查詢重讀公開證據，依明確格式選取原王逐帶值、配裝與seed，重新計算均值、標準中位數及P10，再與索引快照比對。原報表若只顯示四捨五入均值，原值另保存在`source_reported_mean`。P10沿用本輪的排序`sorted(values)[n//10]`；UI40比率只是該批樣本比例。

目前納入週二早場P96比較、董白、週六、週五、週三，以及張遼原七卡兩條歷史診斷。張遼新四隊和週四新結果需另有已核來源後才能追加；既有預註冊的「尚未執行」文字不會被當成當前運算狀態。週二晚場沒有套用週二早場的本輪數字。

## 防錯與未知

來源缺失、SHA漂移、缺少JSON pointer、來源group和配裝不一致、將早場指到晚場、混用傷害／積分／牆淨差／任意分母、同實驗seed不齊，或把篩選seed改稱新驗證，都會拒絕查詢，exit code為2。沒有自動回退、重抓資料或填零。未知的積分、完整gross與未提供欄位使用`null`；例如董白預註冊逐卡未列符文值，該欄保留未知，不能自行填0。

結果度量為原王本體的已知正向原生傷害返回小計，單位HP；張遼兩條診斷則明列為原王HP扣除寫入總和。二者均不冒充完整server gross或積分。查詢不提供任意王HP分母，亦不將隨從或複製體混進原王。

公開收據內仍可能含本機`outputs/`原件的雜湊索引；本工具不沿著這些巢狀引用讀取本機原件。可攜查詢證明公開數據與引用一致，並不等同再次檢查全部原生raw。若來源正式更新，應審核新證據、調整其精確配置與階段、更新索引快照和來源pin，再跑驗證；不能只改hash來繞過漂移。

## 檢查

```powershell
python -m unittest discover -s tests -p test_boss_research_query.py -v
```

[防錯測試](../tests/test_boss_research_query.py)會在只複製公開依賴、沒有`outputs/`與原生套件的暫存專案中實際執行查詢；另驗來源漂移、錯誤指標／目標／單位／分母、seed與CP樣本誤計、實例編號混用及持有基準被假設覆蓋等失敗情況。這些檢查驗資料查詢的邊界，不新增戰鬥或提升遊戲規則驗收狀態。
