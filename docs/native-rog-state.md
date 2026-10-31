# 探地牢的原生模式狀態與剩餘規則

日期：2026-10-31。新增[獨立狀態適配器](../src/sanguo/native_rog_state.py)、[原生回歸](../tests/test_native_rog_state.py)與[機器收據](../evidence/native-rog-state-0433-20261031.json)。本批只使用凍結ELF、原包及快取候選；沒有操作帳號、進入地牢或花費資源，也沒有修改原戰鬥核心。正式11項地牢規則仍為Unknown。

## 名稱與範圍

Rog與「探地牢」有直接客戶端文字鏈：`RogLayer::onResetClick`在`0x93d730`載入`ROG_RESET_TIP`；既有0.43.3 `TextStrings.xml`對應「是否要重置探地牢？」。`Help name="Rog"`亦有八條說明。本批綁定這份有版本的文字與consumer，不是因英文類名相近就把Rog與爭鋒Expedition混為同模式。文字表來源仍是先前封存的0.43.3中國渠道檔，不冒稱新取得了國際快取的整份文字表。

入口等級另有獨立consumer：`ConquestLayer::onClickRog`比較角色level與Common的`RogLevel`，不足就顯示開放提示，達標才跳模式頁。兩份XML的`RogLevel=50`、模式計算用的`RogPlayerLevel=50`及後文`RogMoneyLevel=50`是三個不同欄位；不能因數字相同，把角色50級開放與探索進度付費合為一條規則。

既有`rog_start`只解決一場response到戰鬥的輸入。這次補的是戰鬥外的`RogInfo`：原始類別具有兩個完整DateTime、完整Card池、兩個int向量、六份Deck、目前Deck索引及十個原生整數欄。收到Get、Reset、Refresh、Restart、EventPay或End成功response時，UI透過原始`RogInfo::operator=`整體替換本機狀態；勝負、付款或重置不由本adapter自己推導下一份狀態。

## 可以實際執行的部分

```python
state = battle.parse_rog_body("rog_get", body, input_source=source)
battle.accept_state(state["id"])
deck = battle.resolve_current_deck(state["id"])
```

`NativeRogState`以composition繼承既有完整Card／response介面，新增六種原生Message constructor、writer、parser的路由。輸入是含command的完整解壓body；必須原生parse成功、消耗全部bytes、成功結果碼為0，並由原writer逐byte產生相同body。截斷、尾字節、錯kind、非0結果碼會失敗並poison session，須還原已知checkpoint才能繼續。

人工fixture要求十個signed32、兩組**八個**signed16、完整Card物件、兩向量、全部六Deck及索引，沒有以0補缺。DateTime最後兩short為weekday／year_day，直接保留，沒有用前六欄推算。Card保留原生wire60 bytes的所有欄位，`+0x3a`仍列未知UI旗標；物件64 bytes另有未被wire輸出的尾4 bytes。兩種大小不能混稱。

目前Deck的原生getter以Deck的CardID順序在收到的Rog池尋找第一筆同ID，複製完整64B Card；這是模式提供的池，與帳號持有UID表不同。適配器逐張比對完整欄位及64B雜湊；原生getter若因池缺卡而省略項目，operation會明確阻擋。沒有把「少了一張但沒拋例外」當可用編隊。兵法getter按選中ID取得原配置上限等級，開始turn從Deck原欄位取出；來源狀態須保持不變。

六份Deck是六個保存編隊，**不是**六個出場槽。本批沒有替玩家統率或部署槽數補固定6／8／200。`max_cost`、`wall_hp`、`player_level`目前回`null`並列原生CommonConfig／RoleExp依賴；其他已閉合狀態不因這三項尚未接通而丟失。

另對原包執行一次有界`CommonConfig::Load`探查，真實讀取4731B的封存XML後，因未實作import `pthread_mutex_lock`失敗。原始錯誤、calls與SHA保留；沒有安裝假的locale／mutex結果、寫入替代數值或把半次載入當成功。這不影響另兩個session已完成的Rog response解析，亦沒有因此啟用依賴它的context getter。

## 十一項規則的client證據與缺口

| 正式Unknown | 本批能證的client流程 | 仍待閉合 |
| --- | --- | --- |
| 初始化 | `RogInfo::parse`完整讀入模式狀態；Get成功後原始assignment替換 | 伺服端初值、初始抽樣與帳號／賽季條件；ctor的人工預設不是初始探索事實 |
| 卡池 | 收到的Card池及目前編隊可原生查詢；CardPool有分type的Rog候選表 | server如何選出候選、機率、是否排除所有新卡／造型；不能把整個配置表當當輪實際可選池 |
| 統率／編隊 | 原RogDeck會對池中實卡呼叫`ConfigManager::calcCost`；上限來自`getRogPlayerCost` | 原生CommonConfig與ExpConfig完整依賴、實際槽數及server接受範圍；不沿用普通帳號maxCost |
| 敵方生成 | RogInfo.xml有Section區間與Level ID；`randRogId`按首個含進度區間選候選ID；最終敵方由`MessageReturnRogStart`完整BP/Card提供 | 這條本地隨機helper與server實際選關關係、重試／刷新如何改敵人；未有serverresponse不代造 |
| 戰前調整 | 六Deck、當前索引、兵法ID／開始turn、銘文選擇有獨立Message／UI流程 | 各操作所有閘門、跨戰鎖定與server校驗尚未完整執行 |
| 單場覆寫 | `onWebRogStart`新建BattleLogic，原`initPlayers(-1,-1,-1)`；玩家level／牆HP由Rog進度helper新算，對手由response，RNG／SpecialInfo明確傳入 | 單場完整context adapter尚未新增；maxturn、模式條件須有源，不能把單場false route當整模式 |
| 勝利跨層 | 成功`onWebRogEnd`拿response中的新RogInfo整體替換；開戰不用上一局BattleCard deque作輸入 | 不能由此推「全部HP保留」或「全部復原」；server是否改池、移除死亡卡、改資源仍需有源後續response |
| 失敗／命數 | `RogInfo+0x28==1`觸發「本次闖關已經結束」提示；另有reset／refresh／restart計數consumer | `+0x28`是已測結束判型，不命名為剩餘命數。歷史「最後一條命」的精確扣法／恢復仍未知 |
| 50層付費 | `onBattleClick`比較原生進度值`+8 >= Common.RogMoneyLevel`且`+0x44 < RogEventMoney`才彈付款窗；兩配置分別為50及1 | 進度raw值與UI顯示樓層邊界、付款後server扣款與標記持續時間；沒有用「以上」文字補邊界 |
| 重置 | Reset確認送獨立request；layout顯示`MaxReset - state+0x20`、`MaxRefresh - state+0x24`；restart使用另一組費用／次數 | reset／restart不是同一按鈕。日界線、清除哪些欄及費率由response/server決定，不由按鈕名稱推出 |
| 獎勵／紀錄 | Rog事件配置有排名Reward；End／Restart／EventPay response帶RoleBase、GeneralRewardsReturn及新RogInfo | 派獎／重複領取／排名server規則；本adapter整body回寫相同不等於已執行所有領獎consumer |

原包有82個Rog Level、快取86個；各有7個Section，其中最後區間end=10000是配置區間值，不能宣稱遊戲有10000層。Rog CardPool原包type0–3，快取多type4；完整原節點與雜湊在收據，候選數不等於當輪抽到的數量。這些來源與單場enemy encounter仍保留各自身分，不把同名敵卡改寫成玩家模板。

## HP、命數與付費的具體界線

`getRogPlayerLevel`的原始程式讀Common起始level及level-up間隔，作原生signed除法／加法後取與90的較小值；HP與統率再查ExpConfig的RoleExp。`onWebRogStart`明確將新算牆HP寫進下方BP，完整Card池的float AT／HP則仍走普通出生。這是指定client consumer的依據，沒有證明server跨層狀態與它的全域等價，也未在本批為缺依賴手填50、3000或任何統率。

付費窗的文案使用「金券」，尚不能把XML1直接記成已扣款。adapter只有在收到一份完整有源成功response後才替換狀態；`advance_without_response`始終阻擋，不會自行將樓層加1、命數減1、付費標記設1或替換卡牌HP。人工測試中任意第二份response只是驗證置換，不宣稱reset真正會產生該組數字。

## 驗收範圍

兩配置各六種response，共12組原生writer／parser完整往返與12對assignment checkpoint重播；兩個額外狀態置換案例；10個負域。currentDeck保留池中的rune、evolve、exp、float32及匿名UID，次序按Deck而非池排列。測試沒有啟動新地牢戰鬥，更沒有用一場普通對局取代跨層證據。

第一輪5項測試通過；其source／log／captures保留。新增完整64B池卡相等guard後另跑第二輪，正式結果與確切時間見收據。只改新增adapter／測試，所有既有frozen來源不動。這批完成「可接收、保存、置換、查詢的原生模式狀態」；完整server探索生成、合法操作與實服連續兩層仍未驗收。
