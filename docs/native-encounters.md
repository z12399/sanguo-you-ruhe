# Legacy關卡的原生生成與實驗橋接

更新：2026-10-31。範圍是Google國際包0.43.3／102的凍結ELF，以及2026-10-31快取候選XML；`domain=hypothesis`、`packaged_not_live`，不代表快取優先序或實服等價已確認。本輪沒有操作遊戲帳號，也沒有修改原生凍結後端、正式資料或既有關卡覆蓋底帳。

新增[NativeEncounter](../src/sanguo/native_encounter.py)已真正執行原始`BattleInfo::load`及`CardLevelInfo::getCard`，完成全部972個legacy關卡、7137個主要卡位的原生描述符回查。固定卡、RandomCard、隨機銘文及含特殊勝利條件的四組明示實驗，也已跑至原生終局並精確重播。

**尚未找到真正client/server的CardLevelInfo→runtime Card最終producer。** 描述符生成可執行，與已證明真實關卡輸入是兩件事；972個正式legacy關卡仍維持blocked。實驗橋接要求明示未解析輸入及來源，不會自動解除這個門檻。完整函數SHA、原始probe位置、失敗與最後驗收見[新證據](../evidence/native-legacy-encounter-0433-20261031.json)。

## 原始函數實際做了什麼

1. 依manifest讀取原始XML，由`pandora::util::load_xml`執行原生解析，再用有索引的節點路徑取得Battle。
2. 將空的24-byte libc++ vector ABI交給`BattleInfo::load`（`0xa503e8`）。原始函數建立72-byte `CardLevelInfo`，不是Python自行生成候選值。
3. 逐列回讀固定四欄、mode及完整候選向量，與原XML比對，再呼叫真`getCard`（`0xa4fc9c`）；選取運算沒有換成Python效果。
4. 回讀選後`id/level/star/ins`，保留原文、原生前後狀態、被選候選及每次初始化rand值。這四欄成功選出，不等於rune、skin、模式及side輸入都已閉合。

原生初始描述符的`0,1,1,0`來自`BattleInfo::load`自己的literal `0xf16740`，分別對應id、level、star、ins；不是主機把未知等級填成1。RandomCard選取後由原始函數覆寫四欄。

| 原生mode | 描述符 | 本批卡位 |
| --- | --- | ---: |
| 0 | 固定卡 | 6654 |
| 1 | 固定卡＋隨機Inscription | 271 |
| 2 | RandomCard候選 | 212 |

全量sweep依序處理Expedition153關／1140卡位、LevelInfo552／4199、Rog86／688、Smash89／711、Tower92／399。972關的load/getCard全部完成，7137列選後id、level、star均為正值。這次sweep只檢查生成helper，沒有宣稱972場戰鬥全部完成，也沒有遍歷每個隨機候選。

## 初始化RNG與戰鬥RNG分開

`getCard`使用libc `rand`，不是BattleRandom的可回繞byte帶。新適配器只在該函數兩個確切return VA（`0xa4fdac`、`0xa4fdfc`）供應有限、明示的非負signed32值；其他caller、耗盡或多餘輸入都失敗，不補0、不循環，也不聲稱重建了libc seed／分布。

原始helper的邊界是`rand()%sum(rate) <= cumulative`，包含等號。四場測試使用明示10檢查選取；全量sweep對每個有正總rate的隨機描述符明示0，共483次rand呼叫。這是指定輸入的原生回查，不是機率分布驗證。

checkpoint由`NativeEncounter`同時保存／恢復VM、NativeBattle host狀態、XML document cache、rand游標與生成歷史。加入此rand provider後應使用這一層的checkpoint；只恢復下層VM不能表示上層初始化輸入也已重播。

## Rune缺口保持阻擋

除了先前已列出的196個外層`Card.rune`，另有154列`RandomCard`候選含rune，分布於74個卡位：Expedition27、Smash47。這些nested欄位同樣沒有被`CardLevelInfo::load`讀取。

新適配器逐項保存並阻擋未消費欄位：196個固定卡位＋74個候選池卡位，共270個不同卡位，涉及34關。即使實驗呼叫者另外提供rune0，也不能蓋掉原來源中未解的rune。原始文字及native忽略的狀態都保存，不據此推論現行伺服器真的忽略符文。其餘沒有這些欄位的關卡仍有最終producer缺口，不能自動標為真實關卡可執行。

## 可執行的實驗橋接

`create_experimental_cards`可將已由原生選出的四欄交給原始`Card.makeInfo`，但必須另外提供每卡rune、skin及橋接來源。未消費來源欄位、未知ID或不屬於該session的描述符仍阻擋。它明示保留`runtime_card_producer_verified=false`，不把主機的實驗轉換偽裝成已找到的客戶端／伺服器流程。

`start_experiment`還要求玩家Card物件、雙方HP、兩方兵法、native turn上限、獨立battle tape及輸入來源。唯一SpecialInfo交原生source-ref載入，沒有重複建立同批ExtraCard；多個section與模式覆寫仍阻擋。遠征跨場carryover也未因此完成。

| 最後測試 | 原來源 | 終局microsteps | 精確重播 |
| --- | --- | ---: | --- |
| 固定卡 | Tower Level1 | 69 | 通過 |
| 隨機卡 | Expedition Level29 | 108 | 通過 |
| 隨機銘文 | Expedition Level18 | 111 | 通過 |
| 特殊勝利條件 | Tower Level19 | 282 | 通過 |

最後一例由原生解析五張514預置卡及VictoryCondition type0，實際得到`downWin=true`、`conditionSuccess=true`。為觸發這個分支，玩家方明示使用Card592；這是人工測試，不代表合法持有、實際牌組或關卡難度。四例的rune／skin0、雙方HP、兵法與回合等人工輸入均記在各自receipt，沒有冒充原始關卡payload。

## 保留的失敗與有限budget調整

原始run001在處理LevelInfo的SpecialInfo時，清理整份XML的deleting destructor超過凍結後端預設2M指令。該run失敗且沒有可用戰果，原始失敗及雜湊已保留。

新`NativeEncounterBattle`子類只對已識別並比對SHA的`tinyxml2::XMLDocument` deleting destructor `0xbb6518`（36 bytes）把**未另指定的**budget設為20M；更窄的明示budget照樣保留，其他呼叫與戰鬥指令上限不變。原始函數沒有被override，receipt逐項列明此主機budget政策。run002已完成原先大XML的固定案例與精確重播，但它是加入nested-rune guard前的中間版本，與最後驗收分開保存。

最終測試10項通過、0跳過，其中一項真VM整合包含上述四場與各一次完整重播。最後使用Tower／Expedition較小來源作驗收，沒有因此隱匿大XML失敗或270個未消費rune卡位。凍結`native_battle.py`與`native_oracle.py`的454b5858…／81a37f48…未修改。

## 重現入口

先準備符合既有SHA的本機ELF及固定版本optional dependencies，再執行：

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
# SANGUO_NATIVE_LIBRARY 指向已凍結ELF。
python -X utf8 -m unittest discover -s tests -p test_native_encounter.py -v
```

需要另存完整四場trace時，設定`SANGUO_NATIVE_ENCOUNTER_CAPTURE`為本倉庫`outputs/`下尚不存在的資料夾；測試拒絕覆寫。未提供ELF／optional dependencies時，真VM測試明確skip，不能把該次稱為10項全部原生驗收通過。

程式入口是`NativeEncounterBattle`→`NativeEncounter`→`resolve(encounter_id, rand_values=...)`；完整實驗另經`start_experiment`。全量sweep原始driver、逐關gzip JSONL、摘要、483次初始化呼叫及34關阻擋索引均保留本機並在新證據記錄位置與SHA。正式關卡覆蓋與實服校準門檻保持不變。


## 一般request的來源身分綁定（2026-10-31）

新增[一般關卡context綁定](ordinary-context.md)：以真正開戰的Story ID與Difficulty零基索引，嚴格對回兩份配置各552個既有encounter來源及原XML片段。10項純測試與1104個來源身分回查通過；這只閉合來源身分，XML到最終敵Card、rune、初始化抽樣及server response關聯仍未知，972個legacy關卡未因此解除阻擋。完整[來源與正式API收據](../evidence/native-ordinary-context-0433-20261031.json)與[整合審核](../evidence/full-model-ordinary-context-integration-20261031.json)分開保存；沒有新增原生對局、實讀或配隊結論。
