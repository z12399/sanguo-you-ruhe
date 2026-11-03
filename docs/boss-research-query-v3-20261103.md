# 魔王研究查詢 v3

在專案根目錄執行下列指令。查目標會列出各階段的整隊結果、完整牌序與銘文需求。查持有實例會跨目標列出該張卡實際測過的配置。若要對照某一條亂數帶，用 `seed` 查原王傷害、終局回合、同帶差及該配置是否有完整重播。 [查詢程式](../tools/boss_research_query_v3.py) · [來源清單與各研究入口](../models/boss-research-index-20261103-v3.json)

```powershell
python tools/boss_research_query_v3.py list
python tools/boss_research_query_v3.py target 1011
python tools/boss_research_query_v3.py card card227
python tools/boss_research_query_v3.py seed 1012 10514
python tools/boss_research_query_v3.py --json seed 1004 7904
```

例如 10514 的 A 田豐打 43,609、UI19 結束，B 于吉打 22,806、UI14 結束。當帶 B−A 為 −20,803，少 5 回合；兩隊在該帶都有完整重播。整批 B 平均增加 9,361 仍成立。查週五 7904 則會看到 B 華佗 155,903／UI16 有完整重播，A 太史慈 105,029／UI18 只有快速通道。這些完整重播各增加 0 個獨立樣本。 [週三晚保留帶](wednesday-survival-validation-result-20261103.md) · [週五早華佗保留帶](friday-huatuo-validation-result-20261103.md)

## 四批新 32 帶

| 目標與研究代號 | 既有或篩選階段 | 獨立保留帶與選後完整重播 |
| --- | --- | --- |
| **1011** `dual_haoqi` | 3000～3007 的四套既有八帶單列為 `prior-eight`。 | 11600～11631 比現裝 O、于吉 Y、太史慈 T 與雙豪氣 D。D−O 31/32 較高；單顆 Y−T 27/32 較高，與前八帶的均值排序相反。11614 的 O、D 各有完整重播。 [四隊裝備與逐帶結果](tuesday-evening-1011-holdout-result-20261103.md) |
| **1012** `yuji_second` | 舊診斷由 `phase_sources.historical-diagnostic` 查，10400～10415 是 A、B 的 16 帶篩選。 | 10500～10531，第二張田豐換于吉，21/32 較高，兩隊 0/32 到 UI40。獨立保留中位附近 10511、最低 10514，兩帶都各對照 A、B 的完整重播。 [前輪篩選](wednesday-survival-screen-result-20261103.md) · [新 32 帶](wednesday-survival-validation-result-20261103.md) |
| **1101** `level70` | 來源入口保留舊 1056 診斷；10600～10615 在 A、Z、L、ZL 四組中選雙升 ZL。舊版陸遜推拿研究仍用 `zhangliao`。 | 10700～10731 僅測 A、ZL。ZL 18/32 較高、P10 下降，未達穩定門檻。10705 兩隊作完整重播。升級收據有整隊統率 132，逐卡成本欄留空；卡名由已核過的同一列原裝實例取得。 [完整輸入與升級結果](guild-boss1101-level-result-20261103.md) |
| **1004** `huatuo` | 前輪 15 帶沿用原有 `1004.screening.A/B`。另批左慈首位的 `friday_position` 仍單列。 | 7900～7931 華佗 B 有 23/32 條較高，平均低於 A。7904 僅 B 做完整重播。 [早場華佗結果](friday-huatuo-validation-result-20261103.md) |

每套配置把八張或七張卡的順序、持有實例代號、卡牌 ID、星級、等級、銘文與符文分開列。每組的平均、P10、標準中位、最低、最高、平均終局回合與 UI40 筆數都由逐 seed 列重算。P10 取遞增排序後零起算索引 `n//10`，常態近似半寬使用成對差的樣本標準誤乘 1.96。傷害都是打在原王本體的已知小計。不同目標與不同階段各自比較。

## 持有與配裝需求

查 `card card227` 時，`observed` 是于吉在快照中的 5★70 勇氣4，`tested` 依週二晚、週三晚各研究顯示。週二晚 D 使用豪氣，于吉、張飛、太史慈各配一枚，隊內需求是 **豪氣 2200 共三枚**。這項是五階，規劃取得成本預設 0。週三晚 B 使用于吉的勇氣4。持有資料用以比對研究輸入，銘文需求直接從完整牌序計數。六階才標示考慮下位，使用者排除的六階與不可取得的七八階各有欄位。下位裝備是否有相同收益須有自身對照。技能名保留配置原文。 [使用者提供的規劃規則](../models/user-inscription-planning-20261103-v1.json) · [跨目標實例](boss-investment-guide-addendum-20261103.md)

## 機讀與來源

`--json target` 的 `records` 與 `configurations` 保留 v1／v2 資料，另有 `latest_study`、`paired_comparisons_v3`。每組成對記錄的 `record_ids` 按控制、候選排列，`paired_seeds`、`differences`、`UI_differences` 同索引對應。`--json card` 提供符合該張卡的使用紀錄及新研究的配對兩方，即使該卡只在其中一方出場。`source` 在 `sources` 中解析為公開檔案與 SHA-256，`pointer` 指向該檔案中的 JSON 節點。配置的 `inscription_requirements` 按技能 ID 列階級、數量、佩戴者與取得規則。 [可攜索引](../models/boss-research-index-20261103-v3.json)

v3 合計 14 個目標、42 個配置、87 筆階段記錄及 32 份選定重播。本次新增 20 筆階段記錄，含四個目標各自的 32 帶、9 份選後重播。歷史診斷中未變成樣本記錄的場次可從 `phase_sources` 直接找到來源。`seed` 指令查 v3 新接的階段；原有研究的逐帶數字仍在 `target` 的原 `records` 內。工具只需標準函式庫、三版查詢程式／索引、固定的公開來源及兩份配置 XML。讀入時核對 SHA-256，可在沒有 `outputs`、原生庫與模擬器的乾淨目錄執行。 [前版查詢](boss-research-query-v2-20261103.md) · [可攜回歸測試](../tests/test_boss_research_query_v3.py)
