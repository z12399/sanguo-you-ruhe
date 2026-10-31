# 數值與機制核心

目前已有可測試的通用核心，以及可執行、可搜尋、可與實戰比對的《三國又如何》候選戰鬥模型。候選模型已接入出場、技能、傷害、死亡、召喚與復活等機制，但尚未完成實戰校準，不能據此宣稱真實勝率或已驗證推薦。舊 `simulate` 的 Verified 適配器門檻仍保留；研究工作可直接使用 `model-run`、`model-search`、`model-compare`。

## 可執行候選模型

| 模組 | 目前用途 |
| --- | --- |
| `sanguo.roster_model` | 將持有卡、敵方、召喚出生值及包內技能候選編譯成帶來源與假設的 scenario；目前15個模板、65列技能 |
| `sanguo.battle_model` | 執行候選回合、事件佇列、目標選擇、狀態及連鎖，保存逐事件因果、場面快照及結束原因 |
| `sanguo.model_analysis` | 固定種子執行、牌序／選卡搜尋、來源約束比對；未完成或含未支援效果的候選不納入排名 |

目前 scenario 為 [`models/caozhi-owned-v1.json`](../models/caozhi-owned-v1.json)，標記 `domain=hypothesis`；來源、使用方式與限制見[可執行模型](executable-model.md)及[包內原生機制](native-battle-mechanics.md)。下文另保留通用 `Engine` 的人工事件範例，用於獨立驗證軟體核心。

```powershell
$env:PYTHONPATH="src"
python -m sanguo model-run --scenario models/caozhi-owned-v1.json --seed 0
python -m sanguo model-search --seeds 0 1 2 --budget 4320 --objective boss_damage --variant skill_tie_reverse --candidate-strategy enumerate --top 5
```

本輪已完成六張持有卡的720種唯一牌序，每種使用相同3個種子及2個設定，共4,320次可用模擬；[執行收據](../evidence/executable-model-run-20261031.json)保留輸入、程式雜湊及完整本機結果位置。`boss_damage` 只計魔王本體實扣HP，`damage` 另包含隨從，兩者都未校準為UI積分。

事後[排序證據](../evidence/native-skill-order-0433-20261031.json)支持包內非null、N≤30技能向量的同priority保序。原 `skill_tie_reverse` 結果保留為 **adversarial ordering stress**，不是另一套同等可能原生規則；跨設定的worst-profile排名只表示對人為反序干擾的穩健性。原 `declared-model` 仍是候選，因各卡的skin替換、祝福及glyph／extra技能向量尚未與模型列完整綁定。

`model-compare --hud-as-wall` 明示將HUD映射為模型城牆HP的假設；`--ui-float32` 使用 `display_hp`／`display_attack` 對照卡面，保留來源真值與內部戰鬥值。seed0與正式D的首個可見差異仍在第16回合；64種子結束回合為13–40，沒有任何種子符合D全部約束。範圍包含30回合不是校準通過。

## 數值模型

`sanguo.formulas.evaluate(expression, variables, precision=50)` 讀取限制式 JSON 運算樹，不執行程式字串。支援加、減、乘、除、上下界及明確取整。數值以十進位字串或整數保存；`null`、浮點數、布林值及缺少的變數一律報錯。公式工作精度預設 50 位，可明確調整；這不是對遊戲內精度的假設。

每次公式計算與統計累加都建立獨立 Decimal Context，固定工作捨入方式為 `ROUND_HALF_EVEN`、指數範圍 `-999..999`，無效運算／除零／溢位會報錯；不繼承呼叫端的精度、捨入或 traps。公式工作精度可設 16–200 位，統計累加使用 50 位。有限精度處理循環小數時的工作捨入，與規則要求的最終整數／小數取整是兩個階段；後者仍必須以 `round` 節點指定。

```json
{"op":"multiply","args":[{"var":"attack"},"1.5"]}
```

上例只是格式示範。正式公式須由資料庫規則及證據指定。每個修正階段都有順序，例如「先加 20 再乘 1.5」與「先乘 1.5 再加 20」不可合併；`apply_pipeline` 保留輸入步驟順序。四捨五入、無條件捨去、負數朝零等行為需要 `round` 步驟明確指定，不能自動採用 Python 的取整習慣。

| 格式 | 用途 |
| --- | --- |
| `{"var":"attack"}` | 讀取已提供的數值變數 |
| `{"op":"add","args":["1","2"]}` | 有序運算樹；也支援 subtract/multiply/divide/min/max |
| `{"op":"round","value":"2.5","places":0,"mode":"half_up"}` | 明確指定取整階段與方式 |

## 通用事件核心（原有範例）

`Engine(seed, max_events=10000, label="synthetic")` 使用明確的 `(time, priority, tie_order)` 排序。三者由呼叫端給定，程式不把任何數字解讀成遊戲回合、出場速度或技能優先權。重複排序鍵與往過去插入的事件會被拒絕，避免把輸入順序偷偷當作遊戲規則。

每種事件必須先 `register(kind, handler)`，再 `schedule(kind, time=..., priority=..., tie_order=..., payload=...)`。執行中的處理函數排入後續事件時，自動記錄目前事件為 `parent_id`；可以沿此關聯檢查技能連鎖。處理函數回傳 JSON 物件，保存選定目標、數值變化與其他可解釋內容。隨機性統一使用該引擎的 `rng`，保存整數種子；重播須使用相同輸入、程式版本、Python 版本與事件順序。

輸出包含事件紀錄、種子、完成狀態、剩餘事件數，以及各單位的傷害、治療、護盾與技能觸發計數。這些計數由具體規則處理函數回報，核心不假定護盾或過量治療的遊戲算法。

`completed` 在此通用核心表示事件佇列處理完畢，並不代表戰鬥勝利。達到安全事件上限時回傳 `incomplete / event_limit`，不是平手。處理函數失敗時回傳 `failed` 並保留已處理的紀錄；部分統計不可當作完整戰果。通用核心的 `battle_outcome` 固定為 `null`；候選 `battle_model` 另以 `outcome` 保存其條件性結束結果。

## 正式遊戲啟用條件

通用事件核心只接受 `synthetic` 或 `hypothesis` 標記，候選 `battle_model` 使用 `hypothesis`；兩者均不提供已驗證遊戲預測。`require_verified_rules` 是最低限度的狀態檢查，不能取代資料層的平台、版本、模式、衝突與證據檢查。即使有人手動把狀態改成 Verified，舊 `simulate` 也不會因此獲得已校準的適配器。

正式啟用仍須逐項核對：初始狀態、牌組合法性、出場時間、同時事件排序、選取目標、數值公式、狀態持續與疊加、死亡與連鎖處理、模式勝敗、隨機事件與回合上限。候選已能執行其中多項，不表示驗收完成；遇到未支援效果應停止並指出缺口。

## 軟體驗證與實戰驗證

`synthetic_demo(seed=7)` 只有人工指定的傷害／治療事件，使用 `synthetic-a`、`synthetic-b` 作為識別碼，不包含真實卡牌。`examples/synthetic_formula.json` 可手算得到 180。它們驗證十進位計算、排列順序、隨機重播、事件因果與統計輸出；這些測試通過不表示遊戲機制已驗證。

真正的機制驗證必須另有帶版本的遊戲戰報及逐事件觀測；逐一比對出場時間、目標、生命變化、觸發順序與結束原因。第一個差異即應記錄，避免只比對最終勝敗而掩蓋中間錯誤。
