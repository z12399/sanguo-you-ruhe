# 原生證據子條款與統一查詢

目前預設為**Query11**：readable-v10／immutable-v11 delta／最外玩家輸入v6，11族含新增235懼魔，原包307／快取310、聯集311。`prototype 235`、`skill 7006`可查完整選定規格；7071僅快取版本接受，原包仍Unknown／null。9條native_confirmed、29項正式Unknown及原成本來源不變。舊Query10段落保持歷史口徑，詳見[當前整合](accepted-readable-query.md)。

當前[Query10](accepted-readable-query.md)已接入十族40／55／62／64／95／203／206／207／240／334，原包303／快取305、聯集306個精確SkillID；預設最外binding-v5。98正式回歸、16 fresh及13 CLI通過；以下兩族及29ID段落保留其歷史來源時期。魔王與軍團邪神為[現行研究焦點](boss-focus.md)，條件性持有卡分析不再等待全部125族／972關。

日期：2026-11-01。本入口可查有來源的規則子條款、卡牌與技能、匿名持有快照及取得候選，不執行對局或讀取帳號。正式29項規則仍為`Unknown`、value仍為`null`；九項`native_confirmed`只是一個獨立、受版本與範圍限制的證據軸，沒有將整項問題改為Verified。

後續[完整可讀規格查詢](accepted-readable-query.md)已接入55／206兩族、精確29個選定SkillID與取得來源v8，新增`prototype`入口。預設CLI改用獨立extension bindings，原basebindings／九子條款及本頁原來源版本保留；`accepted_readable`是另一個範圍標記，不能當整項正式規則Verified。以下原生子條款與輸出限制仍適用。

## 直接使用

在專案根目錄執行，只需Python標準函式庫與專案已有JSON／XML；不需unicorn或本機ELF：

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query ui_round 11
python -m sanguo.query rule rule:victory
python -m sanguo.query card 38 --star 5
python -m sanguo.query skill 2201
python -m sanguo.query name 左慈
python -m sanguo.query status 附身
python -m unittest discover -s tests -p test_evidence_query.py -v
```

`--output`只接受本專案`outputs/`下已有父目錄中的新檔；已有結果與正式data都不能覆寫。`--manifest`可切換指定配置版本。API為`NativeEvidenceLayer.rule(rule_id)`及`GameQuery.query(kind, identifier)`，kind包含card／skill／rule／enemy／name／status／ui_round。

## 九項有界子條款

|父規則|本版已接內容|
|---|---|
|victory|deck／field／hand三區同空且不計墓地；end-phase判定覆寫順序；立即playerDie；五個獨立結果旗標|
|round_boundaries|phase跳表與單方半回合；UI回合`ceil(nativeTurn/2)`；既有hand等待先遞減再抽新卡|
|round_limit|預設80內部turn；原生setter接受0..180、超界忽略；不混成host的1..180允許域|
|entry_timing／skill_trigger|Skill2201神速的已測等待／選取／立即入場子域，不擴成Prototype62全族或所有抑制／重入場互動|

完整內容在[九條模型](../models/native-rule-subclauses-0433-20261101-v1.json)，來源綁定在[查詢bindings](../models/native-query-bindings-20261101-v1.json)。原始證據為[判勝／回合](native-victory.md)與[神速](native-haste.md)。每條保留父規則ID、方法類別、平台／版本、ELF SHA、配置manifest、原收據SHA、JSON pointer或唯一原文摘錄、完整函數VA／bytes hash，以及未驗範圍。

value直接取來源子物件，不自行補數值或公式；讀取時核對來源bytes/hash、所選值與函數紀錄。靜態原生、UI consumer與有界原生回歸分開。程式scope是Google Android0.43.3／102凍結原生碼；更新快取另綁manifest，不代表目前server或熱更新程式等價。

## 查詢能回答什麼

UI內部turn11回6，80回40；此計算入口只開放0..180，避免外推signed32溢位。判勝查詢同時返回正式Unknown原記錄與四個原生子條款，`whole_rule_native_confirmed`仍為false。

卡牌查詢串連精確CardID、指定星組原SkillID與配置、已綁原生子條款、匿名持有及取得來源。Card38在2026-10-31快照有兩個匿名實例，不代表此刻仍持有。原包配置不能直接套用快取持有快照，會回版本不符的Unknown。Skills_N只是原配置星組，不冒充含hidden constructor、skin、裝備及動態複製的完整effective技能向量。

取得來源使用[已審v6](../models/saturday-boss-acquisition-20261101-v6.json)。Card與CardPiece分域，raw float32及bits保留而不轉server掉率；提示、cached候選、顯示row、免費取得及當下可買性分開。例如Card65王越可查到cached整卡offer2／3／4；2888活動窗過期只是原client filter與採集日曆上下文的派生，沒有實測guest時鐘、時區或server拒絕，也不推付費獨占。

名稱查詢只列候選。左慈回64／732／736／737／738五個配置，不自動挑ID；即使只有一個同名，實物綁定仍需typed來源。一般敵方查詢使用既有`encounter:LevelInfo:...`等身分，保留raw overrides，不以同名玩家卡生成敵卡，也不取代原生producer能力檢查。

未綁的狀態與效果返回具體Unknown；「附身」不以化身、複製或相近名稱代替。2201已有本版有界神速證據，738即使同Prototype也不自動取得它的驗收。完整狀態／抗性索引、effective技能向量、各模式敵Card producer及server抽樣仍未齊備。

## 驗證與界線

正式`tests/test_evidence_query.py`包含13項純測試：來源值／SHA／函數紀錄及scope篡改、重複JSON與非有限值、ID型別與星級、同族不升格、不同版本、重名不選ID、Card／CardPiece分域、CLI拒覆寫及正式資料前後hash不變。正式-module實問與新執行指紋另存本機收據，未回標ignored v2／v3的歷史答案。

獨立loader沒有加入既有`data.py`的status或catalog種類；九條模型存`models/`，不混進`load_dataset`遞迴範圍。主CLI、readiness、simulate gate、正式29Unknown與完整A–H驗收均不變。後續只能對有來源的精確子域新增版本，不能因handler存在、constructor成功或部分配置跑完而提升整族。

## 八族歷史時期：334與不可變v8（2026-11-01）

該時期預設使用`observed-player-inputs-bindings-20261101-v3.json`，串`native-readable-query-bindings-20261101-v7.json`及不可變接受底帳v8；接受40／55／62／64／206／207／240／334，253原包／256快取、聯集256。新增334兩版各725／757／2826／2929；名稱／空描述不合併其他Skill。6300原包203／快取93在本時期仍回原C7的Unknown／null，不能因同字描述偷提升。

實際formal18＋23、兩個沒有ignored／ELF／optional VM來源的fresh各6問、13個真正module CLI通過。原18錯oracle及fresh錯oracle的失敗／完整來源保留，僅修測試期待Unknown物件，原Domain以外舊API／成本provider保持。後繼resume只執行尚未通的fresh／CLI，不重41或native。舊outer-v2在新完整Domain下應fingerprint拒絕，C7歷史baseline用readable-v6與原成本DATAprovider。詳見[整合收據](../evidence/full-model-prototype334-query8-integration-20261101.json)。

## 九族目前來源：203與不可變v9（2026-11-01）

目前預設outer-player-v4串readable-v8與immutable-v9；40／55／62／64／203／206／207／240／334共九族。原包281／快取283、聯集284；203的6300僅原包接受，快取實際屬93，會回Unknown物件且value=null。ledger的selected域按自己的完整manifest ref核對，再按當版row分流；跨版本同ID合法，同版本歸兩接受族仍拒絕，不以union偷補當版。

Domain保留C8完整64565B前綴；facade的manifest域檢查／碰撞／分流修正經獨立source審核。80項正式current測試分18＋18＋21及成本23，兩fresh各6問；13個真正`python -m sanguo.query`完成10答3拒。原runner末尾僅host相對路徑ValueError未寫result，獨立逐raw確認答案完整後以saved彙整採用，沒有偽改原退出或重跑13。CLI未注入syscall audit，不把先前fresh的0forbidden冒成本次CLItelemetry。詳細來源／失敗／審核見[整合](../evidence/full-model-prototype203-query9-integration-20261101.json)。
