# 0.43.3 原生機制完整盤點與待還原範圍

取得日期：2026-10-31。範圍：Google 國際版 Android arm64 0.43.3／102，`packaged_not_live`。本文件的「完整盤點」指507個 factory 分支及133個非空類別均列入底帳，**不表示全效果已還原**，也未以此改寫正式 Verified 規則。

來源與每個函數的地址、機器碼SHA-256、建構子欄位及逐條證據見 [機器可讀證據](../evidence/native-mechanics-complete-0433-20261031.json)。既有79函數及排序證據保持凍結。

## 共用機制及已還原子case

- **condition_parser**：Condition 經 trim 後依逗號切分；每段首字元 a..f 與正整數構成條件。a=指定CardID；b=男性數；c=女性數；d=同勢力數；e=Rare3數；f=Rare2數。空字串不建條件。 地址：`0x9cf0c4`, `0x9ce0f0`, `0x9ce114`。

- **condition_membership**：a/b/c/d/e/f 均遍歷 owner.getAllCardsInField，沒有排除自身。a比BattleCard+48 CardID；d向候選isSameCountry(source+64)查詢，候選現屬相同或帶Prototype500 p1等於該勢力即匹配；b/c查isSameSex(false/true)，可由Prototype501 p1補充性別；e/f比候選+60 Rare。匹配卡加入共享witness集合。 地址：`0x9ce214`, `0x9ce424`, `0x9ce6f0`, `0x9ce9bc`, `0x9cebf4`, `0x9db414`, `0x9db470`。

- **condition_wildcard**：原型條件成功回0、失敗進getArbitrarily fallback。每個合格candidate先累加其stars，再判p1==1且candidate!=source：此case回1使整串成功停，無insert witness。其他candidate若已在共享witness set，立即回-1失敗（不是skip）；否則insert，a可回0，其他類型到共享set.size>=本條n才回0；不足繼續，走完回-1。普通原型不足留下的witness與stars保留。聚合只有helper回0/1才將本條stars加skill+24，回1成功停、回-1失敗停。原型按Condition字串序、field原序貪婪檢查，不回溯。 地址：`0x9cee28`, `0x9db4dc`, `0x9e450c`, `0x9e49e0`。

- **factory_common_fields**：Summon/ConditionStar 是XML布林。首字元 T/Y/t/y/1 解析true，空字串false。factory將Config+58複製至skill+15(Summon)，Config+59至skill+21(ConditionStar)，Config參數vector複製到skill+40；Config指標放skill+30。onGotoField先trigger8 passives，再將Summon true的ActiveSkill排summon queue。Summon不是召喚牌prototype類型。 地址：`0xa3416c`, `0xa3a214`, `0x9e43bc`, `0x9ddfa4`。

- **factory499_null**：Prototype499的factory case為0xa3a2b0 default null；4261配置中有2列使用此prototype。這證明此包createSkill不建效果，未證明現行server/noop或其他配置用途。 地址：`0xa3a214`。

- **deck_input_order**：BattleLogic.initPlayers與兩個BattlePlayer constructor按輸入vector<Card>原序建牌並append deck；函數中無洗牌/隨機呼叫。第二constructor的vector<int>是傳每張initExtraSkill的技能ID列表，非牌序索引。上游server交付順序未知。 地址：`0x9d6c88`, `0xa087ac`, `0xa08ca0`。

- **random_tape**：BattleLogic.getRandomValue(int,int)忽略兩範圍參數，直接消耗BattleRandInfo byte tape。非空到尾後position=0回繞；空tape回0。makeRandomValue以random_device種mt19937，再uniform_int_distribution<int>(1,100)填byte序列；tape可由戰報解析。 地址：`0x9d8ae4`, `0xa52158`, `0xa52198`。

- **target_sample**：chooseCards每次以random_byte % remaining_count選一張，再與末項交換、remaining--，無放回；輸出鏈表依BattleCard+10位置升序，非抽取順序。chooseCardsInField在exclude=null且field_count<=requested時直接全選，不耗random；其他分支先篩state2且!=exclude再呼叫chooseCards。 地址：`0xa0ccac`, `0xa0ce3c`。

- **affliction_types**：16個affliction type與vtable已逐一定位；BattleCard對應指標位於+108+8*type，物件+8為value。type名稱不自行等同duration。 地址：`0x9d171c`, `0x9db2bc`。

- **affliction_application**：beginReceiveAffliction與receiveAffliction只接受state2（Curse type7例外可不在場）；Proto340欄位+1c>0直接禁止type3/4/5/8(bitmask0x138)。同type已有時Bomb不覆寫，其餘value=max(old,new)；不是疊加。begin入口另依bool參數執行aura及checkCanBeMagic(nullptr,-1,-1,false)，direct receive入口無此共用抵抗查詢。removeAffliction刪除指定合法type。 地址：`0x9de9e0`, `0x9dec60`, `0x9ded00`。

- **control_action_gates**：Stun(type5)在技能phase入口直接轉end，跳技能和普攻；NoAttack(3)/NoAttack2(14)>0阻普攻；NoMagic(4)/NoMagic2(15)>0只阻isMagicSkill()==true的active。非magic active亦受NoPassive(8)與card+b1分支控制。普通skill phase略過Summon true，不能讓入場技每回合重放。 地址：`0x9dbbf4`, `0x9dbe8c`, `0x9e4454`。

- **control_expiry**：每卡endphase先依type0..2逐個exec持續傷害，再exec type3..15非效果affliction。exec回true會delete該affliction。Stun/NoAttack/NoMagic/NoAttack2/NoMagic2/NoPassive的exec常數true，因此在該卡此次end清掉；Wound/Curse exec常數false，不會由這個cleanup自動移除。其餘type及持續傷害完整公式未全還原。 地址：`0x9dc9d0`, `0x9dca5c`, `0x9d1e34`, `0x9d1e5c`, `0x9d1e84`, `0x9d1eac`, `0x9d1ed4`, `0x9d1efc`, `0x9d1f24`, `0x9d1f4c`。

- **heal_and_wound**：receiveHeal負輸入或當前HP>=max直接忽略。若Wound存在，effective=max(0,trunc_f32((100-wound.value)/100*amount))；不存在係數100。currentHP=min(maxHP,currentHP+effective)。 地址：`0x9dd3a8`。

- **copy_skill_65**：Proto65選取一個法術技能後，以原Config.ID及source重新createSkill，將turnCount=19999，立即exec，再delete；無永久加入source技能vector。p2=0正對、1敵法術候選、2友法術候選、其他友候選的另一filter；p3=0選一般法術、1選條件法術，其他值不執行。 地址：`0x9ef80c`, `0x9df548`, `0x9df6a8`。

- **copy_card_100**：Proto100使用選中敵的CardID/level/star/bless1/skin重建Card。p4==1亦傳入bless2，否則bless2=0。新BattleCard會重新initSkills/基底值，不複製敵當前傷血、buff、追加技能物件；先經CardPool.isNotCopyableCard拒絕表。p3=0 normal conjure(false)；p3=1先Card兩個float設1再conjure(true)；其他p3不產生。 地址：`0x9f7804`。

- **chance_cooldown**：checkSuccess(p,logic)：p<=100包括100/0都消耗一個tape byte，r<=p成功；101..199為turnCount>p-100；200..299先若count>99998則減99998，再count>p-200；>=300同樣normalize，count>p-300時設sticky skill+28=true，之後可由該flag持續成功。helper不清count。checkSkillCondition在條件聚合成功後把turnCount清0。許多active inline同樣模式，但各class的機率參數位置與前置合法性/RNG時機不同。 地址：`0x9e4c50`, `0x9e450c`。

- **critical_40**：Proto40：p1為chance/cooldown碼。先chance，再要求正對敵、source.isCardCanAttack、Condition；amount=trunc_f32((p2/100)*source.currentAttack)，addAttackBonusOneTurn(amount)。這是當回合額外AT，不是獨立傷害或固定attack multiplier；連續兩列會依當時AT先後計算。 地址：`0x9e985c`。

- **heal_self_52**：Proto52：p2為chance/cooldown碼，p1為量；p3==1時amount=trunc_f32((p1/100)*source.maxHP)，p3其他值使用flat p1。chance成功後先isFullHp，未滿血才Condition並receiveHeal；因此chance<=100在滿血時仍先消耗RNG。receiveHeal再套Wound與maxHP上限。 地址：`0x9eba58`, `0x9dd3a8`。

- **multi_heal_61**：Proto61至少6params。p3 chance/cooldown→owner.chooseCardsHpNotFull(p2,nullptr)→有target後Condition。p4!=0：對每target amount=min(p5,trunc_f32((p1/100)*target.maxHP))；p4==0：amount=trunc_f32(p1+(p6/100)*source.currentAttack)。每次receiveHeal再套Wound/生命上限。 地址：`0x9ee2ec`。

- **multi_damage_60**：Proto60至少6params。p3 chance/cooldown→enemy.chooseCardsInField(p2,nullptr)→有target後Condition。p4!=0時使用p1百分比：p5!=0直接target.receiveDamagePercent(p1)，p5==0 beginReceiveMagicDamagePercent(source,p1)。p4==0：amount=trunc_f32(p1+(p6/100)*source.currentAttack)；p5!=0 target.receiveDivineDamage(amount,nullptr)，p5==0 beginReceiveMagicDamage(source,amount)。 地址：`0x9edd48`。

- **dodge_203**：Proto203：attacker+21(ignore dodge)為true直接清active且不耗RNG；否則random_byte<=p1再checkSkillCondition，成功active=true。p1在此直接當機率比較，沒有共用>100 cooldown分支。exec本身不計傷害；beginReceiveNormalDamage將active dodge轉成未命中結果。 地址：`0x9f9e7c`。

- **normal_fixed_limit**：Proto206固定減傷calc=max(0,input-p1)，Proto207上限calc=min(input,p1)。兩者onTrigger先看attacker+22(ignore reduction)，true不耗RNG不生效；否則random_byte<=p2再Condition才active。p2是機率；不是p1，也沒有共用cooldown碼語義。 地址：`0x9fae34`, `0x9faf30`, `0x9fb1f4`, `0x9fb2f0`。

- **heal_after_attack_261**：Proto261：source.isCardCanAttack、state2、非滿血成立才random_byte<=p1，再Condition。amount=trunc_f32((p2/100)*source.currentAttack)，receiveHeal。trigger6、priority=-100。已核配置337..341修羅、2247青龍!、3446..3450猛進；不能將此效果命名成百鳥（百鳥2827..2831是Proto260）。 地址：`0x9ff824`, `0x9ffad4`。

- **lifesteal_250**：Proto250：事件damage由receiveNormalDamage回傳→onAttackedCard→int FIFO，exec讀+68；普通路徑為HP實扣，lethal截為原HP，特殊cover可能返回其事件量。source state2、至少3params、Condition通過後，random_byte<=p2才治療。p1為比例，p3==1全友每張amount=trunc_f32(((p1/100)*eventDamage)/當下友軍數)；其他p3自己amount=trunc_f32((p1/100)*eventDamage)，自療分支滿血則略過。 地址：`0x9fe580`, `0x9feab0`, `0x9dce68`, `0x9d7830`, `0x9dd684`, `0x9dd05c`。

- **aura_300_301**：Proto300/301：p3=-1自身、0全友、其他值使用source現屬同勢力友軍（不是p3作勢力ID）；p2==0為flat p1。p2!=0時300 amount=trunc_int32((target.baseAttack*p1)/100)，301 amount=p1*trunc_int32(target.baseHP/100)，兩者取整位置不同；若有p4則min(amount,p4)。離場反向取消原生加成、auraRemove；入場auraAdd。onTrigger只記source.state==2作加減旗標，未見checkSkillCondition；本包所有300/301的Condition都空。 地址：`0xa00628`, `0xa00a4c`, `0xa00ad0`, `0xa00ef8`, `0xa01328`, `0xa013ac`。

- **anti_affliction_241**：Proto241 onTrigger先source.isNoPassive；未封被動才Condition後active。beginReceiveAffliction(bool=true)將type/value入int context且active時暫不直接落狀態。241.exec pop value/type，若params空或type屬params列表，只呈現擋下效果；不屬列表，先checkCanBeMagic(nullptr,-1,-1,false)，Bomb已存在略過，否則direct receiveAffliction(type,value)。這是攔截後按type重新落地，不能把active視為抗全部異常。 地址：`0x9fe05c`, `0x9fe470`, `0x9de9e0`。

## 個別效果覆蓋底帳

每列已確認 factory class、ctor bytes/hash、priority、isMagic及passive trigger。`partial_reconstructed` 僅代表特定子case已有具體證據；其餘分支未知。`routing_and_constructor_only` 不應由class名稱或技能文字自動變成可執行效果。現有31類partial、102類constructor only；fully reconstructed=0，live verified=0。

| Prototype | 原生class | 配置列 | Magic | Trigger | Priority | 語義覆蓋 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 1 | ActiveSkillSingleDamage | 27 | 1 | — | 0 | routing_and_constructor_only |
| 2 | ActiveSkillMultiDamage | 58 | 1 | — | 0 | routing_and_constructor_only |
| 3 | ActiveSkillFire | 56 | 1 | — | 0 | routing_and_constructor_only |
| 4 | ActiveSkillStun | 35 | 1 | — | 0 | routing_and_constructor_only |
| 5 | ActiveSkillNoAttack | 34 | 1 | — | 0 | routing_and_constructor_only |
| 6 | ActiveSkillDamageAll | 0 | 1 | — | 0 | routing_and_constructor_only |
| 7 | ActiveSkillAttackDown | 84 | 1 | — | 0 | routing_and_constructor_only |
| 8 | ActiveSkillAttackDownAll | 6 | 1 | — | 0 | routing_and_constructor_only |
| 9 | ActiveSkillNoMagic | 67 | 1 | — | 0 | routing_and_constructor_only |
| 10 | ActiveSkillAlienate | 49 | 1 | — | 0 | routing_and_constructor_only |
| 11 | ActiveSkillSendBack | 15 | 1 | — | 0 | routing_and_constructor_only |
| 12 | ActiveSkillDivineDamage | 50 | 1 | — | 0 | routing_and_constructor_only |
| 13 | ActiveSkillPoison | 36 | 1 | — | 0 | routing_and_constructor_only |
| 14 | ActiveSkillExcute | 45 | 1 | — | 0 | routing_and_constructor_only |
| 15 | ActiveSkillTerror | 60 | 1 | — | 0 | routing_and_constructor_only |
| 16 | ActiveSkillAttackDown2 | 5 | 1 | — | 0 | routing_and_constructor_only |
| 17 | ActiveSkillAfflication | 19 | 1 | — | 0 | routing_and_constructor_only |
| 18 | ActiveSkillPsychicDamage | 0 | 1 | — | 0 | routing_and_constructor_only |
| 40 | ActiveSkillCritical | 71 | 0 | — | 100 | partial_reconstructed |
| 41 | ActiveSkillSiege | 21 | 0 | — | 100 | routing_and_constructor_only |
| 42 | ActiveSkillSuppress | 45 | 0 | — | 0 | routing_and_constructor_only |
| 43 | ActiveSkillPowerup | 277 | 1 | — | 0 | routing_and_constructor_only |
| 44 | ActiveSkillPowerupByHP | 0 | 1 | — | 0 | routing_and_constructor_only |
| 50 | ActiveSkillSingleHeal | 21 | 1 | — | 0 | routing_and_constructor_only |
| 51 | ActiveSkillHealAll | 35 | 1 | — | 0 | routing_and_constructor_only |
| 52 | ActiveSkillHealSelf | 73 | 1 | — | 0 | partial_reconstructed |
| 53 | ActiveSkillReviveToDeck | 28 | 1 | — | 0 | routing_and_constructor_only |
| 54 | ActiveSkillRecover | 30 | 1 | — | 0 | routing_and_constructor_only |
| 55 | ActiveSkillRepair | 18 | 1 | — | 0 | routing_and_constructor_only |
| 56 | ActiveSkillAttackWall | 39 | 1 | — | 0 | routing_and_constructor_only |
| 57 | ActiveSkillBerserk | 24 | 0 | — | 100 | routing_and_constructor_only |
| 58 | ActiveSkillPowerupByTomb | 23 | 1 | — | 0 | routing_and_constructor_only |
| 59 | ActiveSkillCriticalByHp | 19 | 0 | — | 100 | routing_and_constructor_only |
| 60 | ActiveSkillMultiDamageEx | 133 | 1 | — | 0 | partial_reconstructed |
| 61 | ActiveSkillMultiHealEx | 79 | 1 | — | 0 | partial_reconstructed |
| 62 | ActiveSkillCdReduce | 45 | 1 | — | 0 | partial_reconstructed |
| 63 | ActiveSkillCdIncrease | 24 | 1 | — | 0 | routing_and_constructor_only |
| 64 | ActiveSkillCopyAttribute | 52 | 1 | — | 0 | routing_and_constructor_only |
| 65 | ActiveSkillCopySkill | 33 | 1 | — | 0 | partial_reconstructed |
| 66 | ActiveSkillPowerdownByTomb | 0 | 1 | — | 0 | routing_and_constructor_only |
| 68 | ActiveSkillChainLighting | 34 | 1 | — | 0 | partial_reconstructed |
| 69 | ActiveSkillNoPassive | 46 | 1 | — | 0 | routing_and_constructor_only |
| 70 | ActiveSkillBerserk2 | 0 | 0 | — | 100 | routing_and_constructor_only |
| 71 | ActiveSkillCombo | 48 | 1 | — | 0 | partial_reconstructed |
| 73 | ActiveSkillShotAndDrain | 34 | 1 | — | 0 | routing_and_constructor_only |
| 74 | ActiveSkillBomb | 32 | 1 | — | 0 | routing_and_constructor_only |
| 75 | ActiveSkillLuckPower | 43 | 1 | — | 0 | routing_and_constructor_only |
| 76 | ActiveSkillUnluckPower | 10 | 1 | — | 0 | routing_and_constructor_only |
| 77 | ActiveSkillStealth | 36 | 1 | — | 0 | routing_and_constructor_only |
| 79 | ActiveSkillPowerupUnity | 61 | 1 | — | 0 | routing_and_constructor_only |
| 80 | ActiveSkillAddShield | 50 | 1 | — | 0 | routing_and_constructor_only |
| 81 | ActiveSkillCriticalWhenDebuff | 41 | 0 | — | 0 | routing_and_constructor_only |
| 84 | ActiveSkillPowerupByNum | 6 | 0 | — | 0 | routing_and_constructor_only |
| 85 | ActiveSkillDrainAttribute | 55 | 1 | — | 0 | routing_and_constructor_only |
| 91 | ActiveSkillExcutWeakThanSelf | 7 | 1 | — | 0 | routing_and_constructor_only |
| 92 | ActiveSkillCriticalByMale | 31 | 0 | — | 0 | routing_and_constructor_only |
| 93 | ActiveSkillSacrifice | 78 | 1 | — | 0 | routing_and_constructor_only |
| 94 | ActiveSkillConjure | 89 | 1 | — | 0 | partial_reconstructed |
| 95 | ActiveSkillAttackIgnoreShieldEx | 22 | 0 | — | 0 | partial_reconstructed |
| 96 | ActiveSkillEat | 81 | 1 | — | 0 | partial_reconstructed |
| 97 | ActiveSkillAssistAttack | 47 | 1 | — | 0 | routing_and_constructor_only |
| 98 | ActiveSkillConjureRandom | 117 | 1 | — | 0 | partial_reconstructed |
| 99 | ActiveSkillConjureRandomDied | 8 | 1 | — | 0 | routing_and_constructor_only |
| 100 | ActiveSkillConjureRandomEnemyField | 7 | 1 | — | 0 | partial_reconstructed |
| 101 | ActiveSkillDoubleSkill | 0 | 1 | — | 0 | partial_reconstructed |
| 102 | ActiveSkillCriticalByConjure | 0 | 0 | — | 0 | routing_and_constructor_only |
| 103 | ActiveSkillPowerupByConjure | 0 | 1 | — | 0 | routing_and_constructor_only |
| 104 | ActiveSkillMultiDamageByConjure | 5 | 1 | — | 0 | routing_and_constructor_only |
| 105 | ActiveSkillConjureForEnemy | 5 | 1 | — | 0 | routing_and_constructor_only |
| 200 | PassiveSkillReduceNormalDamage | 45 | 0 | 2 | 100 | routing_and_constructor_only |
| 202 | PassiveSkillRevive | 34 | 0 | 10 | 0 | routing_and_constructor_only |
| 203 | PassiveSkillDodge | 28 | 0 | 1 | -100 | partial_reconstructed |
| 204 | PassiveSkillRevengeCounter | 30 | 0 | 3 | 100 | routing_and_constructor_only |
| 205 | PassiveSkillRevengeReflect | 55 | 0 | 3 | 100 | routing_and_constructor_only |
| 206 | PassiveSkillReduceNormalDamageFix | 11 | 0 | 2 | 200 | partial_reconstructed |
| 207 | PassiveSkillReduceNormalDamageLimit | 48 | 0 | 2 | 0 | partial_reconstructed |
| 208 | PassiveSkillDamagedPowerupSelf | 24 | 0 | 3 | 0 | routing_and_constructor_only |
| 220 | PassiveSkillCover | 14 | 0 | 3 | 0 | routing_and_constructor_only |
| 221 | PassiveSkillCoverLink | 29 | 0 | 3 | 0 | routing_and_constructor_only |
| 230 | PassiveSkillAntiMagic | 13 | 0 | 11 | 0 | routing_and_constructor_only |
| 231 | PassiveSkillMagicDodge | 21 | 0 | 11 | -100 | routing_and_constructor_only |
| 232 | PassiveSkillMagicReflect | 52 | 0 | 13 | 0 | routing_and_constructor_only |
| 233 | PassiveSkillReduceMagicDamageFix | 18 | 0 | 12 | 200 | routing_and_constructor_only |
| 234 | PassiveSkillIncreaseNormalDamage | 3 | 0 | 2 | 200 | routing_and_constructor_only |
| 235 | PassiveSkillIncreaseMagicDamage | 4 | 0 | 12 | 200 | routing_and_constructor_only |
| 236 | PassiveSkillMagicDrainHP | 7 | 0 | 15 | 0 | routing_and_constructor_only |
| 237 | PassiveSkillMagicPowerup | 8 | 0 | 14 | 0 | routing_and_constructor_only |
| 238 | PassiveSkillIncreaseDivineDamage | 1 | 0 | 20 | 200 | routing_and_constructor_only |
| 240 | PassiveSkillAntiAfflictionMagic | 4 | 0 | 11 | 200 | partial_reconstructed |
| 241 | PassiveSkillAntiAffliction | 7 | 0 | 21 | 0 | partial_reconstructed |
| 250 | PassiveSkillAttackDrainHP | 65 | 0 | 4 | 0 | partial_reconstructed |
| 251 | PassiveSkillAttackPierce | 16 | 0 | 4 | 0 | routing_and_constructor_only |
| 252 | PassiveSkillAttackPowerupSelf | 43 | 0 | 5 | 0 | routing_and_constructor_only |
| 253 | PassiveSkillAttackAffliction | 10 | 0 | 4 | 0 | routing_and_constructor_only |
| 260 | PassiveSkillDoubleAttack | 26 | 0 | 6 | 0 | partial_reconstructed |
| 261 | PassiveSkillHealAfterAttack | 13 | 0 | 6 | -100 | partial_reconstructed |
| 262 | PassiveSkillTripleAttack | 8 | 0 | 6 | 0 | routing_and_constructor_only |
| 270 | PassiveSkillSplashAttack | 50 | 0 | 7 | 0 | routing_and_constructor_only |
| 300 | PassiveSkillAuraAttackUp | 60 | 0 | 8 | 0 | partial_reconstructed |
| 301 | PassiveSkillAuraHpUp | 66 | 0 | 8 | 0 | partial_reconstructed |
| 302 | PassiveSkillAuraAttackEffect | 89 | 0 | 8 | 0 | routing_and_constructor_only |
| 303 | PassiveSkillAuraLucky | 5 | 0 | 8 | 0 | routing_and_constructor_only |
| 304 | PassiveSkillAuraSkillsEffect | 30 | 0 | 8 | 0 | routing_and_constructor_only |
| 310 | PassiveSkillAuraWallProtect | 15 | 0 | 8 | 0 | routing_and_constructor_only |
| 311 | PassiveSkillAuraSummon | 5 | 0 | 8 | 0 | routing_and_constructor_only |
| 330 | PassiveSkillNormalDamageAbsorb | 47 | 0 | 1 | 0 | routing_and_constructor_only |
| 331 | PassiveSkillMagicDamageAbsorb | 38 | 0 | 11 | 0 | routing_and_constructor_only |
| 332 | PassiveSkillAttackWound | 8 | 0 | 4 | 0 | routing_and_constructor_only |
| 334 | PassiveSkillAttackIgnoreShield | 4 | 0 | 0 | 0 | partial_reconstructed |
| 336 | PassiveSkillAttackCurse | 2 | 0 | 4 | 0 | routing_and_constructor_only |
| 337 | PassiveSkillDamageWhenDie | 26 | 0 | 9 | -100 | routing_and_constructor_only |
| 338 | PassiveSkillFakeDie | 30 | 0 | 9 | -500 | partial_reconstructed |
| 339 | PassiveSkillHelp | 0 | 0 | 9 | 0 | routing_and_constructor_only |
| 340 | PassiveSkillPercentDefence | 17 | 0 | 0 | 0 | partial_reconstructed |
| 341 | PassiveSkillPowerupDie | 57 | 0 | 16 | 0 | partial_reconstructed |
| 342 | PassiveSkillWallCover | 17 | 0 | 17 | 0 | routing_and_constructor_only |
| 343 | PassiveSkillAttackDrainHpToWall | 8 | 0 | 4 | 0 | routing_and_constructor_only |
| 344 | PassiveSkillDoubleSkill | 19 | 0 | 19 | 0 | routing_and_constructor_only |
| 345 | PassiveSkillReflectAffliction | 24 | 0 | 21 | 0 | routing_and_constructor_only |
| 346 | PassiveSkillDieConjure | 147 | 0 | 9 | 0 | routing_and_constructor_only |
| 347 | PassiveSkillAfterNormalDamagedSkill | 77 | 0 | 3 | 0 | routing_and_constructor_only |
| 348 | PassiveSkillAfterMagicDamagedSkill | 15 | 0 | 13 | 0 | routing_and_constructor_only |
| 349 | PassiveSkillAttackIgnoreRevengeCounter | 1 | 0 | 0 | 0 | routing_and_constructor_only |
| 350 | PassiveSkillAttackIgnoreRevengeReflect | 1 | 0 | 0 | 0 | routing_and_constructor_only |
| 351 | PassiveSkillAfteSomeOneDieSkill | 1 | 0 | 16 | 0 | routing_and_constructor_only |
| 500 | PassiveSkillCountryCondition | 9 | 0 | 0 | 0 | partial_reconstructed |
| 501 | PassiveSkillSexCondition | 4 | 0 | 0 | 0 | partial_reconstructed |
| 502 | PassiveSkillArbitrarilyCondition | 2 | 0 | 0 | 0 | partial_reconstructed |
| 503 | PassiveSkillCountryChange | 4 | 0 | 0 | 0 | routing_and_constructor_only |
| 504 | PassiveSkillSexChange | 2 | 0 | 0 | 0 | routing_and_constructor_only |
| 505 | PassiveSkillSpeedChange | 2 | 0 | 0 | 0 | routing_and_constructor_only |
| 506 | PassiveSkillBaseAtkHP | 9 | 0 | 0 | 0 | routing_and_constructor_only |
| 507 | PassiveSkillReduceCost | 2 | 0 | 0 | 0 | routing_and_constructor_only |

## 附身與原生oracle

4261列技能配置的 Name、NE、Description 對附身／附體／附魂／奪舍等字面搜尋皆為0；這不是不存在現行效果的證明。Proto65 是一次性臨時施技；Proto100 是依識別欄重建卡牌，不能拿來替未知「附身」填值。

Unicorn理論上可用保留的AArch64符號執行leaf，再逐步擴至BattleLogic；本靜態分析分支僅作可行性判斷。需處理390個外部imports中實際可達路徑、ELF重定位、C++ ABI／RTTI、TLS與資源輸入。任意把callee stub成0會讓oracle靜默改變規則。Root的獨立原生oracle執行結果需另列收據，不混入本靜態來源。

## 未知與版本限制

- 133個效果類別各參數、caller條件及狀態交互未全還原，不能由底帳總數宣稱遊戲模型完成。
- 0.43.3基底APK與0.43.3.18熱更新／現行server的等同性未知。
- 尚未完成全狀態tick、purify、模式覆寫、現行附身ID與完整戰報RNG來源對應。
- 原始APK與so保留外部本機locator；本repo僅收文字證據，沒有帳號或密碼。
