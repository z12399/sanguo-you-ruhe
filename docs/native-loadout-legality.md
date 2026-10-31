# 玩家養成、造型與裝備的原生約束

日期：2026-10-31。範圍為凍結Google Android 0.43.3／102原生程式，以及分開保存的包內／更新快取候選XML。機器可讀資料、原始節點位置、函式bytes雜湊與小型原生查詢見[合法性審計](../evidence/native-loadout-legality-0433-20261031.json)。沒有操作帳號或修改裝備。

這些規格能建立結構檢查與指定客戶端的UI攜帶條件。它們不證明玩家持有、取得途徑、伺服器接受或任意模式可用；不能把檢查通過直接轉成 `player_legal=true`。

已實作的[LoadoutModel](../src/sanguo/loadout_model.py)將上述檢查變成嚴格輸入與逐項結果，並校驗本審計、所選manifest及原生庫的綁定。`assess`只回`partial`或已知約束違反的`rejected`；`native_conflict(..., candidate_slot=...)`分別執行原生銘文／符文getter，要求候選與另一槽ID先通過分類及存在檢查。敵方及召喚卡不套玩家養成約束。

## 玩家等級與星數

`Card::getMaxLevel 0x9d341c` 讀 `Card+0x30`，以32位元運算回傳 `20 + 10 * evolve`。`Card::parseFromJson` 從原始鍵 `evolve` 讀取該欄位，字串引用在 `0x9d4ca8`，寫入在 `0x9d4da8`。真原生小查詢得到：

| evolve | 0 | 1 | 5 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原生getMaxLevel | 20 | 30 | 70 | 90 | 100 |

其中8只是公式邊界測量，不代表玩家可養成到8。兩份 `CommonConfig.xml` 都有 `<MaxEvolveTimes value="7"/>`；原生loader在 `0xa47078` 寫入 `CommonConfig+0x17c`，養成UI在 `0x82f14c..154` 讀同一欄，當現有evolve已達上限便不可再選升階。可將7作為此客戶端／配置的養成上限；不能套到敵方、召喚或特殊卡，也不能當現行伺服器上限。

`CardEvolveConfig` 每個Rare下有8列價格，不是獨立的上限證據。`CardExpConfig` 列到100級，也不代表每張玩家卡可達100。六欄 `makeInfo` 沒有帶evolve；新配置物件的 `+0x30=0` 不能補成真實持有卡的養成資料。玩家等級檢查必須有明示且有來源的evolve。

星數上限來自所選快照的 `CardBaseInfo.Card@maxstar`。`Card.makeInfo` 在 `0x9d2b0c..1c` 將請求星數截至這個上限；嚴格輸入應在呼叫前拒絕超限，不能偷偷接受截值後的另一張卡。

## 三個容易混淆的欄位

| 原生欄位 | 含義與生產入口 |
| --- | --- |
| `Card+0x20` | 玩家JSON的 `bless`，與下列兩技能槽不同；本審計不猜其完整養成語義。 |
| `Card+0x24` | `inscription` 技能ID；direct producer的 `ins`、Replay的 `inscription`、`makeInfo` 第4參數。既有API別名為 `blessing1`。 |
| `Card+0x28` | `rune` 技能ID；`makeInfo` 第5參數。既有API別名為 `blessing2`。 |

因此，不能把JSON `bless` 填入銘文技能槽。生產路徑另見[關卡producer證據](../evidence/encounter-producers-0433-20261031.json)。正數銘文／符文ID還須同時存在於相應裝備表與SkillConfig，0才表示空槽；只存在技能表不足以證明裝備類別正確。

## 已直接綁定的UI攜帶條件

| 項目 | 原生條件 | 依據 |
| --- | --- | --- |
| 銘文 | `evolve >= Inscription.rare - 1` | `InscriptionBlessLayer.onSelectSonInscription 0x8772ec..2fc` |
| 符文 | `evolve >= Rune.rare + 5` 且 `stars >= CardConfig.maxstar` | 選擇分支 `0x84d2b0..2c0`，送出前重驗 `0x84d6a0..6c0` |
| 造型 | `Skin.cardid == CardID`，擁有數量大於0；UI要求滿星 | `getSkinByCard 0x761a5c..70`、`onBtnSkin 0x81e0d4..e0` |

本審計沒有直接證明所有銘文另有滿星門檻，不能把符文規則複製給銘文。`Inscription.section` 也不能未綁consumer就解讀成Card.type、Rare或勢力限制。

戰鬥Card getters只按已載入SkinID套用數值／技能，不能替代玩家配裝檢查。原生造型UI則會從真實SkinInfo庫存篩選相符CardID與正數數量；SkinGuide列名不等於持有。

## 兩個有方向的衝突查詢

| 欲裝入項目 | 原生函式 | 第3參數 | 第4參數 |
| --- | --- | --- | --- |
| 銘文 | `getBlessConflict 0xa3b26c` | 現有符文SkillID | 候選銘文SkillID |
| 符文 | `getEnchantConflict 0xa3b6c8` | 現有銘文SkillID | 候選符文SkillID |

前兩參數都是CardID與stars。UI呼叫點分別為 `0x877374`、`0x84d338`。兩者從 `CardConfig.getSkills(stars)` 和現有另一槽技能收集Prototype，經Inscription的ConflictSkills群展開，再判候選Prototype是否衝突；它們不讀Skin，不使用造型替換或動態額外技能向量。

此外有指定參數分支：500／503排除和原始CardConfig相同的勢力，501／504排除和原始性別相同的值，505排除使原始 `Pre + param0 < 1` 的速度修改；502沒有額外特例拒絕。這些判斷後仍會檢查Prototype重複／群衝突。正式預檢可直接調相應原生getter，或用具型別的同域binder做差分驗證。

這兩個getter只依賴Card／Skill／Inscription衝突群。獨立VM只載這三表，未載Rune或Skin，已成功比較10組輸入的兩個getter。Rune表仍須用於裝備類別、rare與攜帶門檻檢查。

需要先拒絕缺失ID：原生在候選0、未知候選SkillID或未知CardID時可能回傳「無衝突」，現有另一槽ID缺失亦會略過。這個0不是合法證明。銘文查詢的「另一槽」不能誤傳舊銘文，符文查詢亦同。

## 快取候選與仍未知的合法性

包內有310筆銘文（含0）與30筆符文；快取候選有325筆銘文與40筆符文。快取新增的9筆rare9銘文 `6620..6628` 和10筆rare3符文 `6800..6809`，按上述UI條件需evolve8，但該快照的MaxEvolveTimes仍為7。必須保留這項範圍衝突，不可自動放寬上限讓所有新資料通過；快取搜尋路徑、可能熱補丁及伺服器等價未證，因此亦不能斷言實服永遠不可用。

CardGuide不是持有清單，CardBaseInfo.type未被證實可作全域玩家可用性分類。CardPool.Abandon是隨機排除、NotCopyable是複製限制，均不是已證實的通用玩家禁卡。玩家卡／裝備庫存、卡牌實例養成、模式禁用與伺服器接受應各自保存來源與Unknown，最後才可提供玩家可用的配隊結論。
