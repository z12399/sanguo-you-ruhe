# Prototype40：暴擊／無劍的完整選定域已接受規格

本文件是正式發布時使用的locator／時點衍生稿；原生案例、原014／023與完整peer的來源時期不重標。相關來源JSON中的`outputs/`是當時本機歷史locator，公開映射與機器規格保留其原hash；新clone不因此自帶外部ELF、native大trace或可讀取本機歷史。原失敗沒有完整trace／terminal的缺口仍維持下文說明。

日期：2026-11-01（Asia/Taipei）。本族已經獨立逐條通過兩manifest各71列與12criteria完整語義審核；本份是依真正peer建立的accepted metadata衍生，不是回改原014。本次從immutable-v6只增加40，完整選定族成7／125；查詢依兩份精確manifest綁249／252個已接受SkillID，其他118族不繼承。全遊戲A–H、實服Verified、29項正式Unknown和其他124族不因此升格。

本份說明綁原Google 0.43.3客戶端ELF `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`。原包manifest `dabf62ab…b149`與更新快取候選manifest `ab00122a…bfaf`各71列；精確完整雜湊、原XML節點路徑、全部attributes、ordered children及Card／Skin／裝備typed引用都在[來源全集](../evidence/native-prototype40-selected-source-20261101.json)。兩版71列的attributes及children逐值相同，來源節點位置仍各自保存。第三版、同名或同Prototype的新SkillID不能自動繼承本接受域。

## 先讀結論

40族在普通行動輪到這個原技能時，依機率／counter、真正對位敵卡、能否攻擊及將緣依序判斷；成功後增加**自己的一回合暫時攻擊分量**。它沒有直接發出一次傷害，也沒有自己設定穿盾／真傷旗標。後續原普通攻擊讀當前總AT，才進物理傷害接收流程。

王越65的無劍2894–2898確屬40，第一參數101並非101%機率：初始counter99999可用，成功後歸0，counter必須嚴格大於1才再成功。王越同卡另有2826／334，其建構器設定忽略旗標；不能把334的效果歸給無劍。本批不是王越積分或全遊戲強度評級。

## 來源、建構與真正caller

`ActiveSkillCritical`建構器 `0x9e9808/84B`設定priority100、counter99999、`isMagicSkill=false`。Proto小於200使它屬原生active類別；這與UI文字稱「被動」及物件raw enable位是不同概念。選定71列的Summon、ConditionStar全部空，沒有選定入場技或星數乘數分支。

`BattleCard::execBattlePhaseSkill`完整來源 `0x9dbe8c`會依原技能向量逐項檢查active／非Summon及控制狀態，再虛擬呼叫40；本批真正呼叫的return LR是`0x9dbf90`。觀察hook只讀參數／getter與事後值；未手寫技能iterator、counter、flags、技能向量或效果結果。原卡本來的全部技能保留。

正常dispatcher先處理場上通用`+a4`限制，40不會獲得77的例外；非magic分流再檢NoPassive8及raw `+b1`。raw `+b1`在此只按原分支解釋，不臆造UI名稱。NoMagic4／15只擋magic分流，不因此阻止40。這些是「進不進exec」的條件；已進exec後，不能攻擊又是下一層判斷。

## exec的精確順序

1. 檢查有效owner/config及至少兩個ordered參數。
2. `p1<=100`讀一個原始RNG byte，帶符號比較`r<=p1`才繼續。100也消耗byte。原`getRandomValue(100,1)`忽略這兩個range參數並取原tape，不額外加1。
3. 本選定域唯一大於100的p1是101：直接比較counter與`101-100=1`，必須`counter>1`；不讀RNG。完整方法另有200／300區間，但兩份選定定義沒有這些值，本份不替那些區間接受規格。
4. 向真正敵方field查owner目前position的對位卡；沒有對位直接返回。因此40不會在只打牆時任意提高本次AT。機率成功但沒有對位時仍已耗byte，counter尚不歸0。
5. 呼叫owner `isCardCanAttack`：正值Stun5、NoAttack3或NoAttack14使它失敗，失敗不增加AT、不重設counter。
6. 呼叫共用`checkSkillCondition`。成功才把本技能counter歸0，之後讀當時總AT並增加暫時AT。空Condition也經這個成功helper。

條件字串的本族域只有空、a23、a100及d2／d3／d4／d5。a是指定CardID，不是名字；d是同勢力人數。它們用共用原field helpers，包含自己、依候選目前勢力及Proto500補充勢力判斷，不把描述字面當作單純base faction計數。本批真正執行a100有／無見證、d2人數足／不足；其他本族literal沿已取完整來源的相同ID／count比較縮約。共用witness／萬用條件的更細規格仍引用原[完整機制來源](../evidence/native-mechanics-complete-0433-20261031.json)，沒有把本批稱成所有條件的新增執行矩陣。40本體沒有讀ConditionStar累加值來乘效果。

## 數值：當前AT、float32與順序

實際指令序列在`0x9e9a80..9e9ab4`：

```text
A = signed32(getAttack())     # permanent + temporary 的當前結果
a = SCVTF_to_float32(A)
p = SCVTF_to_float32(p2)
ratio = FDIV_float32(p, 100.0f)
bonus = FCVTZS_signed32(FMUL_float32(ratio, a))
original_addAttackBonusOneTurn(bonus)
```

`addAttackBonusOneTurn 0x9de918`用ADDW累加temporary；再以signed32總AT判斷，負總和會令temporary變成`-permanent`而總AT歸0。這是原指令規格，不以無界整數／十進位精確乘法替換。selected p2有25個正整數literal，完整方法沒有按SkillID、名稱或p2某個值改走另一效果的分支；全部71列沿同一算子縮約。原始signed32溢位語義保存，但本批沒有新跑任意INT_MIN／INT_MAX極端fixture。

本批真正caller數值見證：

| 條件 | 原生結果與意義 |
| --- | --- |
| Card4 L70、當前AT1493，先146的50%再150的100% | 746後再2239，總AT4478 |
| 相同兩個技能反序 | 1493後再1493，總AT4479；同priority不能假設可交換 |
| 原`attackChange`人工準備後，原getter實讀AT3355445，再2516的500% | bonus16777224，精確有理數乘積16777225不是原碼答案 |

最後一列明示為**原生API人工準備state→原普通caller**，不是L70自然養成、不是已持有實卡或玩家裝備合法性。讀到的數字是內部signed AT／getter；與卡面int→float32→int顯示投影及server積分公式分開。新兩版原始capture均保存真正entry、bonus輸入與事後值。

## 持續、重入場、複製與互動

原普通流程在自己的phase2先`removeOnceSkills`，再呼叫`clearCardState`：`0x9dc3c0`清temporary。之後`0x9dbd2c`增加技能counter。這不是全場UI回合邊界的泛稱，也不是`onAttackPhaseOver 0x9dc194`。`resetAttribute 0x9deda4`亦清temporary、移除狀態／附加來源、重設技能及iterator；同一instance經原dieCard／reviveCard回歸可再觀察counter99999。

暴擊增量本身不是一個可通用驅散回滾的狀態物件；不能由「移除技能」推定已加的temporary立即扣回。NoPassive8真正正值窗口阻止普通dispatcher，NoMagic4真正正值窗口不阻止40；NoAttack3的窗口可進40但在`isCardCanAttack`返回。Stun5、NoAttack14、raw+b1沿相同完整caller來源判定，沒有為每個通用分支重複建立全遊戲笛卡兒積。

40的magic=false使真正Proto65的magic selector排除它，不捏造65複製40正例。真正Proto100則可依來源模板原生重建、新owner及新技能；不宣稱整個Card14都原封繼承。

### 必須保留的100槽位更正

本次真正Card64原技能2868的params是`[100,1,1]`、**缺第4參數**。BattleCard `+54=Inscription`、`+58=Rune`、`+5c=Skin`；此路徑原ctor參數保留Ins與Skin、W5=0清Rune。原作者曾把槽位寫錯為clearIns／retainRune，舊source／plan／readiness原文全保留，由[source007](../evidence/native-prototype40-copy100-slot-correction-20261101.json)明示supersede。不能外推所有Prototype100的其他p4分支。

因此原Rune2516 fixture其實是正確**負例**：新owner沒有40，不能期待40命中。原錯oracle使首批停止，該失敗沒有改成成功。另新建Ins2516正例，對位Card13只透過真正level1→6 producer取得HP1548／AT292；level連帶改AT亦完整列入輸入diff，不寫HP。原技能先打1500後，本次clone40 entry讀到對位HP48，實際bonus5；step64原phase2清temporary，step78才由原dieCard觀察到clone HP−289。死亡不是另一個清零的假見證。

新觀察器在20個resume主格中讀到59次reset enter／return與27次dieCard；D1及40 deleting D0動態入口都是0次。其完整原函數及真mangled D0符號已列來源，**沒有把hook存在或靜態析構路徑當成已執行析構**。若未到清理前已死亡／reset／析構／終局，oracle依真正已讀證據分層，不硬要求每例都出同一phase2 hook。

接收端206格擋、207上限與334忽略旗標引用既有已接受共用物理流程。40只決定後續攻擊讀到的AT，本批不為了增加格數重跑已通物理矩陣，也不宣稱所有傷害類型／反彈均已由40接受。

## 新結果、原失敗與預算

[34格矩陣](../evidence/native-prototype40-saved-case-matrix-20261101.json)分開保存worker003與worker011兩時期：原包先通14個主格＋1次完整結果CP；resume不重它們，只補原包3主格及快取17主格＋1CP。原包／快取各17個合格案例。兩CP比較整份terminal、events、逐步trace及所有明示介入結果，不只比較勝負。

| 單位 | 數量 | 範圍 |
| --- | ---: | --- |
| 合格主紀錄 | 34 | 17 case × 2 manifests |
| 額外完整結果CP終局 | 2 | 每版一組 |
| 原錯oracle失敗主attempt | 1 | 保留原輸入／events／receipt，不能改稱通過 |
| 主attempt合計 | 35 | 34合格＋1失敗 |
| 原生終局執行合計 | 37 | 35主attempt＋2CP；失敗那次原碼已到終局，但原terminal未落檔 |

原失敗檔只保存events與native receipt，**缺完整trace及terminal**。原requested1500／targetHP1108只能證實存活前置不合，舊檔沒有die hook，不能補寫當時直接觀察死亡。新Rune負例的完整重驗是新時期來源，並未回填原檔。resume全部20主格及其CP先保存完整native result再驗oracle；若oracle失敗亦不會先丟棄原碼結果。兩個未執行的008／010準備版本、host QA失敗及舊precondition反例均保留，不冒新native次數。

實際所有合格主格共有178次40 exec entry／110次add；兩版各89／55。真動態見到的8個SkillID是146、150、441、763、2516、2754、2759、2898；**不是聲稱71個ID各跑過一場**。71／71覆蓋來自原配置逐列綁定＋完整原碼無ID分支＋必要參數／條件／生命周期差分的組合，獨立審者已按全部12criteria判定此精確選定域完整，而不是只按71列計數。

原首批壁鐘45.938秒並因錯oracle失敗；resume107.391秒完成。這不當成效能平均或單場延遲。原8表loader每call上限100,000,000指令；普通初始化／step／明示API沿原Oracle每call2,000,000。整case的180秒deadline從初始化後的loop開始，另有microstep上限；不是所有配置載入的總牆鐘硬上限。精確原prereg及[預算更正005](../evidence/native-prototype40-instruction-budget-policy-20261101.json)一起使用，未改frozen core來通過測試。

## 獨立驗收與未宣稱範圍

[已接受機器規格](../models/prototype40-readable-spec-0433-v1.json)列版本／建構／trigger／condition／target／numeric／duration／interaction／RNG／native差分／完整對局CP／獨立審核12條。真正full-selected peer已逐條接受；原source、readiness及其他族peer沒有被冒充成本次完整審核。[原014全文bytes](../evidence/native-prototype40-candidate-readable-20261101.txt)完整保存；舊false／pending只屬原時期，沒有新native重跑。

人工Ins／Rune槽與status attach、原API die／revive、attackChange邊界都是分層實驗，不等於玩家能合法取得／裝備。非空initial extra producer的既有blocked不因本批後來正常life-cycle API而解除。其他Proto100 p4分支、未選定40的p1>=200、所有跨族交互、server score、全模式合法性及實服逐事件仍不在本份接受域。附身仍沒有精確來源，不拿40或其他相似技能代替。

## 兩版完整原始ID／參數表

下表只投影便於閱讀的Name／兩參數／Condition；不改原schema、不省原attributes／children。全部Summon及ConditionStar空。詳細來源和typed卡／造型／裝備引用以來源全集為準。

| SkillID | 原Name | p1 | p2 | Condition |
| ---: | --- | ---: | ---: | --- |
| 146 | 暴击1 | 40 | 50 | 空 |
| 147 | 暴击2 | 40 | 60 | 空 |
| 148 | 暴击3 | 40 | 70 | 空 |
| 149 | 暴击4 | 40 | 80 | 空 |
| 150 | 暴击5 | 40 | 100 | 空 |
| 327 | 无双1 | 50 | 80 | 空 |
| 328 | 无双2 | 55 | 90 | 空 |
| 329 | 无双3 | 60 | 100 | 空 |
| 330 | 无双4 | 65 | 110 | 空 |
| 331 | 无双5 | 75 | 125 | 空 |
| 441 | 残忍1 | 100 | 50 | a100 |
| 442 | 残忍2 | 100 | 60 | a100 |
| 443 | 残忍3 | 100 | 70 | a100 |
| 444 | 残忍4 | 100 | 80 | a100 |
| 763 | 无双 | 100 | 100 | 空 |
| 834 | 狂暴 | 100 | 100 | a23 |
| 1011 | 鬼神 | 25 | 400 | 空 |
| 1212 | 狂斧1 | 20 | 120 | 空 |
| 1213 | 狂斧2 | 20 | 140 | 空 |
| 1214 | 狂斧3 | 20 | 160 | 空 |
| 1215 | 狂斧4 | 20 | 180 | 空 |
| 1686 |  | 5 | 30 | 空 |
| 1687 |  | 6 | 30 | 空 |
| 1688 |  | 7 | 30 | 空 |
| 1689 |  | 8 | 30 | 空 |
| 1690 |  | 10 | 30 | 空 |
| 2175 | 暴击1 | 40 | 15 | 空 |
| 2176 | 暴击2 | 40 | 30 | 空 |
| 2177 | 暴击3 | 40 | 45 | 空 |
| 2178 | 暴击4 | 40 | 70 | 空 |
| 2179 | 暴击5 | 40 | 100 | 空 |
| 2300 | 极武# | 80 | 125 | 空 |
| 2516 | 修罗 | 100 | 500 | 空 |
| 2549 | 鬼神 | 30 | 150 | 空 |
| 2754 | 强袭1 | 100 | 30 | d2 |
| 2755 | 强袭2 | 100 | 35 | d2 |
| 2756 | 强袭3 | 100 | 40 | d2 |
| 2757 | 强袭4 | 100 | 45 | d2 |
| 2758 | 强袭5 | 100 | 50 | d2 |
| 2759 |  | 100 | 30 | d5 |
| 2760 |  | 100 | 35 | d5 |
| 2761 |  | 100 | 40 | d4 |
| 2762 |  | 100 | 45 | d4 |
| 2763 |  | 100 | 50 | d3 |
| 2892 |  | 25 | 100 | 空 |
| 2893 |  | 40 | 100 | 空 |
| 2894 | 无剑1 | 101 | 50 | 空 |
| 2895 | 无剑2 | 101 | 65 | 空 |
| 2896 | 无剑3 | 101 | 80 | 空 |
| 2897 | 无剑4 | 101 | 95 | 空 |
| 2898 | 无剑5 | 101 | 110 | 空 |
| 3627 |  | 70 | 10 | 空 |
| 3628 |  | 70 | 20 | 空 |
| 3629 |  | 70 | 30 | 空 |
| 3630 |  | 70 | 40 | 空 |
| 3631 |  | 70 | 50 | 空 |
| 3771 | 鬼刃1 | 50 | 70 | 空 |
| 3772 | 鬼刃2 | 60 | 80 | 空 |
| 3773 | 鬼刃3 | 70 | 90 | 空 |
| 3774 | 鬼刃4 | 80 | 100 | 空 |
| 3775 | 鬼刃5 | 90 | 110 | 空 |
| 3936 |  | 100 | 10 | 空 |
| 3937 |  | 100 | 15 | 空 |
| 3938 |  | 100 | 20 | 空 |
| 3939 |  | 100 | 25 | 空 |
| 3940 |  | 100 | 30 | 空 |
| 3996 |  | 100 | 30 | 空 |
| 3997 |  | 100 | 40 | 空 |
| 3998 |  | 100 | 50 | 空 |
| 3999 |  | 100 | 60 | 空 |
| 4000 |  | 100 | 80 | 空 |
