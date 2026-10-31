# 魔王與軍團邪神：0.43.3包內快照

更新日期：2026-10-31（Asia/Taipei）。本批是 **Reported／packaged_not_live** 的公開客戶端靜態資料，不是現行活動規則或魔王實戰紀錄。沒有新增Verified、戰鬥觀測或可執行規則。

## 來源與原始bytes

四份XML取自本地APKFab鏡像XAPK內的 `org.longs.cardgame.google.apk`，不是直接由Google Play下載。既有收據驗證了五個APK的簽章與共同證書，但官方Google渠道公鑰仍未知，且該證書與longs參照不同；鏡像hash一致不能證明官方發行者身分。本步核對容器雜湊、外層ZIP CRC及指定member的CRC，沒有重跑aapt或簽章工具。

- [本批凍結清單](../evidence/client-resources/boss-google-0.43.3/manifest.json)：原容器大小／SHA-256、CRC、逐檔bytes／行數／SHA-256、Google／TapTap逐bytes比較及來源限制。
- [既有國際客戶端來源收據](../evidence/international-client-0433-20261030.json)：鏡像取得方式、APK身分與簽章信任界線。原Google／TapTap來源身分保持分開。
- [正式sources](../data/sources/boss-packaged-20261031.json)、[Reported斷言](../data/claims/boss-packaged-20261031.json)、[模式與魔王候選實體](../data/entities/boss-20261031.json)。

Google XAPK SHA-256為 `19b6b7761f113ae575a375f10083925762fd3a49c1b4b6908c849b54b27f720c`；內層base APK為 `082593ddbad19ac18487e4481742200d4281ed2a09c8f007db69775c4525aae4`。TapTap參照APK為 `0c05a64c6ba69c3d0a0b8cda5eb160c3ad99c8c969ccfc463ef723f59fe2ce84`。完整安裝包仍留本機，不提交Git。

四份新XML的Google／TapTap原bytes均相同；其餘被引用的CardBaseInfo、CardSkill、help與TextStrings也逐bytes相同，因此共用既有TapTap凍結原檔，不改原兩批九份XML及manifest。APK基底版本固定為0.43.3／102，不改標成登入畫面的0.43.3.18；熱更新資源未凍結，伺服器及服務端規則版本未知。

| 本批原檔 | 行數 | bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `assets/config/CommonConfig.xml` | 135 | 4731 | `921a2f2c1ea969208454bb2b061f61b8a74e79842d991e4919a438219aab8f1a` |
| `assets/config/SpecialBossLevelInfo.xml` | 538 | 20188 | `3471c9ae13a066f88d77d9ac30f65eb20b8cc740c69282cca9dfac228e20756e` |
| `assets/config/GuildBossLevelInfo.xml` | 134 | 4552 | `ff249a6094849f2caa064804b84c8ade26d01249a97d9be4a2340623f9d37a22` |
| `assets/config/GuildConfig.xml` | 94 | 8809 | `aea95f9c823dc7a1972381e5966c4b9ae995e0f1eced9a82642b7bfbaa2fae44` |

四份XML保留ZIP member原始bytes，`.gitattributes`只對本批新目錄套用`-text`，避免Git換行轉換。JSON與本文為UTF-8無BOM。本批四檔不是既有`client_catalog --resources`九份資源契約的替代快照；可機讀查詢入口是本批正式claims與原始XML。

## 門檻、排程與計分文字

`CommonConfig.xml`第3–4行的開放等級註解及`Open`原屬性同時包含 `event="10"` 與 `boss="30"`；第107行是 `WorldBoss value="true"`。活動外門與魔王內門應分開核對，不能用外層10級提示替代魔王30的包內值。這些都只是靜態設定；軍團邪神實際角色／軍團等級門檻仍未知。`TextStrings.xml`的`BOSS_OPEN_LEVEL`及`GUILD_BOSS_OPEN_LEVEL`是帶`%d`／`{}`的模板，不填入推測數字。

舊help的「魔王入侵」七條原節點保留在`claim:boss-packaged:help-20261031`：週一至週六每天2輪、全服共享魔王血量、每輪10次、100傷害換1分、指定卡加分、週六24點按週總分排名；軍團邪神按軍團成員總分排名，文字另提最多30次擊殺獎勵。這些不是現行條文認證。

`SpecialBossLevelInfo.xml`第164–198行的原始節點另包含：

- `maxfight="10"`，單服週獎文字為週六24點，跨服日獎文字為每日24點。
- 12筆`BossLevel`：`10–15／18–23`、`34–39／42–47`、`58–63／66–71`、`82–87／90–95`、`106–111／114–119`、`130–135／138–143`；`reborn="10"`。
- 20筆`FightTest`的`price`原序列為前三筆`0`、其餘`25`。不能由此宣稱目前前三次免費，還須核對實機剩餘次數與費用確認窗。
- 完整`SlayReward`、`Reward`、`WeekReward`與`GlobalReward`獎表，包含原屬性、值及順序；獎勵列表不等於已領取或實得。

JSON不替starttime／endtime／reborn解碼單位、週起點、時區或端點，不把5／8的`effectParam`自動換算成百分比。全服共享HP會同時受其他玩家影響，前後HP差不能直接當作個人傷害。

## 六組魔王與兩組邪神候選

名稱欄保留原配置文字，BossInfo ID與Card ID是不同命名空間。

| 包內魔王 | BossInfo ID | 主卡Card ID／Battle中等級 | BossInfo.baseHP | BossInfo起始行 |
| --- | --- | --- | --- | --- |
| 魔*诸葛果 | 1000／1010 | 582／583，Lv70、star=5 | 1000000000 | 4／13 |
| 魔*王平 | 1001／1011 | 594，Lv90、star=5 | 2000000000 | 22／38 |
| 魔*花曼 | 1002／1012 | 595，Lv60、star=5 | 1000000000 | 56／72 |
| 魔*辛宪英 | 1003／1013 | 588／589，Lv70、star=5 | 1000000000 | 88／100 |
| 魔*法正 | 1004／1014 | 593，Lv100／150、star=5 | 1000000000 | 112／128 |
| 魔*曹植 | 1005／1015 | 592，Lv120／150、star=5 | 1000000000 | 142／152 |

六組的原`limitTurn`均為`40`，`effectParam`兩組分別為`5`／`8`；具體Battle、StrategyID／StrategyLevel、AI及有序Card／ins／rune字串全部在各組`packaged_boss_info_nodes`中。王平、花曼、法正含禁用卡節點；特效勢力／性別及指定卡也按原節點保存，不猜加分涵蓋範圍或重疊計算。

`GuildBossLevelInfo.xml`第4–20行另列董白1100（主卡585，Lv80、star=5）與張遼1101（主卡586加四張587，Lv80）。兩者原`limitTurn="40"`、`baseHP="500000000"`、`effectParam="3"`；第24行寫軍團成員總分、每天23點結算，第25–26行排程原值為132–143／156–167。軍團邪神與dailyboss的編成、排程、加成、排行及獎表保持分開；也不能與`GuildInstanceLevelInfo.xml`的軍團副本混用。

`GuildConfig.xml`第76–92行另有「魔王加成」福利，描述從+11%至+35%，原`value`／`vice`／`chairman`全部保留。`unlock="4"`是福利節點的原欄，不能當作邪神活動或角色等級門檻；實際適用範圍及與特效卡的疊加仍未知。

10筆主卡原CardBaseInfo節點及其44筆精確ID技能記錄已保存。`Skills_1`至`Skills_5`、Skill ID、Prototype／Effect／param及有序子節點維持原值；不新增UI正式技能ID，也不把這些資料當可執行的技能公式。空缺或未解語義保留未知。

所有新實體的`official_id`皆為null；兩個mode及八個general只是包內配置的研究候選。ID前綴`general:boss-packaged:`與持有武將／一般同名卡分開，沒有建立研究帳號持有實例。卡表中的被封印頭像／經驗卡亦不與戰鬥配置主卡合併。

`CardBaseInfo.HP`、`BossInfo.baseHP`與`Battle.HP`並非同一欄位。例如王平Card594的HP為1000000000，而BossInfo的baseHP為2000000000；本批分別照錄，不自行決定哪一個是實戰生命。0.42.0與0.43.3中部分同ID魔王HP不同，不能混版或按ID推算發布順序。

## 可機讀資料與尚缺證據

本批新增8個來源、24項Reported斷言及10個候選實體。每項value標示`evidence_scope="packaged_not_live"`，並帶resource、node_path、line_start及原節點；節點使用`tag/attributes/text/tail/children`，屬性維持字串，children陣列保留原順序，註解以`#comment`保存。原XML的byte hash是最終校對依據。`claim:boss-packaged:referenced-skills-20261031`另保留引用順序、精確ID及未解析引用清單；目前44個唯一引用皆能精確找到原記錄，沒有修剪或近似匹配。

現行仍需：入口完整門檻、伺服器時間與當輪排程、規則全文、魔王名稱／卡面、剩餘HP及回合限制、挑戰／試打餘次與費用、特效／禁用卡、軍團福利、戰前完整編隊，以及至少一段連續開戰至結果的免費試打或正式挑戰。兩種戰鬥須明確分開，結果記總傷害／總積分與前後資源／次數，不能只拿獎表或共享HP差當實得與個人輸出。

`python -m sanguo validate`只檢查資料結構及引用；原節點與凍結檔的回讀比對只檢查派生資料完整性。這些軟體檢查不驗證魔王的現行門檻、計分、技能、回合結算或勝負規則，正式模擬仍受既有Unknown規則阻擋。
