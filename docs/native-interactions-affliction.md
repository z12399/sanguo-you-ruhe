# 豪氣、控制與異常落地的原生互動回歸

日期：2026-10-31。本批補[驗收契約](full-model-contract.md) E／F 的局部互動分支：**7項新測試通過，兩配置各90格獨立路由對照，另完成8次原生自動對局（含2次checkpoint重播）**。沒有重跑243圖鑑／327持有卡掃描，沒有修改凍結核心或操作帳號。E／F整體仍未驗收。

[證據](../evidence/native-interactions-affliction-0433-20261031.json)綁定24個原始函數及關鍵指令雜湊；[固定輸入](../models/native-interactions-affliction-0433-v1.json)與[新測試](../tests/test_native_interactions.py)分開保存。ELF為Google `0.43.3/102`、SHA `31ee9c66…c0a1e4a`；原包配置與更新快取候選各用全新VM載入八份必要表、逐項回查，再由配置checkpoint建立每個案例。這些是離線機制證據，不是實服或伺服器等價證明。

## 固定案例與比較方法

兩側都用配置中的青州兵Card220、Lv1、一星，各一張原生ExtraCard預置在場，空主要牌庫、雙方城牆各1000000、無兵法、原生回合上限6、亂數帶固定為`[1]`。原本有序技能`950／876／953`全數保留，沒有刪除恐襲、假死或自爆。追加技能全部引用既有XML SkillID；直接放入blessing槽是人工機制輸入，未宣稱玩家可以取得或這樣裝備。

低層案例呼叫原始`beginReceiveAffliction`、`receiveAffliction`、抵抗檢查、清除與tick函數，讀回16個原生異常槽位及其實際type／value；不寫入成功旗標，也不以技能exec入口當作效果已成立。每格從同一checkpoint重新開始，避免先施放的封印改變下一格。全自動案例則只由原始戰鬥流程、真正技能caller產生異常，逐microstep保存狀態。

預期表來自已定位的原生分支、遮罩與固定序列，沒有另寫一份接收／抗性算法再拿相同算法相互比對。完整觀測重播的範圍為已記錄快照、異常槽、exec入口計數與名稱事件，不稱所有VM位元均相等。

## 豪氣與所測Prototype340的控制抵抗

| 對照 | 窄域結果 |
| --- | --- |
| 裸卡，checked／unchecked begin及direct receive | 所測10種異常都可落地 |
| 豪氣2200／Prototype240，checked begin | 所測10種都被共用抵抗入口擋下 |
| 同一豪氣卡，unchecked begin或direct receive | 所測10種都可落地；這只描述這兩個API入口 |
| 魔軀1003／Prototype340，三種入口 | 低層遮罩`0x138`都拒絕type3／4／5／8；所測0／2／6／7／14／15可進入該層 |

所測type為火0、炸彈2、繳械3、沉默4、昏迷5、重傷6、鎮魂7、封被動8，以及原生類別NoAttack2（14）／NoMagic2（15）。type14／15在340的低層遮罩中不被拒絕，不等於所有實際技能caller都能穿透340；它們可能先做其他檢查。不能單靠名稱或天罡文字把整張表擴成通用抗性定義。

在豪氣卡上，以原生direct入口放入type8、value0時，`isNoPassive()`仍為false；改成正值後，被動抵抗暫停，checked昏迷可以落地。清除type8後，豪氣重新擋下新的沉默；先前已落地的昏迷仍保留。另有抵抗API的顯式bypass旗標對照。這不是宣稱任何一般封印技能都能先穿豪氣：該介入路由已完整記錄，不能略去。

## 真正技能caller的差分

兩profile結果相同，但只代表這幾個指定案例：

| 全自動案例 | 原生結果 |
| --- | --- |
| 妖刃5技能286＋鎮魂502攻擊豪氣2200 | 實際觀察到重傷value100與鎮魂value1；52個microstep終局，checkpoint重播完整觀測一致 |
| 鬼球1技能21攻擊裸卡 | 實際觀察到昏迷type5，30個microstep終局 |
| 同一鬼球來源攻擊豪氣2200卡 | 技能4確實進入exec，未觀察到昏迷type5；33個microstep終局 |

原始`PassiveSkillAttackWound332`及`PassiveSkillAttackCurse336`的caller使用`beginReceiveAffliction(..., false)`；鬼球所屬`ActiveSkillStun4`使用`true`。這閉合了「豪氣擋一般控制，但實際重傷／鎮魂仍會落地」的指定原生路徑。完整對局保留了傷害、目標抽樣與原卡其他技能；沒有人工指定異常成功或更換seed。

## 重施、清除與數值邊界

昏迷type5依序收到`2、1、4、0、-1`，原生value依序為`2、2、4、4、4`，是保留較大值，並非相加。炸彈type2依序收到`2、9、1`仍保留首次的`2`。本批測了這些signed32小值、0及負值，不冒稱所有溢位、大值或取整分支已驗證。

原生`execNoEffectAffliction`呼叫一次後，所測控制3／4／5／8／14／15被移除；其virtual exec直接回true。重傷6及鎮魂7回false而保留，炸彈2不在這個helper的遍歷範圍。因此，不能把測試value2直接命名為「剩餘兩回合」。這是對原始helper的明確結果，完整phase排程及其他持續傷害各有自己的運行路徑。

`removeAfflictionAllExceptCurse`只保留slot7，之後`removeAfflictionAll`清空。另以真正建構但尚未在場的BattleCard驗證：direct昏迷被拒、鎮魂可落地。這個狀態准入案例沒有驗證死亡／復活的身分或異常繼承。

## 失敗沿革與未涵蓋範圍

首次探索把Python bool交給只接受整數／指標的ABI入口，被host拒絕，沒有取得戰果。首輪新測試的兩個自動對局在觀測收尾誤用不存在的host屬性而失敗；5項通過、2項error的原log與舊測試來源保留。修正觀測器屬性名後，以全新run002完成7項測試（80.710秒）。本頁180格及8次的計數只含接受的run002，未將前次觀測失敗當成功。沒有改戰鬥程式、配置、技能、預期路由或亂數帶來讓案例通過。

本批尚未涵蓋神速、附身、召喚／死亡／復活繼承、多來源光環、所有清除producer、重上場、完整控制與抗性種類、隨機分布或實服保留案例。附身尚未綁定確定ID，沒有拿化身或複製替代。正式data的Unknown與配隊建議門檻維持原狀。

重建時設定凍結ELF路徑及optional native dependencies，另給全新輸出目錄，再執行`python -m unittest discover -s tests -p test_native_interactions.py -v`。各案例原始結果、完整自動對局快照、配置收據、失敗資料與反組譯索引在本機`outputs/native-interactions-20261031/`，逐檔SHA見證據。
