# 原生基礎勝負與回合單位

取得日期：2026-10-31。國際Google渠道Android 0.43.3／102 ARM64程式，狀態為 **`packaged_not_live`**。本輪只讀程式、既有離線結果及狹義分支probe；沒有操作模擬器或帳號，也沒有修改既有凍結source。完整位址、29個函數的bytes雜湊及案例摘錄見[機器可讀證據](../evidence/native-victory-0433-20261031.json)。

普通核心的終局條件包含「一方沒有牌庫、手牌及場上卡」，城牆有生命仍可敗。只檢查城牆的舊Python候選模型因此不完整；本文件提供修正依據，沒有在本輪改寫該模型。

## 獨立結果旗標

這一層沒有查到單一勝負enum；原生保存五個獨立byte，不能合併成互斥分類。

| BattleLogic欄位 | getter | 意義 |
| --- | --- | --- |
| `+0x3c` | `isBattleEnd()` | 是否終局 |
| `+0x3d` | `isPlayerDownWin()` | 下方基礎勝利 |
| `+0x3e` | `isPlayerConditionSuccess()` | 下方勝後，所有附加勝利條件通過 |
| `+0x3f` | `isTimeOver()` | 已達內部turn上限 |
| `+0x40` | `isPlayerDied()` | 走過`playerDie`路徑 |

getter在`0x9d70a4..0x9d70c8`。建構時均清0；`timeOver`與`downWin`可以同時為真。附加條件不通過也不會把`downWin`改成假，應另外保留`conditionSuccess`。這不等於各模式的星級、積分或伺服器結算已還原。

## 牌空、城牆與判定次序

`BattlePlayer::isCardsEmpty()`（`0xa10538`，48 bytes）只檢查三個容器count：牌庫`+0x30`、場上`+0x90`、手牌`+0x60`。三者全0才是真；墓地`+0xc0`不參與。只清空牌庫不足以判敗，墓地仍有可復活卡也不阻止牌空判定。此函數不逐卡檢查HP或state。

`execEndPhase()`（`0x9d8644`）依下列順序寫入結果；後面的分支可以覆寫前面的勝方：

1. `currentTurn >= maxTurn`：置`end=true, downWin=false, timeOver=true`。
2. 檢查雙方牌空。只有下方空→下方敗；只有上方空→下方勝；雙方同空→此函數入口的`current`方勝。
3. 檢查城牆。下方HP≤0優先判下方敗；否則上方HP≤0判下方勝。人工入口兩方同0時走下方敗；不據此宣稱正常實戰一定能到達雙0入口。
4. 兩方`checkCardOnField()`，再在已終局且`downWin=true`時逐項檢查附加`VictoryCondition`。全部通過才置`conditionSuccess=true`；空條件列表為真。未勝時不重新計算該旗標。
5. 更新魔王HP快照後，交換`current/idle`。因此終局snapshot的`current_side`已可能是另一方，不能用它反推雙空分支的入口行動方。

例如同時達回合上限且上方牌空，結果可為`end=true, downWin=true, timeOver=true`。上方牌空但下方城牆已0，後面的HP分支會把勝方改為下方敗。牌空檢查先於場上清理，不能擅自把容器count換成「HP正值的卡數」。

城牆歸零另有立即路徑：`playerReceiveDamage`在既有觸發檢查後扣HP，≤0時clamp至0並呼叫`BattleLogic::playerDie`（`0x9d8cf0`）。該函數立即置`end/playerDied`，勝方由死亡玩家是否為上方決定，無須等到end phase。

## phase與回合單位

`currentPhase=+0x20`、`nextPhase=+0x24`、`currentTurn=+0x28`、`maxTurn=+0x38`。`execTurn`的原生跳表`0xf15310`對應：

| phase值 | 動作 |
| --- | --- |
| 0 | `execDrawPhase` |
| 1 | 當前方`summonCard` |
| 2 | 當前方`execStrategyPre` |
| 3 | 當前方`execStrategy` |
| 4 | 當前方`execCardBattlePhase` |
| 5 | `execEndPhase` |

`execDrawPhase`先將`currentTurn`加1（`0x9d8450..0x9d8458`），end phase才換邊，因此內部turn是一方的行動半回合。排隊效果先於phase switch處理；牌空勝負不在每次傷害後立即計算。

畫面回合有直接顯示證據：`CardBattleLayer::exec`在`execTurn`後呼叫`updatePlayerStates`（`0x7b1d70..0x7b1d7c`）；後者在`0x7b25a8..0x7b25bc`取得turn並換算，於`0x7b25d8`轉字串，再由`0x7b25fc`傳給label虛擬setter。對非負turn，顯示值為 **`(currentTurn+1)//2`，即ceil(turn/2)**，不是從兵法門檻推測。

| 內部turn | 0 | 1 | 2 | 3 | 11 | 40 | 80 | 180 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 畫面回合 | 0 | 1 | 1 | 2 | 6 | 20 | 40 | 90 |

建構函數從`0xf15300`讀取`(-1,-1,-1,80)`寫入`+0x2c..+0x38`，所以**預設maxTurn是80內部turn，對應40畫面回合**。`setMaxTurn`（`0x9d91d8`）以unsigned比較接受0至180，超出範圍忽略，並非clamp；180是可設定上限，並非預設值。既有Python原生適配器限制1至180，是主機允許域，不能倒推原生setter不接受0。

魔王、軍團邪神及軍團副本的三個開戰callsite會把正值配置`limitTurn`左移1再呼叫setter（`0x7c0d88`、`0x7c1de0`、`0x7c8a54`），故配置40→內部80→UI40。軍團邪神callsite使用`getBossShowInfo`；具體response選到哪筆配置仍需另證。這項單位證據也不會自動解決魔王position/gate/HP覆寫tuple。

## 現有案例與查核界線

已讀取既有`outputs/native-full-inventory-20261031/guide-battles-run001/card-1.json.gz`，未重跑243張圖鑑卡。該次明示輸入為曹操Card1對青州兵220，雙方城牆100000、maxTurn40個內部turn，使用候選cache配置；不是live戰報。

第79至82張snapshot：內部turn11、phase4，上方牌庫／手牌／場上全空，墓地含220、城牆仍100000，尚未終局。第83張進phase5後：`end=true, downWin=true, timeOver=false`。這是對「城牆未破但牌空結束」的完整離線例證；其終局畫面回合依callback換算應為6，沒有在本輪實際打開UI。

另以人工count/HP及空列表供原生函數做25項狹義分支probe，核對三區牌空、墓地不計、雙空行動方、超時覆寫、HP優先及setter邊界。probe未替換任何原生函數，但人工記憶體fixture不是完整合法戰場，不與上述完整offline run或live校準混稱。

`CardBattleLayer::battleEnd`先依`playerDied`選死亡動畫，再依`timeOver`選超時動畫，其他情況直接進`battleEndFinish`；這是顯示流程，不能取代基礎勝利與附加條件旗標。14種`VictoryCondition`仍交原生執行，本文未手譯完整模式獎勵規則。
