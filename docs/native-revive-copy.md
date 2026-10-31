# 死亡、重生與複製的實例身分

日期：2026-10-31。本批在凍結 Google 國際客戶端 0.43.3 的原始 AArch64 程式上，分別載入原包與快取候選配置。只做離線人工回歸，沒有操作帳號、裝置或網路，也沒有修改既有核心、原生指令或技能效果。

[明示輸入](../models/native-revive-copy-0433-v1.json)、[5項測試](../tests/test_native_revive_copy.py)與[原函數／執行證據](../evidence/native-revive-copy-0433-20261031.json)固定以下子域。復活沿用實例、複製重建模板，分開驗收；相同 CardID 或 UID 都不會合併兩個實例 alias。

## 完全自動的死亡與重生

兩份配置各由完整14欄人工 Card JSON 建立 Card4、1級、1星，保留 exp456、evolve5、兩個原技能輸入1093／2200；敵方為200級青州兵。原卡技能全部保留，雙側城牆1000000、無兵法、tape `[100]`、native turn上限20。

此組從初始牌庫起，沒有預先傷害、移區、加狀態或手動呼叫技能。原始抽牌／上場／攻擊產生真正死亡，觀測鏈為：

```text
dieCard：原實例進普通grave，state3
execMovingCard → onDied → 原生trigger-type10
PassiveSkillRevive::exec（Skill1093／Prototype202，[100]）
reviveCard：同一實例reset，再進hand，state1
原生後續上場：仍為同一實例，state2
```

兩個配置的首次運行均168個microsteps到native end，各出現5次202→reviveCard。每次仍是原 BattleCard 與原技能物件，實例的 CardID、等級、星、exp、evolve、skin及兩裝備欄保持相同。各自再由 checkpoint 完整重播一次，共4次整局；snapshots、實例／狀態／zone、數值事件、effect entries、技能及傷害觀測全等。這是同一觀測器的重播，未宣稱完整VM位元或實服等價。

## 復活 helper 的身分、數值與目的地

另以 Card10、70級、3星、skin1、exp456、evolve5、原技能1093／2200作元資料探查。原 Card14 由真正 JSON parser 建立並逐欄回查；原始64-byte來源在操作後不變。BattleCard只核它實際承接的欄位，沒有聲稱它也承接了 UID／locked／lucky 等全部Card欄位。

原生 API 先修改 current AT +17、maxHP +53、以 `receiveDivineDamage(123,null)`預傷，並加入重傷37、鎮魂1；沒有直接寫入欄位。這張 skin 卡含原338假死與340抗性，因此 helper 格**直接呼叫原 `dieCard` 作人工移墓**，不把它說成致死傷害結果，也不刪除／抑制假死來強行通過。真正致死 caller 由上面的全自動組另驗。

| 原方法／準備區 | 復活結果 |
| --- | --- |
| `reviveCard`，hand未滿 | 同一指標移出grave、附加到hand，state1 |
| `reviveCard`，hand已有5張 | 同一指標放到既有deck最前，state0；hand仍滿 |
| `reviveCardToDeck`，hand未滿 | 仍放到deck最前，state0 |

三格都經原 `resetAttribute(true)`：current AT回原 ATBase2580，HP／maxHP回原 HPBase8880，AT modifier歸0，重傷與鎮魂都清除；exp／evolve／skin／兩裝備與原永久技能物件保持。它沒有重新 `makeInfo` 或建立另一張 BattleCard，也沒有立即返回field。

原 `dieCard` 的離場處理已清除重傷等狀態，但鎮魂7仍留在grave。上列低層 helper 自己沒有鎮魂閘，直接呼叫可把它清掉。這個API能力不等於真實復活技能會繞過鎮魂。

## 真正202／53技能的鎮魂閘

用不含338／340的完整 Card4另做原方法介入格，原生傷害確實使它進grave，再呼叫它已有的原202，或己方既有的原53。只在這些有界API格手動呼叫技能；未當成自動戰鬥次數。

| 原技能 | 鎮魂物件存在、值0 | 鎮魂值1 |
| --- | --- | --- |
| 1093／202 `[100]` | 呼叫`reviveCard`，同一實例到hand | helper不被呼叫，保持grave及原數值 |
| 1228／53 `[100,0,1]` | 呼叫`reviveCardToDeck`，同一實例到deck前 | 選中後濾除鎮魂卡，helper不被呼叫 |

閘判斷是原值大於0，不是單看指標存在。53在本批只測這個單目標、p2=0、p3=1配置，沒有擴稱各勢力／性別／多目標或選中後改選的所有分支。

## Prototype100重建另一張模板

複製來源是另一張完整 Card10／skin1，原 Card14有exp456、evolve5、inscription2200與rune6708。原生修改後敵實例的current AT3371、HP8810、maxHP8933，並帶重傷／鎮魂。己方Card220保留原技能，再以已有的原8007或2868呼叫100的原 `exec`；這是明示API格。

| 原Prototype100技能 | 原 params | 新實例current AT／HP | 新實例ATBase／HPBase／maxHP |
| --- | --- | --- | --- |
| 8007 | `[100,1,0]` | 2580／8880 | 2580／8880／8880 |
| 2868 | `[100,1,1]` | 1／1 | 2580／8880／8880 |

兩者先經原 CardPool不可複製名單，再由原 `Card` constructor／`makeInfo` 產生新的Card、`conjureCard` 建立新的BattleCard。這些配置沒有第四參數，實際保留CardID／level／stars／skin1／inscription2200，第二裝備rune、exp、evolve均為0；原生暫存Card的UID、bless、lucky、locked亦為0。沒有把未測的p4=1分支當已驗。

新實例與敵來源指標、技能物件均不同。技能由所選模板／skin與保留裝備重新初始化；原來源的傷血、AT變化、重傷及鎮魂不會被這兩個配置照搬。原來源Card64B與敵實例在copy後保持不變。數值基準由另一個原生false constructor按同六欄建立，沒有手寫模板計算公式。

複製品的原 `isConjureCard` 依source pointer判真，source是施放者實例。人工對它呼叫原 `dieCard` 後，走 `dieConjureCard`，進state4與獨立`conjure_dying`佇列，沒有進普通grave；當下呼叫普通`reviveCard`不會撈到它。本格沒有推進後續清理，未聲稱此時已立即刪除物件，也未外推所有召喚物都沒有其他復生路徑。

## 範圍與歷史

5項測試首次正式運行全通，97.523秒。兩配置合計6個復活helper格、8個202／53鎮魂格、4個100複製格；另外4次完全自動整局。API格由原生draw／specialSummon建立場區，不寫wait、state或iterator；非空初始extra技能仍阻擋，沒有借用該缺口。

先前窄probe曾嘗試以seal8抑制skin1的假死，但340原生抗性擋住了8，結果是HP1／state2，並未死亡。該結果、程式與log保留為未成立的準備假設；本批沒有將它重標grave或改旗標。正式helper格改用明示的原移墓API，真正死亡由自動組獨立證明。

沒有涵蓋所有復活族、假死次數／重置週期、死亡佇列全部優先序、額外一次性／兵法技能繼承、所有裝備與skin、copy的p4=1、滿field複製失敗、所有不可複製目標、鎮魂所有來源與實服養成。這份回歸補足指定原生身分／狀態分支，未把契約E或全遊戲模型整體升格為完成。
