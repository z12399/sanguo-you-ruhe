# 0.43.3 包內原生戰鬥程式：可執行機制證據

取得日期：2026-10-31。範圍為國際 Google 渠道 Android 0.43.3／102 的 ARM64 安裝包，狀態為 **`packaged_not_live`**。本次直接讀取 C++ 機器碼，沒有操作模擬器或帳號。

這批資料足以把出場、回合、事件佇列、百分比傷害、吞噬及復活的若干假說改成有程式依據的模型規格。它仍不等同於已驗證的 0.43.3.18 熱更新或現行伺服器規則；策略排名仍需與實戰核對。

## 來源與重現

來源收據為 [國際客戶端收據](../evidence/international-client-0433-20261030.json)。`config.arm64_v8a.apk` 內的 `lib/arm64-v8a/libMyGame.so` 保留原生函數符號，為 ELF64 little-endian AArch64，19,307,264 bytes；SHA-256 為 `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`。

完整外部位置、ARM split 雜湊、79 個函數的 ELF 虛擬位址／長度／原始 bytes SHA-256、133 個建構函數的排序常數與短摘錄，保存於 [機器可讀證據](../evidence/native-mechanics-0433-20261031.json)。大型二進位不加入 Git。位址不含執行期 ASLR 位移。

使用本機既有 Android NDK 27.1.12297006 的 `llvm-nm`、`llvm-objdump`。例如以證據中的本機 library 路徑執行：

```powershell
& $objdump --disassemble --demangle --no-show-raw-insn --start-address=0x9dd1b8 --stop-address=0x9dd2b0 $library
```

Google 包來自 APKFab 鏡像，官方 Google 簽章公鑰身分尚未獨立核對；此限制沿用原收據。沒有把技能描述當成機器碼證據。

## 包內已確認：階段與事件優先順序

`BattleLogic::start`（`0x9d71d8`）以 `playerDown` 為 current、`playerUp` 為 idle 開始。各模式呼叫者如何配置上下雙方尚未全部追查。

`execTurn`（`0x9d7424`）每個微步都重新依序處理：

1. 新召喚集合：`checkAura`、`onGotoFieldWithoutSummonSkill`。
2. 被動技能 FIFO，一次一項。
3. 傷害 FIFO，一次一項。
4. 移動／死亡 FIFO，一次一項。
5. 入場召喚技能 FIFO，一次一項。
6. 佇列皆空才推進目前階段。

因此，傷害產生的新被動可能先於下一筆已排入的傷害執行。把所有事件放入一個普通 FIFO，無法重現這個優先順序。另有同步例外：`triggerPassiveSkill` 會立即呼叫 onTrigger；triggerType2 的傷害計算類 exec 也立即執行，其他 trigger 的 exec 才進被動 FIFO。

階段跳表位於 `0xf15310`：

| 階段 | 操作 | 下一階段 |
| --- | --- | --- |
| 0 | 抽牌與既有手牌等待更新 | 1 |
| 1 | 依手牌順序出場 | 2 |
| 2 | 兵法前置檢查 | 成功 3，否則 4 |
| 3 | 兵法 | 4 |
| 4 | 逐張場上卡完成技能、普攻及收尾 | 全部完成後 5 |
| 5 | 結束檢查、場地整理、交換 current／idle | 0 |

`execDrawPhase`（`0x9d842c`）每次增加一個內部 `currentTurn`，因此計數單位是雙方交替的單方回合。**畫面回合是否為 `ceil(currentTurn/2)` 仍屬待驗證映射。** `setMaxTurn`（`0x9d91d8`）直接接受不超過 180 的無號整數，沒有乘二；魔王模式實際傳入值尚未在此還原。

## 包內已確認：抽牌、等待、出場、行動

`drawCardFromDeck`（`0xa09904`）先把既有手牌的等待值減一，結果不小於零才寫回；再於手牌未滿五張時從牌庫前端抽一張，`resetAttribute(false)` 並加入手牌。**新抽的牌不會在同次抽牌被減等待值。** 牌庫的初始洗牌機制不在此函數內。

`summonCard`（`0xa09a84`）依手牌順序檢查等待值，等待不大於零且場上未滿五張即可出場；能在同一階段讓多張就緒卡出場。普通出場追加到場上末端，觸發光環回呼及 `onGotoField`。該函數會把全部就緒卡放完才返回，不在兩張卡之間 drain。`onGotoField` 的 trigger8 被動 exec 與入場主動技能都先排佇列；全部入場後，被動 FIFO 先於入場主動 FIFO 執行。因此後入場龐德的生命光環可以先影響童淵尚待執行的入場吞噬，與 E104 的 5270／22256 算例相容。此算例的初始卡值仍以原實戰資料為來源。

`BattlePlayer::execCardBattlePhase`（`0xa0b4e0`）逐張完成 `BattleCard::execBattlePhase`（`0x9dbbf4`），每張依序執行主動技能、普攻、狀態與當回合加攻收尾。模型應保留每張卡的完整行動與中途事件佇列。

普攻目標先檢查嘲諷，其次允許 trigger7 取代普攻，再尋找對位卡；無對位則攻擊敵方城池（`execBattlePhaseAttack`，`0x9dc088`）。全部狀態控制的欄位名稱尚未還原。

## 包內已確認：技能排序

`initSkills`（`0x9daba8`）建立技能後呼叫 `std::sort`；比較器 `compSkill`（`0x9da7e8`）依技能物件 `+0xc` 的有號整數升冪排序。133 個非空 factory 分支的建構函數都已擷取該常數：114 個為 0，其餘如下。

| 優先常數 | Prototype |
| --- | --- |
| -500 | 338 假死 |
| -100 | 203、231、261、337 |
| 100 | 40、41、57、59、70、200、204、205 |
| 200 | 206、233、234、235、238、240 |

71、91、96、98、260、340、341 都是 0。`std::sort` 不保證同值穩定；任意技能數量下的同值排序不能直接當作 XML 順序。若模型保留輸入順序作為同值策略，必須另列假設。

## 包內已確認：死亡、召喚、復活

移動佇列遇 state3／4 時呼叫 `onDied`（`0x9d8160`）。`onDied`（`0x9de5dc`）先依技能排序排入自身 trigger10 死亡被動，再通知「有卡死亡」觸發系統；受被動封鎖時會跳過。它本身不刪除場上物件。進一步追查 `receiveDamage` → `dieCard`（`0xa0ac08`）後確認：未被假死攔截的致死傷害會立即從場上容器移除普通卡、送入墓地並排入移動事件；其餘卡的 position 保留空隙，不立即重編。結束階段的 `checkCardOnField`（`0xa0b574`）移除非 state2 的場上卡並壓緊位置；普通卡入墓，召喚物不入普通墓地。其他傷害／移動呼叫者的完整離場時點尚未全數列舉。

`conjureCard`（`0xa0a2dc`）在場上未滿五張時建立新 BattleCard，設定 owner／來源及 state2，再以 `insertToEmptyPositionOnField`（`0xa0a154`）填第一個位置空隙。Prototype98 在技能 exec 內直接呼叫此 helper，建卡與場地插入同步發生；後續光環與入場回呼才走最高優先的新召喚佇列，並不直接使用普通 `onGotoField`。最低優先的 summon-skill FIFO 不是延後建卡佇列。插入發生在目前行動卡前方時會調整行動索引。複製技能傳入的 Card 如何形成，不能僅由此 helper 推出。

`reviveCard`（`0xa0ada4`）尋找墓地中同一指標的 state3 卡，移除待執行入場技能並 `resetAttribute(true)`；手牌少於五張則回手牌，否則放牌庫前端。`reviveCardToDeck`（`0xa0afb0`）固定回牌庫前端。這兩個 helper 都沒有讓卡立即返回戰場。個別復活技能是否都呼叫這些 helper，仍需逐一綁定。

## 包內已確認：假死、天罡、魔軀、吞噬

Prototype338 對應 `PassiveSkillFakeDie`，不是空技能。建構時增加卡上的假死計數，trigger9 發生時扣剩餘次數；允許發動才執行。`exec`（`0xa03a90`）令正值 param1 為目標生命，否則取最大生命，接著呼叫 `receiveHeal(目標生命－目前生命)`。諸葛亮 Card10 的隱藏 1660 為 param1=200，表示要求回到 200 的治療差額；仍受 `receiveHeal` 的限制，不可改寫成固定加 200 或必然滿血。計數重設生命週期尚未完整追查。

Prototype340 的 param1 在初始化存入卡 `+0x1c`。`receiveDamageExecute`（`0x9dd38c`）首先檢查此數值，正值即回傳 0，不執行斬殺傷害。典韋隱藏 2779 的 param1=1 也能阻止此類斬殺／吞噬，不能套用其他天罡版本的 1000／2000。

豪氣 Prototype240 是 trigger11 被動。`checkCanBeMagic`（`0x9dd810`）在負值 mode 時檢查 240，除非呼叫者明確要求略過；230 另有獨立分支。吞噬呼叫 `checkCanBeMagic(nullptr,-1,96,param7==1)`，所以一般吞噬會被有效的豪氣攔下。這個呼叫鏈不代表所有傷害法術都被豪氣攔下。

吞噬 Prototype96 的 `ActiveSkillEat::exec`（`0x9f5d44`）先記錄目標**當前生命與當前攻擊**，再呼叫斬殺；只有目標結果為 state3／4 才增加自身屬性。以一開始為零的成功吞噬次數 `n`，每次加成為：

```text
factor = 1 + (p5 / 100) * n
gainHP = min(trunc_f32(factor * (p2 / 100) * target.currentHP), (p4 - 1) * self.HPBase)
gainAttack = min(trunc_f32(factor * (p2 / 100) * target.attack), (p4 - 1) * self.AttackBase)
```

`hpMaxChange` 同時增加最大及目前生命；`attackChange` 累加持續攻擊。此段機器碼是**單次增加上限**，沒有扣掉歷次成長。夜叉 51246 的 p4=99，貪狼 2246 的 p4=5，不可統一成 5。它與描述的「最大成長五倍」可能有語義／版本差異，重複吞噬的實戰核對仍必要。

## 包內已確認：破軍百分比與七步穿透

百分比 helper `beginReceiveMagicDamagePercent`（`0x9ddb90`）與 `receiveDamagePercent`（`0x9dd1b8`）使用相同基數：目標的天罡／魔軀 param1 為正時用該值，否則用**目標最大生命**。這是替換計算基數，再以 float32 算百分比並向零取整，不是傷害算完後取一個 cap。

破軍 1（332，Prototype60，參數 20／5／101／1／1／0）走 `ActiveSkillMultiDamageEx`（`0x9edd48`）的百分比直接傷害分支，呼叫 `receiveDamagePercent(20)`；再經 trigger20 修正及 `receiveDamage`。魔曹植隱藏魔軀 1003 的基數為 7000，因此此路徑先得到 `20% × 7000 = 1400`，與施術者生命及魔曹植實際最大生命無關。Prototype60 的 p5=0 才改走百分比法術檢查路徑。

忽視減傷 Prototype334 的建構函數（`0xa03068`）同時設定攻擊者 `+0x21`、`+0x22` 旗標。七步所用 `PassiveSkillReduceNormalDamageLimit::onTrigger`（`0x9fb1f4`）先讀攻擊者 `+0x22`；有旗標即清除發動資格，跳過其 `min(input,param1)`。Prototype95 的建構函數（`0x9f59a8`）亦設定相同旗標；其主動效果另外檢查對位含 200／203／206／207 才增加當回合攻擊，但忽視旗標自建構時已存在。因此**確實具有此 334／95／對應旗標的普攻可穿過該七步 cap**。具名技能仍須以隱藏技能或動態旗標路徑綁定，不能單靠文字「忽視減傷」概括所有傷害。

## 包內已確認：連閃的線性遞增與方向

魔曹植連閃 7032 為 Prototype68，參數 100／500／300／1／1／0。`ActiveSkillChainLighting::exec`（`0x9efee0`）先隨機選一個敵方種子，再呼叫 `chooseCardsMoreContinuousSideInFiled`（`0xa0e23c`）：分別取種子往位置增加、位置減少的連續鏈，選張數較多的方向，同長選位置增加方向。每條鏈包含種子一次，位置有空隙即停止；不會同時繞向種子兩側，也不會把其餘全場武將依序串入。

每個目標的基礎值 `B = trunc_f32(p2 + (p6/100) × 目前攻擊)`，以從零開始的命中索引 `i` 計算 `B + trunc_int32(p3 × i × B / 100)`。這裡是每跳增加固定的基礎比例。7032 的五跳要求傷害為 **500、2000、3500、5000、6500**，並非指數增長；p5=1 走神聖傷害 helper。實際承傷仍受該 helper 的修正。

## 包內已確認：破軍的冷卻門檻

破軍 332 的 p3=101 同時是冷卻控制編碼。Prototype60 的 101–199 分支在技能 turnCount 不大於 `p3−100` 時跳過。初始計數 99999 允許首次施放；技能條件檢查成功後歸零，每次該卡行動收尾增加一。因此 101 表示施放後空過下一次自身行動，再下一次才可施放。模型僅保存 `cooldown:1` 而未執行該欄位，或把 101 當成超過 100% 的機率，均無法重現此機制。其他冷卻控制編碼與被控制跳過行動的完整互動尚未列入。

## 包內已確認：神速直接特召與 UI 數值精度

神速所用 `ActiveSkillCdReduce::exec`（`0x9ee708`）先 `changePrepareTurns(-param2)`；目標等待降到零時立即呼叫 `specialSummonCard`（`0xa09fc4`）。該函數要求目標仍在手牌且場上未滿，直接填第一個位置空隙並觸發正常入場。這能在入場技能連鎖或行動中再帶入新卡，無須等待下一次普通入場階段；它針對被加速的該卡，不是普遍重掃所有就緒手牌。

HP 與 maxHP 的欄位是 **int32**，`getHP`／`getMaxHP` 以 `ldr w0` 讀取，`hpMaxChange` 以整數加法更新。固定值光環同樣直接傳整數增量。另一方面，`CardSprite::updateCardValues`（`0x7e0830`）讀取整數 HP 後，交給 `CLabelNumber::setNumber`（`0x7e9250`）；該 UI 函數的立即與動畫分支都把目標整數轉成 float32。故內部的 `1000001000` 可能顯示成 `1000001024`。觀測到這個尾數不能據此把戰鬥生命值整體改成浮點儲存；UI 顯示精度與個別技能公式的 float32 中間值須分開處理。

## 包內已確認：召喚模板的基礎數值生成

召喚不應再以戰中帶光環的面板數字作為模板基值。Prototype94 的 `ActiveSkillConjure`（`0x9f537c`）呼叫 `makeInfo(p2卡ID, 來源卡等級, p3星數, 0, 0, 0)`；Prototype98 則以隨機池選出的卡ID、來源等級及 p5 星數建立 Card。`makeInfo`（`0x9d2aa4`）把星數限制至該卡 maxstar；在這些 p6=0 的例子中不繼承祝福或造型。94 的 p4 雖有虎首4=60、舉薦5=70 等配置值，目前機器碼呼叫沒有把它作為召喚等級，而是繼承來源卡等級。

`Card::getAttackBase`／`getHPBase`（`0x9d2bb8`／`0x9d2dc0`）先把配置值向零取整，再作整數運算：

```text
ATBase = trunc(AT) + (來源等級 - 1) * trunc(APL)
HPBase = trunc(HP) + (來源等級 - 1) * trunc(HPL)
有效星數 = min(要求星數, maxstar)
技能列表 = Skills_有效星數
```

星數在此選技能列表，不另乘基礎攻防，也沒有額外 stage 倍率。BattleCard 建構函數會重新計算這些整數基值，再初始化目前攻擊／生命及最大生命。下列數值都**尚未加入光環**：

| 召喚卡 | 來源等級 | 有效星數 | 基礎攻擊 | 基礎生命 |
| --- | --- | --- | --- | --- |
| 虎豹騎216 | 200 | 3 | 1145 | 13487 |
| 典韋58 | 120 | 5 | 1300 | 11350 |
| 張郃4 | 120 | 5 | 2393 | 9300 |
| 夏侯霸107 | 120 | 4 | 2253 | 10570 |
| 青州兵220 | 120 | 3 | 482 | 5400 |
| 諸葛亮10 | 70 | 5 | 580 | 5880 |

虎豹騎觀測14487與典韋12350都正好是上述基值再加1000，不能把觀測數字當基值又加一次。是否每張實戰卡當時都只有該光環，仍應由各戰報核對。

新增讀取的原始 Google APK `assets/config/CardPool.xml` 有明確 `<Conjure type="11">`，依序列出 Card4／58／107／220；不是僅按名稱推測召從成員。原 bytes SHA-256 與正規化節點片段已收入同一證據檔，未把大型 APK 加入 Git。Prototype98 的 p2>9 分支直接使用該池，p3／p4 不再套一般陣營與稀有度篩選。

Prototype94 的 p5 另為打包容量：十位數為同來源、同CardID召喚物數量上限，個位數為單次數量。虎首4的42表示每次至多2、同來源至多4；實際新建數量再受場上五張容量限制。舉薦5的41則每次至多1、同來源至多4。

## 模型採用與尚未覆蓋

引擎可直接依上述證據建立單方內部回合、階段機、微步優先佇列、每卡行動、等待與出場、復活目的地、百分比基數及吞噬 gate。每項記錄仍須攜帶 `packaged_not_live` 版本範圍。

尚未完成的部分包括現行熱更新／伺服器一致性、畫面回合映射、模式 maxTurn、全部普攻／法術／神聖修正與城池轉移順序、同優先值的任意長度排序、所有技能觸發篩選與複製屬性繼承。未知技能不得靜默略過。此文件本身沒有聲稱已完成整個遊戲或已校準的勝率模型。
