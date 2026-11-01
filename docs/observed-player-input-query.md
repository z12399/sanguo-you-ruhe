# 當次成本與普通玩家UI限制查詢

目前最外入口為[玩家輸入v6](../models/observed-player-inputs-bindings-20261101-v6.json)，沿用本頁338成本及UI限制來源，接readable-v10／immutable-v11 delta的11族查詢；App嚴格核8份共用實作（加入readable_ledger.py）。下列v1／六族及候選敘述保留原時期，不代表現在仍是預設版本；詳見[當前Query11](accepted-readable-query.md)。

目前`python -m sanguo.query card <CardID>`在原回覆旁提供`observed_current_cost`；`python -m sanguo.query player_constraints standard`提供同窗普通牌組UI限制。這是一個應用層composition，原六族facade／Domains與327持有、出生資料維持原bytes，原`GameQuery`別名亦保留相容；沒有新增逐族或遞迴wrapper。

正式[data binding](../models/observed-player-inputs-bindings-20261101-v1.json)綁[338卡成本來源](../evidence/live-player-current-cost-and-ui-limits-20261101.json)、[原getCost與整份CP](../evidence/native-player-current-cost-api-0433-20261101.json)、[真實例連結](../evidence/live-owned-current327-to338-20261101.json)及各獨立peer。每實例只按所選manifest的必要Card.cost／銘文或符文rare／Rune Prototype與507有序首參數核對；Common48B採實收，Unknown不補0。

普通166是成本上限，8是布陣UI槽位，7是繼續升階UI閾。它們不是貨幣、同時場上容量或卡牌硬等級。原API只執行過快取候選profile；原包必要欄相符不稱原包已重跑。327跨窗連結僅用已審真UID／全64B mapping，當前Card14除匿名UID外必須等舊來源；新增11出生屬另一原生批，不回標舊327，亦不作成本provider前置。

```powershell
$env:PYTHONPATH = 'src'
python -m sanguo.query card 109
python -m sanguo.query card 7 --star 1
python -m sanguo.query player_constraints standard
python -m sanguo.query card 109 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m unittest discover -s tests -p test_observed_player_inputs.py -v
```

正式binding只接受models內的公開JSON，解析後任何private父目錄皆於read前拒絕；sources只能是evidence／models公開根，不能藉symlink開私有來源。原API／獨立peer的無override、必要配置、輸入64B與guard、完整CP，以及identity真UID／全64B／實際私有join皆是硬守門，不以單個passed旗標代替。

來源為2026-10-31 21:19 UTC那一窗；原API覆蓋338＋338CP、187張銘文rare1–6、零Rune。所有權與裝備／全模式合法性、當前完整配置fresh、session、server皆未驗，`player_legal=null`、B主分子0；原capture歷史False不修改。沒有以這次正式提升新增任何VM或戰鬥。

正式locator／import／CLI提升有自己的23pure、兩版CLI與fresh QA，不把草稿測試回標成正式。下方兩份作者草稿保留原文字與當時的pending敘述；其中outputs路徑僅歷史source metadata，不是正式執行依賴。

<details>
<summary>候選003修正時期原文</summary>

# 當次成本查詢候選003：拒絕矛盾proof，不改有效資料

這是002的守門修正版，仍只在outputs。保留002所有原bytes與原19pure／CLI／fresh結果；獨立peer `review003.public.json`的93refs及19pure通過，但提出private父目錄與矛盾來源proof的反例，原002不回寫成通過。

新003在任何binding讀取前檢查解析後相對ROOT的**所有路徑段**，拒絕private父目錄；sources解析後仍須在evidence／models且沒有private段，友善symlink也不能另讀私有位置。負例只用read_bytes／local_path mock，沒有打開真私有檔。

原API的無override／必要配置passed、peer的來源Card64／guard／回執配對／無override／完整CP等明確條款改為硬守門。identity必須維持真UID＋全64B需求、原時期未重跑／未刷新，以及peer實際重做私有join；327個mapping的當前Card14除匿名UID外亦須逐欄等舊來源，拒絕「same64但level已改」的矛盾。原全部有效338成本、171＋94欄、API profile、327 mapping、原6族及old327不變。

23項新epoch純測通過，涵蓋peer具體反例、來源ref／解析路徑、signed32、零L9實收、同模板不同裝備局部Unknown、Rune507有序首參數及namespace。這些pure不增加任何原生Rune／7–9階或新戰鬥覆蓋。新CLI／fresh另記QA003；有效答案逐結構等002，只有候選binding與implementation fingerprint更新。

新11原生出生已由root另批完成，這個成本provider仍不以它為前置或把它回填到舊327時期。其餘介面、來源、profile及合法性界線與[002導讀](#候選文字與正式提升)相同；正式promotion尚待獨立delta及root授權。

</details>

<a id="候選文字與正式提升"></a>
<details>
<summary>候選002完整介面與範圍原文</summary>

# 當次成本／玩家UI限制：純資料查詢候選

這個候選已接 genuine 公用來源，但尚未提升正式CLI或推送。它保留六族查詢、37551B Domains、83e2 facade及原327持有／出生資料的原bytes，另由**單一應用composition**持有原查詢物件與一個純data provider。沒有新增逐族或遞迴wrapper，也沒有重跑原生API／對局。

`card <CardID>`原回覆不變，旁加`observed_current_cost`；`player_constraints standard`提供同窗普通牌組限制。來源為[當次338卡／Common48B／三cap](../evidence/live-player-current-cost-and-ui-limits-20261101.json)、[原getCost338＋整份CP338](../evidence/native-player-current-cost-api-0433-20261101.json)及[實例identity](../evidence/live-owned-current327-to338-20261101.json)，分別綁獨立peer。root準備的formal copies與原件exact；內嵌原outputs locator只作歷史metadata，query不開啟它們。

來源時窗是2026-10-31 21:19:44.820580–21:20:01.289059 UTC。每一實例的namespace是capture SHA＋本窗alias，匿名Card14的UID只有本窗ordinal，0仍保0。327跨窗連結只採已審原UID／全64B identity mapping，沒有用相同ordinal或相同模板猜配；原327的birth來源與固定profile沒有回標或換成338。新增11的原生birth另有獨立批，這個成本provider不以其完成作前置，也不代替它的來源／時期。

每個實例先比對所選manifest真正用到的Card.cost、正銘文／符文rare、符文同ID Skill.Prototype與507第一個有序參數。缺、歧義或不同只使該實例Unknown，成本回null；不補0。同CardID可有不同配裝及不同判定。Common9＋3個i32取實收，不讀profile Common XML的L9。成本採原順序signed32 SUBW／ADDW，負值與wrap不擅自clamp。

兩manifest當次338實例的必要欄都相符，仍只代表這些171個Card.cost／94個銘文rare；不是全部配置、當前search precedence或server等價。原成本API是在快取候選manifest執行：查原包會明示`chosen_manifest_was_executed=false`，不冒稱已重跑原包。原API樣本187張帶銘文、rare1–6、零Rune；7–9階與Rune／507只有既有來源或本候選純分支測試，沒有新增這次原API覆蓋。

普通限制是166成本上限、8布陣UI槽位、7繼續升階UI閾；166不是CardID或貨幣，8不是同時場上容量，7不是卡牌硬等級。整庫成本總和不當牌組成本。`player_legal=null`，session、Common.Load、wholemanifest、全模式、server及B主分子仍未過；原capture的False歷史階段不修改，原API成功另列來源。

## 驗收與執行

v1的17pure與6答／5拒／兩版fresh已保存到`prior-001-before-binding-path-guard/`，沒有失敗或私有讀取。v2主動補「CLI任意binding路徑不得先讀私有檔」的守門，並嚴格檢查來源ref型別與public path；全部來源／算法／171+94／338／identity不變。新增兩個反例後，19pure通過2.922秒，ELF／VM／private／process全部0。

新v2 CLI兩版各card109／普通限制／skill6303共6答，另5個拒絕，全部通過；原6303仍原包60／快取62。兩版fresh各3問，所有338必要欄逐一pure比對，原owned327／六族數量均未改。fresh只允兩個明示候選code與binding；其餘outputs、ELF／VM、private、process／network、write attempts全0。沒有重跑六族矩陣或原API。

```powershell
python outputs/player-current-input-query-20261101/query001.py card 109
python outputs/player-current-input-query-20261101/query001.py card 7 --star 1
python outputs/player-current-input-query-20261101/query001.py player_constraints standard
python outputs/player-current-input-query-20261101/query001.py card 109 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
```

binding不接受遞迴provider mode；候選只接受本目錄的明示binding，正式binding未來須在models且非private。資料sources只可在evidence／models，完整file／bytes／SHA逐一校驗，私有路徑在任何read前拒絕。source proof只可由真正接受的peer schema與完整338 rows／CP counts、完整327 mapping閉合，不能靠單一passed旗標。

## 最小正式接點提案

未執行提升。建議新增`src/sanguo/observed_player_inputs.py`與`src/sanguo/application_query.py`、新的data binding／可攜tests／導讀；CLI main改用這個ApplicationQuery並新增`player_constraints`，原`GameQuery`別名可留作相容。原family facade、Domains、query_facade、readable_query、六族bindings、327 model/resolved及其tests全部維持原bytes。locator／import差異須另存promotion AST delta及新epoch QA，不能以草稿測試冒稱正式可攜。

</details>
