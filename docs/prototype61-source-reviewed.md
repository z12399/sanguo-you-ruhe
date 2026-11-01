> 目前採用邊界：完整選定來源算法已經獨立語義審核；已有原生觀測只精確重用原範圍。完整族仍未接受，C維持11／125，不把來源已決但未動態逐例觀察的分支叫未知算法，也不因此新增native矩陣。原稿及失敗版本完整保留。

# P61 完整選定來源規格候選

Google國際 Android AArch64、原庫31ee、原包0.43.3/102及0.43.3.18快取候選分開。這是source-only人讀稿，完整C61尚未接受，C維持11／125；0新VM／ELF／native／帳號動作。

P61是多目標治療。它先抽原signed-byte gate，再選未滿血友軍，再檢查Condition；不是固定每人治療同一基數，也不是生命上限成長。

## 原定義與版本

runtime81、packaged79，全部6參數、p3=100、ConditionStar空。快取多2296/6627；共用2288的p5由原包30000改為快取50000。完整10欄enriched與所有原XML attributes/children/source及record hashes分別保存在 [runtime](../evidence/health-source-specifications-20261102/original-source-payloads-02.json#/payloads/22) 與 [packaged](../evidence/health-source-specifications-20261102/original-source-payloads-02.json#/payloads/21)。

p1是flat量或MaxHP百分比；p2是受者Count；p3是gate；p4零/非零選兩條公式；p5只用在MaxHP百分比分支；p6只用在flat＋施術者AT分支。4個原Summon ID為767/768/1423/2252。

| SkillID | 名稱原文 | runtime p1..p6 | packaged p1..p6 | Condition | Summon |
| --- | --- | --- | --- | --- | --- |
| 202 | 五虎1 | 15,5,100,1,20000,0 | 15,5,100,1,20000,0 | a11,a12,a13,a14 | 0 |
| 203 | 五虎2 | 17,5,100,1,20000,0 | 17,5,100,1,20000,0 | a11,a12,a13,a14 | 0 |
| 204 | 五虎3 | 19,5,100,1,20000,0 | 19,5,100,1,20000,0 | a11,a12,a13,a14 | 0 |
| 205 | 五虎4 | 22,5,100,1,20000,0 | 22,5,100,1,20000,0 | a11,a12,a13,a14 | 0 |
| 206 | 五虎5 | 25,5,100,1,20000,0 | 25,5,100,1,20000,0 | a11,a12,a13,a14 | 0 |
| 352 | 青囊1 | 12,3,100,1,20000,0 | 12,3,100,1,20000,0 | 空 | 0 |
| 353 | 青囊2 | 14,3,100,1,20000,0 | 14,3,100,1,20000,0 | 空 | 0 |
| 354 | 青囊3 | 16,3,100,1,20000,0 | 16,3,100,1,20000,0 | 空 | 0 |
| 355 | 青囊4 | 18,3,100,1,20000,0 | 18,3,100,1,20000,0 | 空 | 0 |
| 356 | 青囊5 | 21,3,100,1,20000,0 | 21,3,100,1,20000,0 | 空 | 0 |
| 424 | 安恤1 | 16,2,100,1,20000,0 | 16,2,100,1,20000,0 | a17 | 0 |
| 425 | 安恤2 | 18,2,100,1,20000,0 | 18,2,100,1,20000,0 | a17 | 0 |
| 426 | 安恤3 | 20,2,100,1,20000,0 | 20,2,100,1,20000,0 | a17 | 0 |
| 427 | 安恤4 | 22,2,100,1,20000,0 | 22,2,100,1,20000,0 | a17 | 0 |
| 622 | 推拿1 | 150,3,100,0,20000,6 | 150,3,100,0,20000,6 | 空 | 0 |
| 623 | 推拿2 | 300,3,100,0,20000,6 | 300,3,100,0,20000,6 | 空 | 0 |
| 624 | 推拿3 | 450,3,100,0,20000,6 | 450,3,100,0,20000,6 | 空 | 0 |
| 625 | 推拿4 | 600,3,100,0,20000,6 | 600,3,100,0,20000,6 | 空 | 0 |
| 626 | 推拿5 | 750,3,100,0,20000,6 | 750,3,100,0,20000,6 | 空 | 0 |
| 630 | 淑慎1 | 8,5,100,1,20000,0 | 8,5,100,1,20000,0 | a9 | 0 |
| 631 | 淑慎2 | 10,5,100,1,20000,0 | 10,5,100,1,20000,0 | a9 | 0 |
| 632 | 淑慎3 | 12,5,100,1,20000,0 | 12,5,100,1,20000,0 | a9 | 0 |
| 767 | 资助1 | 15,5,100,1,20000,0 | 15,5,100,1,20000,0 | 空 | 1 |
| 768 | 资助2 | 20,5,100,1,20000,0 | 20,5,100,1,20000,0 | 空 | 1 |
| 1070 | 木兆1 | 6,5,100,1,10000,0 | 6,5,100,1,10000,0 | 空 | 0 |
| 1071 | 木兆2 | 7,5,100,1,10000,0 | 7,5,100,1,10000,0 | 空 | 0 |
| 1072 | 木兆3 | 8,5,100,1,10000,0 | 8,5,100,1,10000,0 | 空 | 0 |
| 1073 | 木兆4 | 9,5,100,1,10000,0 | 9,5,100,1,10000,0 | 空 | 0 |
| 1087 | 推拿 | 1000,3,100,0,20000,0 | 1000,3,100,0,20000,0 | 空 | 0 |
| 1103 | 魔息 | 10,5,100,1,20000,0 | 10,5,100,1,20000,0 | 空 | 0 |
| 1114 | 天韵1 | 20,2,100,1,25000,0 | 20,2,100,1,25000,0 | 空 | 0 |
| 1115 | 天韵2 | 23,2,100,1,25000,0 | 23,2,100,1,25000,0 | 空 | 0 |
| 1116 | 天韵3 | 26,2,100,1,25000,0 | 26,2,100,1,25000,0 | 空 | 0 |
| 1117 | 天韵4 | 29,2,100,1,25000,0 | 29,2,100,1,25000,0 | 空 | 0 |
| 1118 | 天韵5 | 33,2,100,1,25000,0 | 33,2,100,1,25000,0 | 空 | 0 |
| 1167 | 群疗 | 2000,5,100,0,10000,0 | 2000,5,100,0,10000,0 | 空 | 0 |
| 1261 | 礼让1 | 12,1,100,1,10000,0 | 12,1,100,1,10000,0 | 空 | 0 |
| 1262 | 礼让2 | 14,1,100,1,10000,0 | 14,1,100,1,10000,0 | 空 | 0 |
| 1263 | 礼让3 | 16,1,100,1,10000,0 | 16,1,100,1,10000,0 | 空 | 0 |
| 1264 | 礼让4 | 18,1,100,1,10000,0 | 18,1,100,1,10000,0 | 空 | 0 |
| 1423 | 回天 | 50,5,100,1,20000,0 | 50,5,100,1,20000,0 | 空 | 1 |
| 1746 | 同心1 | 800,3,100,0,15000,50 | 800,3,100,0,15000,50 | a39 | 0 |
| 1747 | 同心2 | 1000,3,100,0,15000,50 | 1000,3,100,0,15000,50 | a39 | 0 |
| 1748 | 同心3 | 1200,3,100,0,15000,50 | 1200,3,100,0,15000,50 | a39 | 0 |
| 1749 | 同心4 | 1400,3,100,0,15000,50 | 1400,3,100,0,15000,50 | a39 | 0 |
| 1750 | 同心5 | 1600,3,100,0,15000,50 | 1600,3,100,0,15000,50 | a39 | 0 |
| 2050 | 推拿1 | 150,3,100,0,10000,8 | 150,3,100,0,10000,8 | 空 | 0 |
| 2051 | 推拿2 | 300,3,100,0,10000,8 | 300,3,100,0,10000,8 | 空 | 0 |
| 2052 | 推拿3 | 450,3,100,0,10000,8 | 450,3,100,0,10000,8 | 空 | 0 |
| 2053 | 推拿4 | 600,3,100,0,10000,8 | 600,3,100,0,10000,8 | 空 | 0 |
| 2054 | 推拿5 | 750,3,100,0,10000,8 | 750,3,100,0,10000,8 | 空 | 0 |
| 2252 | 神农! | 50,5,100,1,30000,0 | 50,5,100,1,30000,0 | 空 | 1 |
| 2288 | 星祈# | 20,5,100,1,50000,0 | 20,5,100,1,30000,0 | 空 | 0 |
| 2296 | 月祈* | 30,5,100,1,200000,0 | 該版不存在 | 空 | 0 |
| 2531 | 群疗 | 40,5,100,1,20000,0 | 40,5,100,1,20000,0 | 空 | 0 |
| 3466 | 空名 | 5,5,100,1,50000,0 | 5,5,100,1,50000,0 | 空 | 0 |
| 3467 | 空名 | 10,5,100,1,100000,0 | 10,5,100,1,100000,0 | 空 | 0 |
| 3468 | 空名 | 15,5,100,1,200000,0 | 15,5,100,1,200000,0 | 空 | 0 |
| 3469 | 空名 | 20,5,100,1,300000,0 | 20,5,100,1,300000,0 | 空 | 0 |
| 3470 | 空名 | 25,5,100,1,500000,0 | 25,5,100,1,500000,0 | 空 | 0 |
| 3821 | 空名 | 8,3,100,1,20000,0 | 8,3,100,1,20000,0 | 空 | 0 |
| 3822 | 空名 | 11,3,100,1,20000,0 | 11,3,100,1,20000,0 | 空 | 0 |
| 3823 | 空名 | 14,3,100,1,20000,0 | 14,3,100,1,20000,0 | 空 | 0 |
| 3824 | 空名 | 17,3,100,1,20000,0 | 17,3,100,1,20000,0 | 空 | 0 |
| 3825 | 空名 | 20,3,100,1,20000,0 | 20,3,100,1,20000,0 | 空 | 0 |
| 4011 | 空名 | 10,5,100,1,20000,0 | 10,5,100,1,20000,0 | 空 | 0 |
| 4012 | 空名 | 15,5,100,1,40000,0 | 15,5,100,1,40000,0 | 空 | 0 |
| 4013 | 空名 | 20,5,100,1,60000,0 | 20,5,100,1,60000,0 | 空 | 0 |
| 4014 | 空名 | 25,5,100,1,80000,0 | 25,5,100,1,80000,0 | 空 | 0 |
| 4015 | 空名 | 30,5,100,1,100000,0 | 30,5,100,1,100000,0 | 空 | 0 |
| 4056 | 温良1 | 10,5,100,1,40000,0 | 10,5,100,1,40000,0 | 空 | 0 |
| 4057 | 温良2 | 15,5,100,1,50000,0 | 15,5,100,1,50000,0 | 空 | 0 |
| 4058 | 温良3 | 20,5,100,1,60000,0 | 20,5,100,1,60000,0 | 空 | 0 |
| 4059 | 温良4 | 25,5,100,1,80000,0 | 25,5,100,1,80000,0 | 空 | 0 |
| 4060 | 温良5 | 30,5,100,1,100000,0 | 30,5,100,1,100000,0 | 空 | 0 |
| 4086 | 潜渊1 | 2000,5,100,0,20000,0 | 2000,5,100,0,20000,0 | 空 | 0 |
| 4087 | 潜渊2 | 4000,5,100,0,20000,0 | 4000,5,100,0,20000,0 | 空 | 0 |
| 4088 | 潜渊3 | 6000,5,100,0,20000,0 | 6000,5,100,0,20000,0 | 空 | 0 |
| 4089 | 潜渊4 | 8000,5,100,0,20000,0 | 8000,5,100,0,20000,0 | 空 | 0 |
| 4090 | 潜渊5 | 10000,5,100,0,20000,0 | 10000,5,100,0,20000,0 | 空 | 0 |
| 6627 | 济世+ | 40,5,100,1,1000000,0 | 該版不存在 | 空 | 0 |

## 可照來源重建的演算法

### C61.01 原始域

原包79、快取81，均六個signed32參數、p3=100、ConditionStar空；4個Summon為767/768/1423/2252。角色名/描述文字只作原文，語義由完整函式而來。

來源PC：`9ee324..334`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.02 建構/ABI

C1設Prototype61與owner、magic byte+14=1、Summon等flags初值0、params空、ConditionStars0、latch+28=0。Config/參數綁定由原factory；本批無新C1/exec通過或全族接受。D0釋放param allocation與this；不能讀free後物件。

來源PC：`9ee29c..9ee2e8；a072c8..a072f0`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.03 普通主動

普通phase先經stun(+130)跳過phase，再逐原skill iterator取active且非Summon；owner+a4>=1只放行Prototype77，故61略過。magic61受NoMagic(+128)與NoMagic2(+180)正值阻擋；NoPassive(+148)那條是非magic分支，不能直接拿來封61。原priority/iterator決定caller，非每UI回合固定一次。

來源PC：`9dbc28..44；9dbedc..9dbf90`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.04 Summon入口

原onGotoField另遍歷ActiveSkill且Summon byte+15非零入queue；execTurn依passive/damageTemp/moving優先序後處理Summon，LR9d7500呼exec。該路由不經普通phase NoMagic gate，exec本身亦無NoMagic檢查；不能混同initial-extra的onStayFieldWithoutSummonSkill，也不能把Summon當作召喚卡牌。

來源PC：`9de02c..9de08c；9d74b4..9d7500`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.05 exec前置與順序

exec先config非NULL、owner非NULL、param vector至少6；沒有直接owner state2 guard。先p3 gate，再HpNotFull選目標；空清單便返回、不查Condition。非空後才查commonCondition，失敗釋放暫存清單且無治療。 非空且Condition成功後才先呼playSkillNameEffect，再走原Effect事件；所有selected Effect原值空，原Config沒有正Effect時使用26。這些呼叫在逐受者治療前，不能把effect入口當實療。

來源PC：`9ee310..444；9ee5a8..5ec`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.06 真RNG

BattleLogic.getRandomValue(100,1)忽略max/min，直接尾呼BattleRandInfo signed byte。非空tape按position取byte、到尾回0再取、position+1；空tape回0。所有selected p3=100仍拒101..127，負byte可通；每次gate含空目標都耗一byte（空tape除外），不得稱100%或實服均勻概率。

來源PC：`9ee360..388；9d8ae4..e8；a52158..194`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.07 未選counter域

完整函式含101..199依counter>p3-100、200..299先必要時counter-=99998再比較、>=300含latch+28。這些是可讀來源分支，兩版79/81全p3=100不觸及；不為此任造Config/新增native。 PrototypeSkill.reset只寫counter=99999，clearTurnCount只寫counter=0；二者不清skill+28。該未選latch不能假稱普通reset必清。

來源PC：`9ee38c..420`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.08 受者集合

chooseCardsHpNotFull(p2,NULL)讀同BattlePlayer場上非NULL/state2/currentHP<maxHP，排除僅等於第二pointer參數者；NULL不排除caster。只篩當下HP未滿，不按受傷比例/最低HP排序；手牌/牌庫/墓地不選。

來源PC：`9ee424..438；a0e078..0e0`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.09 抽樣/次序

HpNotFull即使候選<=Count亦呼chooseCards。每選一人讀原signed byte，以C signed餘數R%N取位置，與最後候選交換縮減；結果依position插入；同position的新入選者排在既有同位者之後，保抽樣插入先後，不保原field順序。負非整除餘數可形成vector前方地址，原碼無abs/floorMod；live合法tape域Unknown，不能在模型偷修。Count<=0/無候選回空、不抽selector byte。

來源PC：`a0e0fc..118；a0cccc..cf4；a0cd00..cdcc`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.10 Condition

64/62空Condition與各17非空列完整保留：a11,a12,a13,a14；a39；a17；a9。使用原有序common helper/shared見證set及P502 fallback/early規則；ConditionStar全空且P61沒有任何星數乘法，helper累積星數不變成heal倍率。Condition在selector RNG後，失敗不退還RNG。

來源PC：`9ee440..448；9e45c8..4608`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.11 比例MaxHP分支

p4非零：對每個非NULL已選受者，在迴圈讀該受者當時getMaxHP；v=F32(F32(F32(p1)/F32(100))*F32(targetMaxHP))；q=signed_min(p5,FCVTZS_W32(v))；再receiveHeal(q)。p6不讀，cap在轉整數後，不是先cap浮點/取casterHPBase。

來源PC：`9ee520..564`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.12 Flat＋施術者AT分支

p4=0：每個非NULL受者各重新讀caster.getAttack()（W32 storedAT+temporaryAT），r=F32(F32(p6)/F32(100))；m=F32(r*F32(casterTotalAT))；v=F32(m+F32(p1))；q=FCVTZS_W32(v)再receiveHeal。FADD在截斷前；p5在此支完全不讀，不得任套10000等cap。不是受者AT、AttackBase或整次exec鎖一次AT。

來源PC：`9ee568..5a4；9db25c..9db268`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.13 實療/重傷

receiveHeal是void：q<0或currentHP>=maxHP立即回。否則W=受者Wound(+138)->+8，無狀態視0；r=max_signed(0,FCVTZS(F32(F32(W32(100-W))/100)*F32(q)))；Hnew=min_signed(W32(H+r),maxHP)。只寫currentHP，不寫max/base，不作receiveDamage/反擊/魔法抗性派發；W0不是實療量。

來源PC：`9dd3a8..40c；9dd3bc..408`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.14 截斷與域

SCVTF/FDIV/FMUL/FADD/FCVTZS分開且binary32逐步；W32加法不是Python大整數，cap/最終min均signed。兩版selected MaxHP百分比5..50%、AT係數0/6/8/50與flat<=10000，使正常signed正MaxHP/AT的P61請求轉換在signed32內；任意FPCR/非有限/Wound極值/異常W32域不由此升格，無新增native數值結果。

來源PC：`9ee534..55c；9ee578..59c；9dd3e0..408`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.15 效期/疊加/重設

此族不建立buff/到期物件，實際治療是當前HP立即變更，之後可再受傷或被其他heal改寫；不是HP上限成長。順序不同會因受者變滿、selector集合/RNG與當時casterAT改變。resetAttribute(true)先從Base直寫current/AT，false略過該兩項Base直寫；兩路均重設maxHP/temporaryAT/技能counter等，且兩路共用尾段：Card+20 bossflag非零、LogicBossHP小於當時current時，仍把current夾到LogicBossHP；不能說治療跨死亡/復活/複製永久留存。

來源PC：`9dd408；9dedb8..9dee40`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

### C61.16 抗性與跨效果

原P61 exec與receiveHeal未呼checkCanBeMagic、enemy抵抗或反彈；施術者普通phase的magic阻斷與受者Wound減療不同。選好後只跳NULL，不逐受者重做state2/未滿檢查（receiveHeal自行查未滿）；不由此推論死亡復活效果。P43增max/current/base不變會改P61 p4基數及eligible；P250是另個FIFO/分攤caller，不合併。

來源PC：`9ee4f0..5a4`。完整body與SHA見 [source-index](../evidence/health-source-specifications-20261102/original-source-payloads-03.json#/payloads/20)。

## 338持有與14焦點

逐槽回查原338固定profile：46個持有實例、35個CardID、16個不同P61 SkillID／46出生槽，與111族覆蓋表一致。以下為原出生實例，沒有借未持有或短期可取得卡；新升星／裝備及實服合法性不由此接受。

| 實例 | CardID | 等級／星 | P61 SkillID |
| --- | --- | --- | --- |
| card4 | 15 | 60／5 | 206 |
| card11 | 204 | 60／3 | 632 |
| card16 | 253 | 1／2 | 768 |
| card32 | 124 | 70／4 | 1073 |
| card35 | 202 | 60／3 | 2054 |
| card49 | 9 | 60／5 | 2054 |
| card50 | 13 | 60／5 | 2054 |
| card55 | 40 | 60／5 | 2054 |
| card57 | 23 | 60／5 | 2052 |
| card59 | 33 | 60／5 | 2054 |
| card65 | 254 | 30／2 | 623 |
| card75 | 43 | 60／5 | 2050 |
| card82 | 26 | 70／5 | 356 |
| card83 | 129 | 60／4 | 1264 |
| card84 | 115 | 1／4 | 427 |
| card87 | 20 | 60／5 | 2052 |
| card95 | 7 | 60／5 | 2054 |
| card104 | 49 | 60／5 | 2053 |
| card111 | 128 | 70／4 | 2054 |
| card115 | 58 | 60／5 | 2054 |
| card129 | 129 | 1／4 | 1264 |
| card136 | 281 | 1／1 | 2053 |
| card141 | 48 | 60／5 | 1750 |
| card144 | 39 | 70／5 | 2054 |
| card151 | 76 | 70／5 | 2054 |
| card156 | 72 | 70／5 | 2054 |
| card166 | 74 | 60／5 | 2053 |
| card170 | 221 | 60／3 | 2053 |
| card178 | 3 | 20／3 | 2050 |
| card185 | 48 | 1／5 | 1750 |
| card186 | 74 | 44／1 | 2052 |
| card195 | 64 | 70／1 | 2054 |
| card201 | 26 | 60／5 | 356 |
| card210 | 254 | 55／1 | 622 |
| card212 | 35 | 70／5 | 1118 |
| card218 | 1 | 60／5 | 2054 |
| card221 | 67 | 60／5 | 2053 |
| card223 | 254 | 1／1 | 622 |
| card231 | 75 | 70／1 | 2054 |
| card247 | 26 | 1／1 | 352 |
| card260 | 155 | 80／1 | 2054 |
| card263 | 65 | 70／1 | 2054 |
| card297 | 26 | 1／1 | 352 |
| card298 | 26 | 1／1 | 352 |
| card299 | 26 | 1／1 | 352 |
| card300 | 26 | 1／1 | 352 |

14焦點×兩版共28來源身份投影沒有已解析的直接NPC P61槽；缺失星群另列，不用空效果補。runtime的召喚候選Card26/124/129與特殊加分卡158/181、原包特殊卡178/180/181是不同角色，不能當實際敵方登場或player已持有。完整alias/JSON pointer/逐目標原XML/hash見 [覆蓋表](../evidence/health-source-specifications-20261102/original-source-payloads-02.json#/payloads/20)。server最終覆寫與真正spawns仍Unknown。

## 既有證據與驗收界線

既有賈詡2053原selected對局：5次治療請求共3180、實際HP增加3158；22差額沒有本epoch逐受者Wound與overheal直接觀測，保留Unknown。這不是新原生結果，也不涵蓋全P61兩分支；此例是有界參照，並非全部已保存P61對局的窮盡清單。

可精確借用的條款限於已接受40/64的原普通phase、Condition及reset共用body；55是牆修葺，只借空Condition與gate，不能借成角色receiveHeal或重傷已驗。整族status不傳遞。

12項驗收表在 [機器可讀規格](../models/prototype61-readable-source-0433-draft-v3.json)：來源已可決定的分支直接列source，不為已知語義再開VM；native differential／完整battle+CP／獨立全域接受仍按既有證據與剩餘域由審者裁決。這份稿沒有自行加native計畫或提高C分子。

仍未知的是server概率與tape有效域、新配裝/敵方覆寫/積分；離線native無法證server分布。任意FPCR/非有限/Wound或W32極端域不由正常數值樣本升格。

P43修改max/currentHP、P61治療currentHP、P250傷害FIFO分攤回補各自分開。本批不續已止損韓當／孫權或HP循環，也不宣稱配隊最優。


[現行來源接受與索引](../models/health-source-semantics-adoption-20261102-v1.json)記錄完整資料、來源及審核；這不取代[完整族接受查詢](accepted-readable-query.md)的C11門檻。
