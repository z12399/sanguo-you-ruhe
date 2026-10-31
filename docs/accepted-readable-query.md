# 完整selected規格與當期來源查詢

目前`python -m sanguo.query`使用[bindings-v2](../models/native-readable-query-bindings-20261101-v2.json)，固定綁定[immutable ledger-v3](../models/prototype-readable-acceptance-20261101-v3.json)、[C55](../models/prototype55-readable-spec-0433-v1.json)、[C206](../models/prototype206-readable-spec-0433-v1.json)、[C207](../models/prototype207-readable-spec-0433-v1.json)及原[取得來源v8](../models/saturday-boss-acquisition-20261101-v8.json)。C層是3／125個完整selected-family；精確SkillID為18＋11＋48＝77。這不改[9項native_confirmed子條款](evidence-query.md)，亦不改29項正式Unknown/null；三者是不同證據單位。

## query3的精確來源範圍

兩固定manifest各77個selected ID可查`accepted_readable`：原包`dabf62…b149`、快取候選`ab0012…bfaf`，原生ELF固定`31ee9c…1e4a`。每個ID必須同時匹配完整attributes與原順序param子節點；相同Prototype的新ID、第三manifest、錯ELF均不繼承。其他122族仍Unknown，包括本入口尚未綁定的C64；不能將其原包52／快取54的範圍硬湊成相同。

C207的獨立peer原格式沒有`verdict`，loader只對精確207 kind／status／int207／true fullflag與同名12項criteria逐項接受，要求mechanism_evidence_sufficient=true、accepted_complete_selected_scope及無blocker，原proof SHA仍須吻合。其source rows保留GameCatalog的id／children；只做canonical ASCII十進位ID、attributes.ID／Prototype／raw prototype與children型別核對，再附內部identity alias以供原有逐值比對。原source與全部raw欄不改，Python effect的uncompiled欄也不被重新命名為已編譯。55／206原分支不變。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 207
python -m sanguo.query skill 91
python -m sanguo.query skill 7033 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m sanguo.query prototype 64
python -m sanguo.query skill 900
python -m sanguo.query card 65
python -m unittest discover -s tests -p test_readable_query.py -v
```

900仍是選中Proto58，不是影子66或已接受族；2200可顯示有源名字／配置，不升效果。Card65的寶庫CardPiece×10仍是當時typed描述，不是整卡、已獲得、免費或下次保證；Card與CardPiece、兩個採集窗及價格來源保持分開。

## query3的正式執行時期

草稿test005的16項為7.977秒，獨立peer另核7.823秒；正式提升另跑16項，**9.187秒**，並以真正`python -m sanguo.query`完成11次child CLI（8答案、3個拒絕），包含兩版prototype207、精確91／7033、未知64、900影子、2200、Card65，以及拒覆寫／拒寫data／拒不用的star。正式16項逐查兩版各77 IDs及全部122 Unknown族，並涵蓋id／attrs／非canonical／錯family shape／param改值與順序、peer flag／status／criteria／blocker、source／review置換與第三版本守門。

新fresh composition使用正式module／bindings，兩版各查prototype207、91、900、2200、Card65；ignored讀取、ELF、optionalVM、VM constructor、process／network嘗試全0。正式parent／basebindings／native_evidence／query_facade／v8／9子條款／data／主CLI與readiness均不動，沒有新VM或native矩陣重跑。

兩次0-test schema preflight、一次較早拒絕點的錯測試預期，以及草稿CLI相對import／被擋下的optional cache probe均保留，沒有回標成功。正式module是已審draft003 exact bytes；CLI只把default binding v1改v2，tests只衍生必要formal locator。文件在正式功能測試後加入本段，再做來源／編碼／link QA，不把文件組裝時間當功能執行時間。

## query2歷史與鏡像檔名

v1 binding及query2舊module／CLI／tests／本頁原文與72ed ledger逐bytes保留。舊版的2／125、29 selected IDs、16pure／12.298秒與10 CLI屬原時期，不是本次77 IDs的驗收。query2的精確版本為`1c8285359b1520a10e59ff1d536a4e2437d08845`；其ledger hash是`72ed3ca9…459555`。下列原文中的current-ledger連結只是當時locator，未來該鏡像改成3族時不能讓v1忽略hash，應以該舊commit／hash還原歷史。新v2另綁immutable `392874ad…925cc`，不受current鏡像後續改動影響。

<details>
<summary>query2原文，保持當時內容與執行數字</summary>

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

</details>
