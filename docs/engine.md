# 數值與機制核心

目前主要後端是原生客戶端戰鬥核心：在隔離AArch64環境執行凍結`libMyGame.so`，由原始函數處理卡牌、技能、出場、傷害、死亡、召喚、復活、兵法與判勝。已跑通候選快取圖鑑列名的243個不同CardID；關卡輸入、合法性及實服校準仍有缺口，不能據此宣稱真實勝率或配隊推薦。完整入口與完成門檻見[全遊戲模型](full-game-model.md)。

## 目前原生後端

| 模組 | 用途與界線 |
| --- | --- |
| [`sanguo.native_oracle`](../src/sanguo/native_oracle.py) | 載入原始ELF及重定位；只注入明列的IO、有限libc與單執行緒ABI邊界，未知import或超預算即失敗 |
| [`sanguo.native_battle`](../src/sanguo/native_battle.py) | 八表載入／回查、六欄卡牌與雙方輸入核對、原始戰鬥函數、checkpoint精確重播；SpecialInfo交原生解析與判勝 |
| [`sanguo.native_runner`](../src/sanguo/native_runner.py) | 驗證具來源、明示配置manifest、卡牌、兵法、HP、內部turn及亂數帶的scenario；提供`native-run`入口 |
| [`sanguo.game_catalog`](../src/sanguo/game_catalog.py)、[`sanguo.encounter_model`](../src/sanguo/encounter_model.py) | 全量配置及敵方關卡身分／覆寫；保留raw、版本與未解producer，不把敵方實例覆寫回通用卡 |

共用啟動門檻要求CardBaseInfo、CardSkill、Skin、NumberConfig、Strategy、StrategyExpConfig、CardPool、Inscription八表完成原生載入與回查。輸入不符、缺依賴、未知import、執行失敗或未達原生終局都不能當作有效戰果。見[依賴審核](native-dependencies.md)及[原生整合收據](../evidence/native-battle-bootstrap-0433-20261031.json)。

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
# SANGUO_NATIVE_LIBRARY須指向符合凍結SHA的本機libMyGame.so。
python -m sanguo native-run --scenario models/native-core-example-v1.json --output outputs/native-example.json
```

原生執行另需`unicorn==2.1.4`、`pyelftools==0.32`；以上路徑使用本機已安裝的optional dependencies，詳見[全遊戲模型](full-game-model.md#執行與重建)。不在真實遊戲程序內執行，也不消耗帳號資源。`domain=hypothesis`與未校準狀態保留；舊`simulate`的Verified適配器門檻不變。

[全圖鑑檢查](../evidence/native-guide-runtime-check-20261031.json)保存243／243人工對局原生終局、0失敗與103種exec入口；另有7組整合案例與精確checkpoint重播。建構成功、進入exec、效果成功、分支覆蓋與實服校準分開判斷，這些結果不代表243張卡的所有搭配或477個配置ID均已全面測試。

原生基礎勝負也包含牌庫、手牌、場上全空，墓地不計，城牆不必先歸零；超時、牌空與HP判定可依序覆寫勝方。`end`、`downWin`、`conditionSuccess`、`timeOver`應獨立保留。UI更新函數直接支持`ceil(nativeTurn/2)`，預設80內部turn對應UI40回合，180為setter上限。依據與例證見[勝負／回合](native-victory.md)及[完整原生機制](native-mechanics-complete.md)。

## 歷史Python候選與局部研究

下列15模板、65列技能及720牌序屬早期曹植案例範圍，保留供差異研究，已非目前主後端。全量Python IR翻譯另由`skill_registry`管理：候選快取4333原始技能列中1034 supported、626 partial、2673 unsupported，不能把未翻譯效果當作不存在；原生後端直接執行其原始實作。

| 模組 | 目前用途 |
| --- | --- |
| `sanguo.roster_model` | 早期持有卡、敵方與召喚候選編譯器；該案例15個模板、65列技能 |
| `sanguo.battle_model` | 執行候選回合、事件佇列、目標選擇、狀態及連鎖，保存逐事件因果、場面快照及結束原因 |
| `sanguo.model_analysis` | 固定種子執行、牌序／選卡搜尋、來源約束比對；未完成或含未支援效果的候選不納入排名 |

歷史scenario為 [`models/caozhi-owned-v1.json`](../models/caozhi-owned-v1.json)，標記`domain=hypothesis`；使用方式與限制見[早期可執行模型](executable-model.md)。`model-run`、`model-search`、`model-compare`仍可作Python IR局部研究。下文的通用`Engine`人工事件範例用於獨立驗證軟體核心，不代表原生戰鬥的完整規格。

```powershell
$env:PYTHONPATH="src"
python -m sanguo model-run --scenario models/caozhi-owned-v1.json --seed 0
python -m sanguo model-search --seeds 0 1 2 --budget 4320 --objective boss_damage --variant skill_tie_reverse --candidate-strategy enumerate --top 5
```

歷史批次完成六張持有卡的720種唯一牌序，每種使用相同3個種子及2個設定，共4,320次可用模擬；[執行收據](../evidence/executable-model-run-20261031.json)保留輸入、程式雜湊及完整本機結果位置。這些結果未校準，不作目前推薦。`boss_damage`只計該模型對魔王本體實扣HP，`damage`另包含隨從，兩者都未校準為UI積分。

事後[排序證據](../evidence/native-skill-order-0433-20261031.json)支持包內非null、N≤30技能向量的同priority保序。原 `skill_tie_reverse` 結果保留為 **adversarial ordering stress**，不是另一套同等可能原生規則；跨設定的worst-profile排名只表示對人為反序干擾的穩健性。原 `declared-model` 仍是候選，因各卡的skin替換、祝福及glyph／extra技能向量尚未與模型列完整綁定。

`model-compare --hud-as-wall` 明示將HUD映射為模型城牆HP的假設；`--ui-float32` 使用 `display_hp`／`display_attack` 對照卡面，保留來源真值與內部戰鬥值。seed0與正式D的首個可見差異仍在第16回合；64種子結束回合為13–40，沒有任何種子符合D全部約束。範圍包含30回合不是校準通過。

## 獨立十進位數值工具

下列`formulas`是可追溯算式工具，並非原生程式全部數值的共同精度規則。原生的int32、float32及取整時點由原始函數執行，不能用工具的Decimal工作精度替換。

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

通用事件核心只接受`synthetic`或`hypothesis`標記；Python候選與原生scenario均保留`hypothesis`，不提供已驗證遊戲預測。`require_verified_rules`是最低限度的狀態檢查，不能取代平台、版本、模式、衝突與證據檢查。即使手動把狀態改成Verified，舊`simulate`也不會因此獲得已校準的適配器。正式資料計數維持129個來源、226項斷言、29項Unknown規則與6項戰鬥觀測；離線原生運算未升格這些記錄。

正式啟用仍須逐項核對：初始狀態、牌組合法性、出場時間、同時事件排序、選取目標、數值公式、狀態持續與疊加、死亡與連鎖處理、模式勝敗、隨機事件與回合上限。候選已能執行其中多項，不表示驗收完成；遇到未支援效果應停止並指出缺口。

## 軟體驗證與實戰驗證

`synthetic_demo(seed=7)` 只有人工指定的傷害／治療事件，使用 `synthetic-a`、`synthetic-b` 作為識別碼，不包含真實卡牌。`examples/synthetic_formula.json` 可手算得到 180。它們驗證十進位計算、排列順序、隨機重播、事件因果與統計輸出；這些測試通過不表示遊戲機制已驗證。

現行實服校準必須另有帶版本的遊戲戰報及逐事件觀測；逐一比對出場時間、目標、生命變化、觸發順序與結束原因。第一個差異即應記錄，避免只比對最終勝敗而掩蓋中間錯誤。原包程式依據與離線全圖鑑結果是可執行證據，不等同此項校準通過。
