# Story3／4：兩個事前來源案例接受

這是當次Google國際服／固定runtime-cache profile的初始投影驗收，不是完整戰鬥、積分或G。Story2原接受案例完整保留；新增Story3與Story4各1例，B逐關由1／972經Story3-only候選2／972，合併為[底帳v2](../models/encounter-blackbox-acceptance-20261101-v2.json)的3／972。中間候選未被改稱正式發布時期，Story1原一步失敗與v3事後校準也不改。

|案例／ordinal0|raw比較|初始化卡／有序技能槽|每pass原execTurn到firstTrue|完整CP|
|---|---:|---:|---:|---|
|Story2／桃園結義（既有）|12|13／61|5|既有1次，不重跑|
|Story3／人公將軍|38|8／42|1|1次，整份run相等|
|Story4／地公將軍|38|8／42|1|1次，整份run相等|

[兩關完整期待](../models/story34-heldout-expectations-20261101-v1.json)、[新規範](native-story34-source-plan.md)與原UI firstTrue循環在5c59e13完成全文回讀後才各單Start。發布回讀早Story3的Start56.898128秒、早Story4的Start1892.264931秒；兩關之間rule／期待與31個來源subject均未改。兩張 NPC 卡各 13 個非 UID 欄位、BP、兵法、Special 及出生／技能投影由固定 XML 與規則產生；玩家、匿名UID關係／0、RNG256／位置、時間、opaque與原commands明列外生。反事實更改實收敵方Card／BP／strategy／Special，不改送入原生核心的機制輸入。

每關只有main＋整configCP，兩pass均在原ExtraStarted第一次true後立即停，不搜尋phase或多補一步；各兩份view與全部已解state、技能順序／null政策、rawcurrentcountry、AT／HP／base／max／wait／position、城牆、max80與完整回查都相等。兩關body均910B，摘要及回查鏈一致；未重讀私人body，不聲稱完整VM／隊列／skillinternal／isSameCountry或Dialog UI相等。原 phase0 literal 仍為 null。缺漏養成欄補零、空兵法及 AI 到 gate7 沿用事前凍結的 training 假說；這兩例的吻合不證明 server 全域預設。

Story4基線在布陣popup的Battle讀取保留scene_node_budget_exceeded／無state，wholefence的allviews仍false；原凍結binder只要求已先保存的Replay／context穩定pair。關閉popup後沒有換牌組或新baseline重採，亦未改reader／budget。Root最初Start067的host比較漏state而KeyError，發生在任何save／ADB／Start之前；068僅改state key後才是唯一遊戲Start。這兩件都不改稱原觀測成功。新舊敵機制真正改變、context、單次Start及後來完整Battle／overlay／兩fence構成有界同事件關聯，不冒rawpacket／原子／ABA／session認證。

## 成本與後續UI另記

|Root後窗觀察|剩餘次數|XP變化|AP淨變化（含被動恢復）|實際AP扣額|
|---|---|---:|---:|---|
|[Story3](../evidence/story3-source-acceptance-20261101/post-UI-cost-observation.json)|10→9|+282|107→108，net+1|null／未知|
|[Story4](../evidence/story4-source-acceptance-20261101/post-UI-cost-observation.json)|10→9|+282|108→106，net−2|null／未知|

兩次當頁報價均3AP，不能把含自然恢復的淨值當實扣。後續對話、既有本場Auto與返回詳情在初始source／有限native採集之後，沒有第二Start；這些Root公共UI收據不是本審核直接看圖，也不產生G／完整終局驗收。私人原圖與hash不在這批。

[Story3獨立審核](../evidence/story3-source-acceptance-20261101/independent-source-result-review.json)與[Story4獨立審核](../evidence/story4-source-acceptance-20261101/independent-source-result-review.json)各只批准指定runtime selector。兩份[Story3來源archive](../evidence/native-story3-source-acceptance-archive-20261101.json)／[Story4來源archive](../evidence/native-story4-source-acceptance-archive-20261101.json)保原host失敗、原false／0與exactalias時期。

群仍0／25、群推廣0；472同語法成員的明示兵法、Victory、養成／裝備與高level等分支未全閉合。server內部0／972及0／20、給定response的6／20、完整B／G及A–H狀態不由兩例自動升格。C與query由另批證據決定，這批不加C族或改query。
