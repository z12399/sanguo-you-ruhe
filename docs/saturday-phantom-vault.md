# 幻境商店與寶庫：當期取得來源v8

2026-11-01（Asia/Taipei）。本頁接續[週六取得來源v6](saturday-boss-acquisition.md)，保留其中勢力包139整卡／40共用卡魂與V6方案的原來源及條件。新資料只補一次幻境當期商店／寶庫與銘文名稱接點；使用者2026-11-01後續已明確確認「寶庫」即本頁幻境寶庫；原v8來源時期不回寫，完整未來池仍Unknown。

[完整來源模型v8](../models/saturday-boss-acquisition-20261101-v8.json)嵌入192個配置身份、九份原cached offer、當期商品型別與兩版本技能配置。[原v8來源清單](../evidence/full-model-acquisition-v8-source-manifest-20261101.json)保留作者原始路徑／雜湊；正式提升採原bytes，內部歷史locator未重寫，也沒有重新採集或重新執行原生戰鬥。

整卡、卡魂、銘文保持三種型別。下表的級／星來自Card6 reward descriptor，並非已抽得的實例；CardPiece16只表示卡魂數量，不代表已集滿或已合成。配置Rare、最高星與基礎統率是模板欄位，不是來源掉率或已取得養成值。配置名稱保留原字，商品／reward索引從0起算。

普通每轉150元寶、寶庫每轉600元寶、刷新確認2000元寶。root的30次普通轉動UI觀測合計gross4500元寶，這輪財富0→100；入庫前後兩份typed來源是mode0／100→mode1／0。這是一次有限觀測，不是保證下輪仍花4500、固定財富增量、免費資源收入或指定卡的期望成本。這份寶庫快照前未抽取或刷新寶庫，沒有取得其中任何物品的回執。

## 較早普通商店快照

來源：[普通商店穩定快照](../evidence/live-phantom-slotshop-normal-20261101.json)；mode=0，12商品／12有效顯示。普通每轉150、寶庫每轉600、刷新確認2000元寶。只列本次來源，不延伸未來完整池。

|商品／reward|型別|ID／配置名稱|數量|來源級／星|配置Rare／最高星／統率|
|---|---|---|---:|---|---|
|0／0|CardPiece（type16）|80／法正|1|—|4／5／19|
|1／0|CardPiece（type16）|64／左慈|1|—|4／5／20|
|2／0|Card（type6）|7／王异|1|1／1|4／5／19|
|3／0|Card（type6）|121／张宝|1|1／1|3／4／14|
|4／0|Card（type6）|100／夏侯惇|1|1／1|3／4／14|
|5／0|Unknown（type1）|Unknown|Unknown|—|—|
|6／0|Inscription（type15）|0／混沌（固定技能Unknown）|5|—|—|
|7／0|Unknown（type14）|Unknown|Unknown|—|—|
|8／0|Inscription（type15）|2018／虚弱4|1|—|—|
|9／0|Inscription（type15）|2122／复仇3|1|—|—|
|10／0|Unknown（type1）|Unknown|Unknown|—|—|
|11／0|Inscription（type15）|2200／豪气|1|—|—|

此快照有效整卡CardIDs：7、100、121。

有效卡魂CardIDs：64、80。

## 本次寶庫快照

來源：[寶庫穩定快照](../evidence/live-phantom-slotshop-vault-20261101.json)；mode=1，12商品／12有效顯示。普通每轉150、寶庫每轉600、刷新確認2000元寶。只列本次來源，不延伸未來完整池。

|商品／reward|型別|ID／配置名稱|數量|來源級／星|配置Rare／最高星／統率|
|---|---|---|---:|---|---|
|0／0|CardPiece（type16）|70／宋朝|10|—|4／5／21|
|1／0|CardPiece（type16）|65／王越|10|—|4／5／21|
|2／0|CardPiece（type16）|75／南华|6|—|4／5／20|
|3／0|CardPiece（type16）|166／程昱|6|—|4／5／20|
|4／0|Inscription（type15）|2200／豪气|1|—|—|
|5／0|Unknown（type1）|Unknown|Unknown|—|—|
|6／0|Inscription（type15）|2204／背水|1|—|—|
|7／0|Inscription（type15）|2243／蓝瞳!|1|—|—|
|8／0|Inscription（type15）|2241／幻化!|1|—|—|
|9／0|Inscription（type15）|2250／朱雀!|1|—|—|
|10／0|Unknown（type18）|Unknown|Unknown|—|—|
|11／0|Inscription（type15）|2200／豪气|1|—|—|

此快照有效整卡CardIDs：[]（沒有type6列，不是未來寶庫無整卡）。

有效卡魂CardIDs：65、70、75、166。

## 銘文ID如何接回名稱與技能配置

[原生名稱consumer證據](../evidence/native-phantom-inscription-name-binding-20261101.json)保存四個完整函數、八個指令區段、四個literal與typed BL／PLT／GOT連結。GeneralRewardInfo.getRewardName的type15讀+90；非0 ID真正傳給ConfigManager.getSkillConfig，再讀回傳SkillConfig+0的Name。原loadSkillConfig把XML Name寫+0、Description寫+30、NE寫+18；因此這是有來源的型別綁定，並非看到相同數字便配成SkillID。

ID0另走INSCRIPTION_RANDOM_NAME，仍為混沌／隨機銘文，固定SkillID保持null。其餘名稱及說明如下；說明是配置原文去掉顯示標籤，不是本批對公式或實際效果的新驗收。

|Inscription ID|配置原名（保留原字）|Prototype|來源域|配置說明（原文去顯示標籤）|
|---:|---|---:|---|---|
|2018|虚弱4|7|普通商店|[ 主动 ]永久降低1个敌人100点攻击|
|2122|复仇3|58|普通商店|[ 降临 ]上场时自身增加攻击=180*己方墓地武将数量|
|2200|豪气|240|普通＋寶庫（寶庫兩格）|[ 特殊 ]抵抗持续掉血和斩杀、送还、减攻、缓步、吞噬、沉默、昏迷、封印、缴械类技能（镇魂、重伤效果除外）|
|2204|背水|57|本次寶庫|[ 被动 ]攻击敌方武将时自身每损失1%生命，则当前攻击提高1%|
|2241|幻化!|64|本次寶庫|[ 降临 ]上场时复制1个队友的当前生命和攻击（选择血量最高的目标，最多不超过自身5倍）|
|2243|蓝瞳!|65|本次寶庫|[ 特殊 ]每回合随机复制1个队友的主动技能（将缘、降临技除外）|
|2250|朱雀!|331|本次寶庫|[ 被动 ]50%几率吸收敌方武将的法术，并将吸收值的125%转化为攻击（对真实伤害无效）|

每個非0 ID的兩版本Inscription原屬性與完整selected SkillConfig／參數均嵌入模型。本批只驗名稱／配置接點，不宣告server已給獎、已裝備、可給任何指定卡或技能效果已通過實服驗收。寶庫兩格2200按原順序分別保留，未去重成一件商品。

## 來源範圍與審核

普通來源capture001為mode0，3940次讀取／107017B；寶庫來源capture010為mode1，3932次讀取／106937B。兩份都是已驗helper且關閉通道的穩定client view；兩次fence不等於原子快照，仍有ABA可能，也不能自行證明最新server批次。原capture003／008的torn均無state並保留，沒有改稱成功。

當期普通商店可見整卡7王异、100夏侯惇、121张宝；卡魂64左慈、80法正。當期寶庫可見卡魂65王越×10、70宋朝×10、75南华×6、166程昱×6。寶庫整卡清單[]只表示這一次沒有type6列，不是未來寶庫永遠無整卡。type1／14／18的未解payload依各快照保留Unknown，沒有按圖示或名稱補數字。

[v7獨立來源審核](../evidence/full-model-acquisition-v7-peer-20261101.json)核對當期型別、雙配置身份、192個原registry與v6其他域不變，另通過12項純測試；[v8獨立consumer審核](../evidence/full-model-acquisition-v8-peer-20261101.json)核對四個原函數、名稱／參數接點與窄delta，另通過4項純測試。正式提升只逐byte拷貝七份機器資料並衍生本頁，未重VM或把原執行epoch回標為正式路徑新跑。

完整未來商店／寶庫池、server抽樣與機率、實際獲得回執、合成卡魂需求、指定卡的總成本，以及免費／付費專屬性仍Unknown。財富條件與本次資源支出不代表零成本。root負責既有UI操作與採集，本次正式提升作者只處理離線來源與純資料；未新增實機、帳號、UI、ADB、VM或Git操作。

## 使用者澄清後的本次範圍（2026-11-01）

「寶庫」已確認為幻境寶庫，最新比較以[卡包與卡魂範圍](saturday-card-souls.md)為準：指定免費來源為幻境寶庫與勢力包；一般450作對照，勢力500十連／VIP1及V6活動2888／VIP6按原cached條件分列。10／30金券排除本次支出，歷史其他候選來源證據保留。普通與兩勢力包同40魂目標，V6另14且無交集；四張整卡差集仍只相對勢力整卡聯集，不把卡魂當四張。四卡原條件數值及評級不變，新的卡魂效用、合成需求、server概率與當期活動仍待驗。原v6/v8是歷史來源，未用新補充回寫。
