# 魔王主卡技能：0.43.3包內原文

**本頁僅描述APK 0.43.3／102基底的Reported／packaged_not_live資料，尚非0.43.3.18熱更新後或現行伺服器實戰規則。** 技能中的數字、機率與倍率是原Description文字，沒有在此推導或驗證傷害、觸發、取整及結算順序。

資料範圍、鏡像來源與官方Google公鑰未知的界線見[魔王包內快照](boss-packaged-0433.md)及[凍結清單](../evidence/client-resources/boss-google-0.43.3/manifest.json)。下列對應直接讀自[正式原節點JSON](../data/claims/boss-packaged-20261031.json)，並與既有凍結CardBaseInfo／CardSkill核對；沒有修改任何原資料。

BossInfo ID、Card ID與Skill ID屬不同包內命名空間，不是已核實的UI正式ID。`Battle.level`與巢狀主卡`Card.level/star`分欄照錄；AT／HP只取CardBaseInfo原欄，未按配置等級換算面板，也未混入BossInfo.baseHP或Battle.HP。`Skills_5`只是原分組名稱，本頁不另推分組語義。

六組各列兩個BossInfo及其主卡候選的完整`Skills_5`有序引用；隨後的共用字典完整列出這些ID的Name與去配色Description，包含NPC相關技能及空白記錄。同一Skill ID只列一次，不因同名而合併。配隊附兵與技能召喚出的其他卡不在本頁主卡技能範圍，其原Battle配置仍完整保留於包內快照。

## 六組BossInfo與主卡對應

### 魔*諸葛果

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1000 | 60 | 582 | 70 | 5 | 1200 | 1000000000 | [8018](#skill-8018) → [3399](#skill-3399) → [3404](#skill-3404) → [7022](#skill-7022) → [1003](#skill-1003) → [7013](#skill-7013) → [8001](#skill-8001) |
| 1010 | 60 | 583 | 70 | 5 | 1200 | 1000000000 | [8019](#skill-8019) → [3399](#skill-3399) → [3404](#skill-3404) → [7022](#skill-7022) → [1003](#skill-1003) → [7013](#skill-7013) → [8001](#skill-8001) |

BossInfo原節點：`/records/1/value/node_records/0/node`、`/records/1/value/node_records/1/node`。原卡節點：`/records/2/value/node_records/0/node`、`/records/2/value/node_records/1/node`。

### 魔*王平

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1001 | 90 | 594 | 90 | 5 | 500 | 1000000000 | [6007](#skill-6007) → [7047](#skill-7047) → [7048](#skill-7048) → [7049](#skill-7049) → [2114](#skill-2114) → [1030](#skill-1030) → [7020](#skill-7020) → [1003](#skill-1003) → [8001](#skill-8001) |
| 1011 | 90 | 594 | 90 | 5 | 500 | 1000000000 | [6007](#skill-6007) → [7047](#skill-7047) → [7048](#skill-7048) → [7049](#skill-7049) → [2114](#skill-2114) → [1030](#skill-1030) → [7020](#skill-7020) → [1003](#skill-1003) → [8001](#skill-8001) |

BossInfo原節點：`/records/3/value/node_records/0/node`、`/records/3/value/node_records/1/node`。原卡節點：`/records/4/value/node_records/0/node`。

### 魔*花曼

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1002 | 70 | 595 | 60 | 5 | 1500 | 500000000 | [6007](#skill-6007) → [7050](#skill-7050) → [7051](#skill-7051) → [2069](#skill-2069) → [2094](#skill-2094) → [7052](#skill-7052) → [1002](#skill-1002) → [1003](#skill-1003) → [8001](#skill-8001) |
| 1012 | 70 | 595 | 60 | 5 | 1500 | 500000000 | [6007](#skill-6007) → [7050](#skill-7050) → [7051](#skill-7051) → [2069](#skill-2069) → [2094](#skill-2094) → [7052](#skill-7052) → [1002](#skill-1002) → [1003](#skill-1003) → [8001](#skill-8001) |

BossInfo原節點：`/records/5/value/node_records/0/node`、`/records/5/value/node_records/1/node`。原卡節點：`/records/6/value/node_records/0/node`。

### 魔*辛憲英

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1003 | 70 | 588 | 70 | 5 | 1500 | 1000000000 | [3440](#skill-3440) → [3445](#skill-3445) → [7012](#skill-7012) → [2200](#skill-2200) → [1003](#skill-1003) |
| 1013 | 70 | 589 | 70 | 5 | 1500 | 1000000000 | [3440](#skill-3440) → [3445](#skill-3445) → [7012](#skill-7012) → [2200](#skill-2200) → [1003](#skill-1003) → [8001](#skill-8001) |

BossInfo原節點：`/records/7/value/node_records/0/node`、`/records/7/value/node_records/1/node`。原卡節點：`/records/8/value/node_records/0/node`、`/records/8/value/node_records/1/node`。

### 魔*法正

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1004 | 60 | 593 | 100 | 5 | 600 | 1000000000 | [3285](#skill-3285) → [6007](#skill-6007) → [7042](#skill-7042) → [7043](#skill-7043) → [7044](#skill-7044) → [7045](#skill-7045) → [7046](#skill-7046) → [1003](#skill-1003) → [8001](#skill-8001) |
| 1014 | 60 | 593 | 150 | 5 | 600 | 1000000000 | [3285](#skill-3285) → [6007](#skill-6007) → [7042](#skill-7042) → [7043](#skill-7043) → [7044](#skill-7044) → [7045](#skill-7045) → [7046](#skill-7046) → [1003](#skill-1003) → [8001](#skill-8001) |

BossInfo原節點：`/records/9/value/node_records/0/node`、`/records/9/value/node_records/1/node`。原卡節點：`/records/10/value/node_records/0/node`。

### 魔*曹植

| BossInfo ID | Battle.level | 主卡Card ID | Card.level | star | 原卡AT | 原卡HP | Skills_5原順序 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1005 | 60 | 592 | 120 | 5 | 1300 | 1000000000 | [7030](#skill-7030) → [7031](#skill-7031) → [7032](#skill-7032) → [7033](#skill-7033) → [8020](#skill-8020) → [1002](#skill-1002) → [1003](#skill-1003) |
| 1015 | 60 | 592 | 150 | 5 | 1300 | 1000000000 | [7030](#skill-7030) → [7031](#skill-7031) → [7032](#skill-7032) → [7033](#skill-7033) → [8020](#skill-8020) → [1002](#skill-1002) → [1003](#skill-1003) |

BossInfo原節點：`/records/11/value/node_records/0/node`、`/records/11/value/node_records/1/node`。原卡節點：`/records/12/value/node_records/0/node`。

## 共用技能原文字典

每列Name與Description保留原字，故部分名稱及文句使用簡體。僅移除既有工具識別的`{cg ...}`／`{/cg}`配色標記，不改字、不補句、不從NE或opcode替空Name命名。`""`明確表示原欄為空字串；描述空白也保留，不能當作沒有內部效果。

表中JSON Pointer均相對於[本批claims JSON](../data/claims/boss-packaged-20261031.json)，精確指向未去配色的原`attributes.Description`；同一節點的`attributes.Name`就是原名稱，完整參數及子節點仍保留於該`node`。

| Skill ID | 完整Name原欄 | 完整Description（僅去配色） | 原Description JSON Pointer |
| --- | --- | --- | --- |
| <a id="skill-8018"></a>8018 | 召从 | [ 主动 ]召唤1个诸葛亮在场上协助战斗（最多同时存在1个诸葛亮）（该技能不可复制） | `/records/23/value/node_records/0/node/attributes/Description` |
| <a id="skill-3399"></a>3399 | 羽化1 | [ 被动 ]诸葛果专属技，60%吸收男性物理和法术攻击，并将该伤害的20%转化为攻击(无视剑心技能），同时抵抗封印技能 | `/records/23/value/node_records/1/node/attributes/Description` |
| <a id="skill-3404"></a>3404 | "" | "" | `/records/23/value/node_records/2/node/attributes/Description` |
| <a id="skill-7022"></a>7022 | 刃男 | [ 被动 ]受到男性物攻时反弹敌人伤害的真实伤害 | `/records/23/value/node_records/3/node/attributes/Description` |
| <a id="skill-1003"></a>1003 | 魔躯 | [ 特殊 ]受到百分比伤害时最多扣除生命=70*百分比系数，并抵抗昏迷、斩杀、送还、吞噬、沉默类效果 | `/records/23/value/node_records/4/node/attributes/Description` |
| <a id="skill-7013"></a>7013 | 顽守 | [ 被动 ]在场时代替城墙承受伤害，并使伤害降低90% | `/records/23/value/node_records/5/node/attributes/Description` |
| <a id="skill-8001"></a>8001 | 俱灭 | [ 主动 ]上场25回合时，对所有敌人造成199999点伤害（真实伤害，该技能不可复制） | `/records/23/value/node_records/6/node/attributes/Description` |
| <a id="skill-8019"></a>8019 | 召从 | [ 主动 ]召唤1个诸葛亮在场上协助战斗（最多同时存在2个诸葛亮）（该技能不可复制） | `/records/23/value/node_records/7/node/attributes/Description` |
| <a id="skill-6007"></a>6007 | "" | "" | `/records/23/value/node_records/8/node/attributes/Description` |
| <a id="skill-7047"></a>7047 | 击寡 | [ 被动 ]王平专属技，对方场上卡牌数量不超过4个则攻击提高15% | `/records/23/value/node_records/9/node/attributes/Description` |
| <a id="skill-7048"></a>7048 | 反击 | [ 被动 ]被物理攻击时反击100%自身攻击真实伤害（昏迷和缴械时无法触发），抵抗缓步 | `/records/23/value/node_records/10/node/attributes/Description` |
| <a id="skill-7049"></a>7049 | 禁语 | [ 主动 ]使随机敌人沉默1回合 | `/records/23/value/node_records/11/node/attributes/Description` |
| <a id="skill-2114"></a>2114 | 爆破5 | [ 被动 ]攻击敌方武将同时对城墙造成85%伤害 | `/records/23/value/node_records/12/node/attributes/Description` |
| <a id="skill-1030"></a>1030 | 噬魂 | [ 被动 ]每当有敌人阵亡时，自身增加攻击力1000点 | `/records/23/value/node_records/13/node/attributes/Description` |
| <a id="skill-7020"></a>7020 | 坚守 | [ 被动 ]在场时代替城墙承受伤害，并使伤害降低70% | `/records/23/value/node_records/14/node/attributes/Description` |
| <a id="skill-7050"></a>7050 | 血怒 | [ 被动 ]攻击敌方武将时自身每损失1%生命，则当前攻击提高1%，抵抗缓步 | `/records/23/value/node_records/15/node/attributes/Description` |
| <a id="skill-7051"></a>7051 | 花蛊 | [ 主动 ]第15回合开始对全体敌人造成3000+300%攻击的法术伤害 | `/records/23/value/node_records/16/node/attributes/Description` |
| <a id="skill-2069"></a>2069 | 闪避5 | [ 被动 ]自身有50%几率躲避物理攻击 | `/records/23/value/node_records/17/node/attributes/Description` |
| <a id="skill-2094"></a>2094 | 勇气5 | [ 被动 ]攻击敌方武将时增加210点攻击 | `/records/23/value/node_records/18/node/attributes/Description` |
| <a id="skill-7052"></a>7052 | 化身 | [ 主动 ]在己方空位复制对方场上1张卡牌（复制的卡牌攻击生命为1） | `/records/23/value/node_records/19/node/attributes/Description` |
| <a id="skill-1002"></a>1002 | 匡城 | [ 被动 ]在场时代替城墙承受所有伤害 | `/records/23/value/node_records/20/node/attributes/Description` |
| <a id="skill-3440"></a>3440 | 智女5 | [ 主动 ]辛宪英专属技，随机对1个被召唤敌人造成100%血量的法术伤害，随机对1个敌人造成500+150%攻击的法术伤害 | `/records/23/value/node_records/21/node/attributes/Description` |
| <a id="skill-3445"></a>3445 | "" | "" | `/records/23/value/node_records/22/node/attributes/Description` |
| <a id="skill-7012"></a>7012 | 惧武 | [ 被动 ]额外受到200%物理伤害 | `/records/23/value/node_records/23/node/attributes/Description` |
| <a id="skill-2200"></a>2200 | 豪气 | [ 特殊 ]抵抗持续掉血和斩杀、送还、减攻、缓步、吞噬、沉默、昏迷、封印、缴械类技能（镇魂、重伤效果除外） | `/records/23/value/node_records/24/node/attributes/Description` |
| <a id="skill-3285"></a>3285 | 暴电5 | [ 主动 ]对3个敌人造成900+50%攻击点法术伤害 | `/records/23/value/node_records/25/node/attributes/Description` |
| <a id="skill-7042"></a>7042 | 惧武 | [ 被动 ]额外受到50%物理伤害，抵抗缓步 | `/records/23/value/node_records/26/node/attributes/Description` |
| <a id="skill-7043"></a>7043 | 蓄势 | [ 主动 ]自身每回合增加攻击=100%*基础攻击 | `/records/23/value/node_records/27/node/attributes/Description` |
| <a id="skill-7044"></a>7044 | 召从 | [ 主动 ]每回合2次召唤诸葛亮、庞统、关银屏、刘禅其中1个在场上协助战斗 | `/records/23/value/node_records/28/node/attributes/Description` |
| <a id="skill-7045"></a>7045 | "" | "" | `/records/23/value/node_records/29/node/attributes/Description` |
| <a id="skill-7046"></a>7046 | 坚守 | [ 被动 ]在场时代替城墙承受伤害，并使伤害降低50% | `/records/23/value/node_records/30/node/attributes/Description` |
| <a id="skill-7030"></a>7030 | 惧魔 | [ 被动 ]额外受到200%法术伤害 | `/records/23/value/node_records/31/node/attributes/Description` |
| <a id="skill-7031"></a>7031 | 离间 | [ 主动 ]60%几率使1个敌人伤害其队友或城墙 | `/records/23/value/node_records/32/node/attributes/Description` |
| <a id="skill-7032"></a>7032 | 连闪 | [ 主动 ]对1个敌人释放连环闪电，造成500点真实伤害并连锁其队友（连锁伤害加成300%） | `/records/23/value/node_records/33/node/attributes/Description` |
| <a id="skill-7033"></a>7033 | 七步 | [ 被动 ]被物理攻击时最多只承受1000点伤害 | `/records/23/value/node_records/34/node/attributes/Description` |
| <a id="skill-8020"></a>8020 | 召从 | [ 主动 ]召唤典韦、张郃、夏侯霸、青州兵其中1个在场上协助战斗（该技能不可复制） | `/records/23/value/node_records/35/node/attributes/Description` |

本頁共12個BossInfo→主卡映射、8個不同主卡ID及36個不同Skills_5引用ID。Name為空的ID為3404、6007、3445、7045；Description為空的ID為3404、6007、3445、7045，均未補名或補效果。其餘8筆原批次技能只在原批次44筆索引中依來源保留，本頁不因未列出而刪除原資料。
