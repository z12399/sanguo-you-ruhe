# B層：歷史server軸與接收端子計量

2026-11-01起，B的可觀測驗收另依[黑箱契約](native-encounter-blackbox.md)分開逐關與群規則推廣，不要求server原始碼。逐關目前3／972、0／20，群規則推廣仍0／972、0／20；接受群規則0／25。本頁保存原20項來源及**歷史server內部軸0／972 legacy、0／20 boss／mode**，目前沒有該server來源，不再將它作唯一的B終點。給定完整response的client context另為**6／20**；六筆均屬原20，不能算作server產生器完成。FirstBattle的本地XML producer另列，既不在972亦不在20。

| 原20來源 | 真XML ID | 指定callback／必要server輸入 | client context | server producer |
| --- | --- | --- | --- | --- |
| `encounter:GuildBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[1]/Battle[1]` | 1100 | `guild_boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:GuildBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[2]/Battle[1]` | 1101 | `guild_boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[1]/Battle[1]` | 1100 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[2]/Battle[1]` | 1101 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[3]/Battle[1]` | 1102 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[4]/Battle[1]` | 1103 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[5]/Battle[1]` | 1104 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:GuildInstanceLevelInfo:/GuildInstanceLevelInfo[1]/LevelInfo[6]/Battle[1]` | 1105 | `guild_instance_start`：完整BP/Card/Strategy/RNG及三int必填 | 已閉合給定response子域 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[1]/Battle[1]` | 1000 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[2]/Battle[1]` | 1010 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[3]/Battle[1]` | 1001 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[4]/Battle[1]` | 1011 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[5]/Battle[1]` | 1002 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[6]/Battle[1]` | 1012 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[7]/Battle[1]` | 1003 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[8]/Battle[1]` | 1013 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[9]/Battle[1]` | 1004 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[10]/Battle[1]` | 1014 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[11]/Battle[1]` | 1005 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |
| `encounter:SpecialBossLevelInfo:/SpecialBossLevelInfo[1]/BossInfoList[1]/BossInfo[12]/Battle[1]` | 1015 | `boss_start`：完整BP/Card/Strategy/RNG及三int必填 | 時鐘／config context未閉合 | 未閉合 |

兩個manifest各20身分逐項相符；候選XML／配置值仍分版本保留。詳見[正式對照JSON](../models/encounter-producer-closure-20261101.json)每列完整manifest與XML bytes／hash。

本頁原server軸的閉合要求真正producer內部輸入到runtime輸出、缺省／來源欄／模式覆寫與差分。新黑箱軸則以事前規則／來源對實收combat投影驗收，不能把兩個定義混為同一計數。原helper成功、原response codec及人工對局都不能代替未知server生成；下一有限manager／clock probe也不預先承諾主分子必定增加。

此檔只做純檔案來源對照，沒有新VM、UI、ADB、帳號或Git操作。

原清單身分、兩版XML及主分子定義的[獨立來源審核](../evidence/native-encounter-producer-closure-review-20261101.json)已通。原表只作來源盤點，沒有將未完成的manager／時鐘實驗提前納入；後續各批按其版本另記。

## 最新逐關軸：Story2／3／4

[底帳v2](../models/encounter-blackbox-acceptance-20261101-v2.json)保存三個指定runtime selector的來源／初始投影接受。新3／4各38raw、8卡42技能、原firstTrue1exec與整CP經真正actualpeer接受；算法5c59e13全文回讀早於單Start。只閉合所列初始投影，群規則、server內部軸、完整B／G與20個boss/mode不升，來源限制見[說明](native-story34-source-acceptance.md)。

## 必要欄位子域：DailyBoss快取與normal限制

[當頁source](native-daily-boss-cache-source.md)提供cached1000／40與normal12列逐40，但cache可能next，沒有active／callback／server接受或整場投影。正常callback支援域80是條件推導，初始化tuple／mode／strategy gate／實收敵Card未由此補齊，所以boss主分子仍0／20；逐關3／972與群0／25保持。

## 必要欄位子域：GuildBoss快取與guild限制

[Guild當頁](native-guild-boss-cache-source.md)已讀cached1101／40及guild兩列各40；UI真正Guild selector與戰鬥normal callback來源另列，尚未取得真response／tuple／mode／兵法gate。讀cache不代表該boss active，也不由40推80或接受模式：B逐關3／972、boss0／20、群0／25保持。
