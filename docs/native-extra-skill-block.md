# 開戰前附加技能的producer缺口

日期：2026-10-31。指定Google `0.43.3/102` ELF的`initExtraSkill`有必要的current-iterator前提；既有開戰前呼叫路徑未建立該前提，非空輸入會在原生函數中失敗。統一入口應在preflight明確阻擋非空`extra_skill_ids`，保留原失敗，不把無效初始化變成可用戰果。凍結核心不在此批修改。

這項缺口與**預置ExtraCard、銘文、符文、造型、空附加技能列表不同**；不能把它們一起封閉。豪氣／異常互動批使用原生ExtraCard及blessing欄，未走非空`extra_skills`。

依據見[獨立靜態證據](../evidence/native-extra-skill-producer-block-0433-20261031.json)。來源ELF SHA為`31ee9c66…c0a1e4a`，範圍`packaged_not_live`；保留12個完整函數的機器碼SHA、callsite索引及指令bytes。這批沒有操作帳號、程序、裝置或修改遊戲記憶體。

## `+0xe8`是當前技能iterator

`BattleCard::initExtraSkill`（`0x9db620`）在向量非空時，於`0x9db658`讀取`BattleCard+0xe8`，隨即在`0x9db668`解引用、保存當前`PrototypeSkill*`。此欄不是player指標。追加技能並排序後，它搜尋同一個skill指標，將iterator重定位回該位置。也就是說，函數要求原本已有可解引用的當前技能iterator。

真正的BattleCard constructor（`0x9da80c`）先將此欄設0，再於`0x9da988..99c`把當時空的skill-vector.begin存入`+0xe8`，之後才呼叫`initSkills`分配及排序技能。`initSkills`沒有刷新`+0xe8`。因此，剛建構完成的卡有技能列表，不代表current iterator已可用。

既有`NativeBattle.initialize_battle(nonempty extra_skills)`在原生start／draw之前，對主要牌庫的卡呼叫這個函數；即使已建立所屬BattlePlayer，仍未建立current iterator。獨立能力批保存的原生失敗恰在`0x9db668`，沒有當成成功或noop。

## 已找到的真caller與未找到的上游

唯一找到的直接呼叫點是`0xa08e08`，位於`BattlePlayer(vector<Card> const&, BattleLogic*, vector<int> const&)` constructor（`0xa08ca0`）。它先建立`BattleCard(false)`，看到extra向量非空就立即呼叫`initExtraSkill`，然後才寫入Card的player指標；此流程也沒有建立所需iterator。

對凍結ELF `.text`的對齊B／BL指令與全部REL／RELA項目作有界掃描，只找到上述method caller，未找到該extra-vector constructor本身的直接分支或位址重定位引用。因此目前沒有閉合一條可用的初始附加技能mode producer。**這不是證明它完全不可達**：外部呼叫、計算出的間接呼叫、其他binary／版本及伺服器行為都不在這個否定範圍。

## 正常生命週期為何不能隨意前移

原生`resetAttribute(bool)`（`0x9deda4`）把已填充的skill-vector.begin寫入`+0xe8`，但同時重設數值、異常、兵法技能等狀態；正常draw、召喚／復活等生命週期及`addExtraCard`有自己的呼叫點。不能只為了通過extra初始化，在未證時機插入它。

`resetSkillPhase(PrototypeSkill*)`（`0x9dbba8`）也會重設iterator，但無參數同名函數（`0x9dbb28`）不會。`execBattlePhaseSkill`（`0x9dbe8c`）在戰鬥中推進iterator，走到end時重設begin。這些都支持它是執行中狀態；不能直接寫iterator、補一個假skill，或任挑reset API後宣稱找回原始producer。

目前的處理是明確封閉無依據的初始非空入口，由runner另外保存拒絕與未受影響的正例回歸。這份證據只保存靜態原因及既有負例索引，不假稱runner修正已在本檔內實作，也不更動原生機制。
