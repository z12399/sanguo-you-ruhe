# 原生戰鬥的設定依賴與初始化界線

更新：2026-10-31。這份審計針對國際 Android 0.43.3／102 的凍結 `libMyGame.so`，檢查原生程式會讀哪些設定，以及未初始化時是否可能悄悄漏算。結果和逐函式雜湊保存在[機器可讀審計](../evidence/native-dependency-audit-20261031.json)；實際開戰、重播與設定回查另見[原生啟動收據](../evidence/native-battle-bootstrap-0433-20261031.json)。

目前共用入口要求八份表完成原生載入與回查，才可呼叫 `initialize_battle`。審計找到的 CardPool 與 Inscription 缺載問題已補入此門檻。這證明已知共用設定依賴受到檢查，尚不代表每個技能都成功觸發、全部模式輸入已還原，或與現行伺服器一致。

## 八份共用設定

| 設定 | 原生入口或讀取位置 | 對運算的影響與目前檢查 |
| --- | --- | --- |
| `CardBaseInfo.xml` | `loadCardConfig 0xa31db4`；`getCardConfig 0xa395dc` | 卡牌身分、成長、星級技能、性別等。基底472個ID逐一原生回查。 |
| `CardSkill.xml` | `loadSkillConfig 0xa3416c`；`getSkillConfig 0xa38754`；`createSkill 0xa3a214` | 技能原型、參數、條件及裝備技能。基底4261個ID逐一回查；工廠建構成功另作覆蓋，不能當效果成功。 |
| `Skin.xml` | `loadSkinConfig 0xa35e54`；`getSkinConfig 0xa3c284` | 正數造型ID可改基礎數值及技能向量。基底1筆回查；不能因表小而略過。 |
| `NumberConfig.xml` | `loadNumberConfig 0xa366e8`；`getStrategyParam 0xa3c7f0` | 兵法實際參數。空數值映射可回傳0，不能只載兵法描述。1080個原生數值與XML相符。 |
| `Strategy.xml` | `loadStrategyConfig 0xa361a4`；`createPrototypeStrategy 0xa3c470` | 兵法原型、CD與參數組。15個ID回查，開戰前另核ID、等級、門檻、CD、參數和自動模式。 |
| `StrategyExpConfig.xml` | `loadStrategyExpConfig 0xa3699c` | 原生等級邊界及成長表。120個原生數值回查。 |
| `CardPool.xml` | `CardPool::Load 0x9d5280` | 隨機召喚池、一般隨機卡的排除集合、禁止複製集合。原生成員與向量回查，見下節。 |
| `Inscription.xml` | `loadInscriptionConfig 0xa35254`；`getBlessConflict 0xa3b26c` | 召喚繼承的跨原型衝突群。310筆數字欄位、4個衝突群及原生使用案例回查。 |

此處筆數屬[0.43.3包內基底](../evidence/client-resources/game-google-0.43.3/manifest.json)。[0.43.3.18熱更新快取候選](../evidence/client-resources/runtime-cache-google-20261031/manifest.json)是另一份輸入：477筆Card、4333筆Skill列／4332個唯一Skill ID；有效搜尋路徑和伺服端等價尚未證實。兩份快照不可混稱現行完整規則。

## 兩項會靜默漏算的依賴

`ConfigManager::getBattleRandomCard 0xa39a48` 在 `0xa39ae8` 呼叫 `CardPool::getConjureCards 0x9d5900`，在 `0xa39c14` 呼叫 `isAbandonCard 0x9d5870`。Proto100的敵方複製另外呼叫 `isNotCopyableCard 0x9d58a0`。因此，空CardPool可能造成無卡可召喚，也可能漏掉排除／禁複製限制。這些都不能當成遊戲效果。現在會先執行真CardPool建構子與XML載入；原生回查得到召喚池11為 `[4,58,107,220]`，池12為 `[10,16,109,207]`。

Proto94、98、101的召喚繼承分支各有三處 `getBlessConflict` 呼叫。該函式除了Card／Skill配置，還讀取 `ConfigManager+0xa8..0xb0` 的衝突群。`loadInscriptionConfig` 才會填入這個向量。源XML有兩個相同的群標籤3；原生保存四段有序群組，不按這個標籤去重。

獨立小VM使用同一組原生函式做載前／載後對照，沒有替換衝突判定：

| `getBlessConflict(card, star, oldBless, candidate)` | 載入Inscription前 | 載入後 | 意義 |
| --- | --- | --- | --- |
| `(4,5,0,2080)` | 0 | 1 | 張郃既有Proto203與候選格擋Proto206同屬跨原型衝突群。 |
| `(4,5,0,2065)` | 1 | 1 | 同原型閃避衝突原本已能判斷；不能用這個案例證明衝突群載入正確。 |
| `(4,5,0,2000)` | 0 | 0 | 雷咒Proto1的非衝突對照。 |

所以「技能工廠都可建構」不足以排除設定漏載。現在 `load_combat_config()` 會載齊八表並檢查，未完成readiness即拒絕開戰。

## Proto506、模式輸入與隨機來源

`Card::getAttackBase 0x9d2bb8` 和 `getHPBase 0x9d2dc0` 直接讀第二個祝福欄位 `Card+0x28` 的SkillConfig。原型為506時，`param[0]` 決定固定或百分比加成，攻擊用 `param[1]`，生命用 `param[2]`；另有基底成長、造型固定加成與負值歸零。這條數值路徑依賴CardBaseInfo／CardSkill／Skin，沒有讀Rune.xml。這不證明符文取得、裝備合法性或所有客戶端Rune功能；Inscription仍因上述繼承衝突而必載。

`BattleSpecialInfo::load 0xa13eb0` 從傳入XML節點讀ExtraCard、VictoryCondition及Dialog，`setCardBattleSpecialInfo 0x9d70e4` 再複製到戰鬥物件。它是模式輸入，不要求把所有關卡表塞進共用singleton。現有入口接受manifest member與有索引的SpecialInfo節點路徑，執行原生XML解析／載入／setter，再逐欄回查；Tower19已有完整原生運算與checkpoint重播案例。省略它只表示這次指定一般戰鬥，不能推論真實魔王沒有特殊勝利條件或預置卡。隱含boss-profile路徑仍以 `initPlayers(-1,-1,-1)` 停用，不能冒充已套用特定魔王模式。

戰鬥內使用已指定的亂數帶，原生setter／getter為 `0x9d7010`／`0x9d7050`，輸入會完整回查。其上游 `BattleRandInfo::makeRandomValue 0xa52198` 使用 `random_device → MT19937 → uniform_int_distribution<int>`；目前入口沒有聲稱重建此生成器的種子。另一個 `CardLevelInfo::getCard 0xa4fc9c` 在 `0xa4fda8`、`0xa4fdf8` 呼叫libc `rand`，負責關卡候選卡的加權抽取。明示卡牌向量避免了這個上游生成步驟；不能用戰鬥亂數帶或Python種子冒充它。

Inscription loader在 `0xa35420` 讀TextStrings作名稱／描述；衝突判定讀數字ID及原型，不用那些字串。名稱尚未初始化的界線須保留，無需據此假設所有文字資源都是傷害運算依賴。掃描也看到GameEventManager事件派送；隔離VM未建立真實UI／應用監聽圖，沒有一般虛擬回呼的完備性證明。

## 審計覆蓋與可重現性

本次從完整133類技能的321個建構／方法記錄起查，另加入BattleLogic、BattlePlayer、BattleCard、PrototypeSkill及兵法／輸入生成器。補入EH-frame的無名稱函式邊界後，共803個起點、728個遊戲區段函式，其中9個沒有dynsym名稱；直接分支未解析目標為0。掃描保存BL／尾呼叫、函式bytes雜湊、PLT解析及singleton參照候選。

這是直接呼叫的有界閉包：區段為 `0x9c0000..0xa60000`，636處BLR／BR並未一般化解析，單純ADRP／LDR參照也不是完整資料流證明。未發現第九份共用運算表，不等於已證明整個客戶端只依賴八表，更不能推論52份XML全要載入。後續加入新的入口／模式／效果路徑時，仍須擴展閉包、核對讀取及補原生使用案例。

固定執行器版本為 `NativeOracle 81a37f48…`、`NativeBattle 454b5858…`。本次另跑8項真VM邊界測試與6項NativeRunner適配器測試全部通過，包含資料import拒絕、唯讀ELF、double free、指令上限、checkpoint和結束點檢查；八表負對照及回查也通過。原生啟動收據另保留21項測試、7場完整案例及各場精確重播。

目前allocator是單調配置、不重用，沒有ASan式UAF讀寫追蹤。函式入口觀測只表示進入，不表示效果成功或傷害歸因。NativeRunner保留原生結束旗標，不臆造UI回合、積分或勝率；完整實卡技能向量、模式對應及實戰校準仍須獨立驗證。模型整體契約見[完整模型契約](full-model-contract.md)，既有候選模型見[可執行模型](executable-model.md)。
