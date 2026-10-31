# 完整selected規格與當期來源查詢

正式純查詢入口為 `python -m sanguo.query`，API是 `sanguo.readable_query.ReadableGameQuery`；[來源bindings](../models/native-readable-query-bindings-20261101-v1.json)另外綁定[兩族驗收ledger](../models/prototype-readable-acceptance-20261101.json)、[C55規格](../models/prototype55-readable-spec-0433-v1.json)、[C206規格](../models/prototype206-readable-spec-0433-v1.json)與[取得來源v8](../models/saturday-boss-acquisition-20261101-v8.json)。原[九項規則子條款](evidence-query.md)仍是獨立證據軸，沒有修改正式29項Unknown/null。

實作從已審草稿逐byte提升；bindings只改正式提升說明，tests改正式import／ROOT／bindings定位。本包草稿的001／002實作、第一個CLI答案與14項純測試時期保持原樣；草稿003的16項純測試及9個實問亦不回標成正式路徑新執行。正式提升另有新的純測試與CLI驗收時期；沒有原生VM、網路、UI、帳號或Git操作。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 55
python -m sanguo.query prototype 206
python -m sanguo.query skill 2063
python -m sanguo.query skill 900
python -m sanguo.query card 65
python -m sanguo.query skill 2200
python -m unittest discover -s tests -p test_readable_query.py -v
```

## 兩個完整selected-family

`prototype 55`及`prototype 206`返回正式來源模型的完整內容，status為`accepted_readable`。這是C層的兩個精確selected-family驗收，分母125，並非整個遊戲或所有runtime組合通過。Skill查詢只對55的18個ID、206的11個ID列相同標記；完整attrs與有序param子節點亦須吻合，不因同Prototype、factory或exec存在而泛化。

兩份固定配置manifest均可查：原包`dabf62…b149`與更新快取候選`ab0012…bfaf`，原生ELF固定`31ee9c…1e4a`。兩份獨立完整審核明示這兩個來源，loader亦逐筆核對各版本全部29列，保留原model的primary manifest和額外review來源，不回寫歷史模型。第三份manifest／不同ELF不繼承；不在selected表內的同族ID仍Unknown。Skill900沿原生first-key選取為Prototype58；不把raw第二列的Prototype66當selected，更不能取得55／206的驗收。

其他123族明示未完整驗收。`prototype 207`保留Unknown，即使已有局部實驗。`skill 2200`可以查到有源銘文顯示名稱與配置，完整可讀效果仍Unknown。原9項native_confirmed規則子條款與29正式Unknown/null保持獨立，未被這個新標記覆蓋。

## 當期來源與銘文名字

bindings接正式v8來源模型`models/saturday-boss-acquisition-20261101-v8.json`，原v6仍作base query歷史來源，envelope明列extension override。Card65回報本次寶庫的CardPiece×10；不是整卡、已獲得、免費或可保證下次抽到。Card7回報較早普通商店Card6的Lv1★1 descriptor，不當作取得實例。每列帶來源快照／採集窗／mode／價格；當下是否仍有貨、server抽樣、完整未來池、概率與具體取得總成本仍Unknown。

v8的7個正銘文ID只因真正`GeneralRewardInfo+90 → getSkillConfig`consumer而可接回配置Name／Description／參數。查詢帶原consumer收據，並不因此將Description文字升為原生效果驗收。ID0沒有固定SkillID；本入口也不把0當一般SkillID去查。正式v8內部的歷史locator保持原樣，正式promotion映射另由來源收據保留。

## 純測試與正式提升

最終16項純測試涵蓋兩manifest完整規格／精確SkillID、未選同族、900影子、第三版本／錯ELF、配置attrs／params改變、source hash與獨立review錯配、部分族及ledger漏綁、9子條款／29Unknown不變、Card與CardPiece、名字接點不升效果、返回值不污染來源、拒未使用選項、CLI拒覆寫／正式data路徑，以及空parent來源清單不能繞過指紋。草稿003的16項純測試全通，13.834秒；正式提升另跑16項，12.298秒，並完成10個正式CLI實問／拒絕案例。兩個執行時期各自保留來源及收據，沒有回標或為文字修正重跑。查詢實例只讀本機來源，不需libMyGame.so或Unicorn。

正式提升新增`src/sanguo/readable_query.py`、獨立bindings、正式16項純測試與本頁；既有`query.py`只換新class import、加入prototype整數選項及選用新bindings。舊`query_facade.GameQuery`保留v1父類，`native_evidence.py`、base bindings、data、主CLI與readiness原樣。正式來源／路徑／CLI與bindings時期另存收據，未將草稿答案回標為正式新版執行。
