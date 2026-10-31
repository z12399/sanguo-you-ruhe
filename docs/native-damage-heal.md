# 原生物理傷害、吸血與治療數值回歸

日期：2026-10-31。本批為指定 Google 國際客戶端 0.43.3 原始機器碼的離線人工回歸，分別載入原包配置與更新快取候選；不操作遊戲或帳號，不宣稱配裝合法、全傷害算法或契約 E／F 已整體通過。

[人工輸入](../models/native-damage-heal-0433-v1.json)、[獨立測試](../tests/test_native_damage_heal.py)與[來源／執行收據](../evidence/native-damage-heal-0433-20261031.json)共同固定這個子域。凍結 `native_battle`、`native_oracle` 和 ELF 均不修改。

## 精確輸入與完整 caller

兩側均由原生方法建立 Card220、70 級、1 星。原配置與原生 getter 的 AT332、HP3400 相符；其原始恐襲、假死、死亡爆炸三個技能保留。使用原始 ExtraCard 入口預置各一張，雙側空牌庫、無兵法、城牆各 1000000、亂數帶 `[1]`、原生 turn 上限6。

為觀察吸血，開戰初始化後先呼叫原始 `receiveDivineDamage(1000,null)`，回查來源 HP2400，然後才讓核心自動推進到 native end。重傷案例另呼叫原始 `receiveAffliction(6,37)`。這兩項是明示人工 API 介入，與後續自動戰鬥、直接治療邊界測試分開保存；沒有直接寫 AT、HP、iterator 或替換技能。

| 用途 | 原 SkillID／Prototype | 原 params |
| --- | --- | --- |
| 吸血 | 46／250 | `[40,100,0]`，本批只測自身回復分支 |
| 固定格擋 | 514／206、518／206 | `[105,100]`、`[700,100]` |
| 物理上限 | 2879／207 | `[200,100]` |
| 忽視減免旗標 | 725／334 | `[]`，原食材技能建構子 |

技能作人工 blessing 輸入，沒有聲稱玩家可以取得或裝備這些組合。每個原始節點的 Prototype、完整 params、Condition 與兩份配置來源都先回查；不因同族而擴稱所有 SkillID。

原生物理 caller 有兩條路：

- 無有效減免或被忽視：`doAttackCard → beginReceiveNormalDamage → duringReceiveNormalDamage → receiveNormalDamage → receiveDamage` 同步扣血，再由 `doAttackCard+0x10c` 呼叫 `onAttackedCard`。
- 有效 206／207：`duringReceiveNormalDamage` 先執行原生 `calcDamage`，將結果加入 `CardDamageTemp`，返回 -1；後續 `execCardDamageTemp` 才扣血並呼叫 `onAttackedCard`。本批的減免至0仍經此遞延路徑產生0事件。

`onAttackedCard` 保存實際返回傷害到原 FIFO。250 的原 `exec` 彈出這個整數，再計算回復並呼叫原 `receiveHeal`。唯讀 PC hooks 分別記錄實際扣血前後、返回傷害、FIFO 數字、治療請求與回復後 HP；技能名稱顯示或 exec 次數不作數值成功的替代證據。

## 可獨立手算的數值

只對第一個非致死物理事件作以下細部數值斷言；後續原技能照常執行，整局另保存 snapshots／觀測到終局。

| 第一擊條件 | 實扣／返回／FIFO 傷害 | 250 的治療請求 | 實際回復 |
| --- | ---: | ---: | ---: |
| 無減免 | 332 | 132 | 132 |
| 固定減105 | 227 | 90 | 90 |
| 固定減105，來源重傷37 | 227 | 90 | 56 |
| 固定減700 | 0 | 0 | 0 |
| 上限200 | 200 | 80 | 80 |
| 334 忽視固定減105 | 332 | 132 | 132 |
| 334 忽視上限200 | 332 | 132 | 132 |

這能區分按原 AT332 吸血，與按實際傷害227吸血。重傷案例更能區分兩次取整：`trunc(227×0.40)=90`，再 `trunc(90×0.63)=56`；若合併成一次截整會得到57，該候選與原生結果不符。原指令確為兩個階段各自 `SCVTF／FDIV／FMUL／FCVTZS`，不是由 UI 百分比文字推測。

原334建構子在 owner `+0x21/+0x22` 寫入1；所測206與207的 `onTrigger` 讀 `+0x22` 後跳過啟用。本批實際觀測不到減免 calc，並改走同步332傷害。不因此宣稱它會繞過所有護盾池、反傷、魔法免疫或未測的減免堆疊。

## 治療的有界 API 探查

每格從同一 checkpoint 的 HP2400／max3400 開始，呼叫原 `receiveHeal`，不自動推進。

- `INT_MIN/-1/0` 不改 HP；1、999 分別回1、999；1000、1001與16777217均止於3400。
- 重傷37下請求90回56；重傷100或101下請求90回0。`INT_MAX` 在重傷100下亦回0。
- 原 `calcHealReduce` 不含 HP 上限，能直接看浮點精度：無重傷時輸入16777217返回16777216；不是把全部 HP 儲存說成 float32。

另一個**人工整數極值**明確保留原始行為：無重傷、HP2400時直接請求 `INT_MAX`，float32 到 signed32 的原 `FCVTZS` 返回 `INT_MAX`；下一個 `ADD W9` 沒有飽和防護，得到 -2147481249，再按 signed compare／select 寫回 HP，state 仍為2、maxHP仍3400。這是凍結機器碼在明示 API 邊界的觀測，不是安全算術實作，也未證明任何合法技能或伺服端輸入能產生這個請求。不得把它修飾成普通上限截斷，亦未因此修改遊戲核心。

## 驗收與尚未涵蓋

兩份配置共14組自動案例、額外兩組 checkpoint 對各自重播，共18次完整 native end。5項測試通過；另有24個直接治療格、12個原生浮點 helper 格與2個極值直接治療格。重傷自動局的 snapshots、唯讀數值事件、effect entries及技能觀測全部精確重播。收據另獨立核對第一擊的 HP 前後差等於返回事件，沒有只比請求數字。

首輪5項測試有6個 subcase 因錯誤限定遞延 caller 而失敗。窄讀原始 `doAttackCard` 後補正同步分支；輸入、亂數與技能不改。原 source／fixture／log／部分 captures 保留於本機 `outputs/native-damage-heal-20261031/run-001`，不能把其中 aggregate 標籤當最終通過；正式結果為 run-002。

尚未涵蓋魔法、百分比傷害、群體吸血 `p3=1`、致死／假死返回、護盾池、反傷、全部減免優先順序、機率／條件失敗分支或實服配對。本批全程無帳號、裝置與網路操作。checkpoint 相等是同一觀測器及數值事件的重播證據，沒有宣稱 snapshots 是完整 VM 序列化。
