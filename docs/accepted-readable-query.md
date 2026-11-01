# 當前Query11已接受（2026-11-01）

正式入口使用[readable-v10](../models/native-readable-query-bindings-20261101-v10.json)、[immutable-v11 delta](../models/prototype-readable-acceptance-20261101-v11.json)及[玩家輸入v6](../models/observed-player-inputs-bindings-20261101-v6.json)。11族為40／55／62／64／95／203／206／207／235／240／334；原包307／快取310、跨版聯集311個精確SkillID，其他114族保持Unknown。235的6017／7006／7030／7040為兩版選定定義，7071只存在快取；7040原始Name／Description空字串照存。

新增[懼魔完整規格](native-prototype235-magic-vulnerability.md)有真正12項完整獨審、選定scope與原draft lineage；不是把未驗欄位改成N/A。原生兩版main＋完整coldCP及機制探針已凍結，查詢整合不重跑戰鬥。不可變v11只保存235 delta及父v10的精確ref，materialize時核父hash、舊row hash、新row hash、完整結果hash、嚴格整數計數和已接受族原資料不變，不重複提交1.7MB底帳。Query的實作核驗加入共用readable_ledger.py；原C10 Domains的99357B前綴與632份完整結果保持。

35 active／105 external來源pin合計140；新[正常魔王CLI binding-v6](../models/boss-rotation-cli-binding-v6.json)只接目前查詢實作來源，原生效果／scenario不改。[獨立整合審核](../evidence/readable-query-C11-integration-review-20261101.json)記錄175項模型檢查、34項正常測試、13個反例均拒及632份fresh舊結果比較。當前正式host回歸另見[根代理收據](../evidence/full-model-prototype235-query11-integration-20261101.json)，不把候選測試回標為正式。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 235
python -m sanguo.query skill 7071
python -m sanguo.query skill 7071 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m unittest discover -s tests -p test_readable_ledger_query.py -v
```

9項native_confirmed、29項正式Unknown、338成本／來源時窗與取得v8均不變；execution.uncompiled與accepted_readable是不同軸。完整A–H0／8、焦點正式輸入0／14、server積分Unknown保持。下文完整保留Query10及更早時期。

---

# 當前Query10已接受（2026-11-01）

正式入口已使用readable-v9／immutable-v10／最外玩家輸入v5，十族為40／55／62／64／95／203／206／207／240／334；兩配置303／305個選定SkillID，聯集306。實際98項正式回歸、兩fresh共16問及13 CLI（10答、3指定拒絕）通過；unit的skip／expected failure為0、unit／fresh的forbidden為0，13CLI是真module且未注入audit。新增95只接受每版22個精確定義，其他115族與29項正式Unknown保持。

95原始1142／3510的hidden_text_fields=True由完整Name／Description原attrs派生，仍嚴格核bool；不把無顯示文字當無效果。fresh只為兩個已在正式manifest中的公開PrivatePolicy檔做完整file／bytes／SHA例外，其他private／outputs／ELF／寫入仍拒。原七次constructor／guard失敗、修正及CLI原oracle缺口保存；沒有重跑已接受native。下文是原作者準備與歷史C7各自的來源時期，待執行句子不代表現在仍未執行。當前狀態見[整合](../evidence/full-model-prototype95-query10-focus-integration-20261101.json)。

---

# Query10：95族查詢來源候選

這是尚未正式提升、尚未執行 query／測試／CLI／fresh 的來源準備稿。95族完整語義接受來自 `f2487ff6…` 獨立12項審核；本稿只把已接受來源接入同一 registry，不新增原生對局、帳號操作或全遊戲驗收。

完整 C9 Domain 前80600 bytes逐位元組保留，既有九族定義與共用 `manifest_readable_query.py`（d3b31b08…）不改。新增 Typed95 原型95；App405e、facade b737、provider9f03、338成本、327持有、取得v8、9個原生子條款與29項正式Unknown都沿原來源。每版95各22列，十族總數為原包303、快取305，真正聯集306，其他115族未完整審核。6300原包是已接受203，快取是未接受93；pack-only6300與cache-only6303／6623／7063分開。

95每列完整保留原始 `id/attributes/children/source/prototype/params/native_binding/hidden_text_fields/execution/priority`，另加內部技能ID與原順序param別名。`execution.uncompiled`仍是原配置模型的獨立軸，沒有把factory或族號當效果接受。1142的flat0保留constructor寫owner flags0x0101的獨立語義，不能當noop。

Typed95只接受兩份完整manifest ref及固定ELF SHA，不讀ELF。spec005保留長status與原004完整subject ref；真正full peer仍指pending004，沒有回標新accepted spec。canonical正式spec／peer與它們的original outputs ref，由graph008中兩端完整typed ref固定，包含file／bytes／SHA；執行時只讀formal canonical，不把歷史locator當runtime依賴。第四份正式來源是不可變v10 ledger。graph本身由binding與程式固定完整ref，沒有自hash循環。

008只將底帳95族的 `spec_status` 改為共用facade既有標準 `accepted_full_scope`；原spec、自身12項評估、native與其他124族不動。這是查詢相容性更正，不是原語義審核失敗；原007長字串、d053與新20d798相容性審核都有各自時期。

主原生來源是10 main與2次整份CP。main34個95窗口／22次add／14次C1；含CP則38／26／18。真346新owner只有後續unqualified exec，不冒稱qualified bonus。原NoMagic人工控制、3355404原setter邊界、1142真正Card21完整技能、003 runtime pin修補、001／002 blockers及root0VM host前置都仍由95 source promotion008保存，本查詢不重做或改寫這些結果。

`source-delta001.public.json`記錄四份現有測試的最小literal rebind。舊C9測試與程式完整UTF8在 `test-source-epochs001.public.json`；immutable-v9以現有formal完整ref保留，不複製1.7MB ledger。新95有18個方法，連同40的18、334的18、203的21與成本23，正式用途共98個方法，全部仍待root exactcopy後執行。舊測試名稱與歷史baseline原封保留，current binding與計數另屬新時期；不能把舊結果當成Query10已通。

新負例涵蓋兩manifest／ELF／未選ID、原004 nonmissing lineage、十二項評估、canonical alias的file／bytes／SHA完整性、原始attrs與param值／順序、metadata對catalog逐值、完整accepted_full_spec矛盾、真registry拒非標準95 family status、舊outer-v4拒新Domain，以及Unknown物件／null。測試使用真ApplicationQuery與CombinedReadableIndex；不製造fakeApp或virtual source接受。

root後續先做95的13個來源exactcopy，再依 `formal-mapping001.public.json` 提升九個程式／binding／test目的地。本篇可作新doc來源，中央說明與current ledger鏡像由root決定。`fresh_formal001.py`與unit guard只準備來源；新fresh每版8問，拒所有outputs／private／ELF／寫入／optional VM／process／network。其自身Python程式碼由host啟動載入後才裝audit，不把載入腳本當讀取ignored資料。CLI與輸出拒絕仍須root獨占實跑，應保留stdout、stderr、原exit與失敗，不自動重試。

本稿沒有宣稱完整C、A–H、server、實服、玩家合法性或其他115族完成；沒有修改formal、mutable底帳、中央文件或Git。來源QA只做讀檔／hash／JSON／AST及既有GameCatalog的資料回查，不import候選程式，也沒有跑98個測試。

---

# 歷史C7：七族與精確來源查詢

目前九族來源與使用入口見[統一查詢](evidence-query.md)。本頁保留C7時期的來源／測試；舊outer-v2不適用目前完整Domain指紋。

該C7時期 default [readable bindings-v6](../models/native-readable-query-bindings-20261101-v6.json)固定綁[immutable ledger-v7](../models/prototype-readable-acceptance-20261101-v7.json)，最外[玩家輸入bindings-v2](../models/observed-player-inputs-bindings-20261101-v2.json)保留原338成本及限制來源。完整接受族為 **7／125**：40／55／62／64／206／207／240；其他118族保持Unknown，A–H整體仍0／8。

| 來源適用定義 | 原包manifest | 快取候選manifest |
| --- | ---: | ---: |
| 原六族 | 178 | 181 |
| 新40暴擊／無劍 | 71 | 71 |
| 七族適用SkillID | 249 | 252 |
| 跨manifest distinct ID聯集 | 252 | 252 |

252是聯集，不是兩版共用數。40的71列雖attributes／ordered children相同，來源node仍各自保存；62的45／46與6302、6303差異、64的52／54仍分域。900保留真選取Prototype58，不將遮蔽定義或同名技能補成已接受。

同一typed registry追加40，原六族37551B前綴exact；composition／ApplicationQuery／ObservedPlayerInputs原bytes維持。新族核真正peer schema、12criteria、完整spec／ledger ref、ELF、canonical ID及每版原row／有序參數，不替peer造欄位。最外binding只更新readable ref與實際code refs；CLI只改一個binding字串，player_constraints仍可查。舊outer-v1釘住舊Domain完整hash，不能宣稱在新程式仍通；舊六族readable資料及玩家成本provider可分開作有界比較。

[40的人類規格](native-prototype40-critical.md)明示101為counter門檻、成功後暫時AT的float32鏈與phase2清除；334忽略旗標另計，不以無劍名義聲稱真傷或穿全部盾。接受可讀規格不是實服／合法裝備／最優陣容驗收。9項native_confirmed子條款、29正式Unknown、取得v8與匿名持有各時點保持。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 40
python -m sanguo.query skill 2898
python -m sanguo.query player_constraints standard
python -m unittest discover -s tests -p test_manifest_readable_query40.py -v
python -m unittest discover -s tests -p test_observed_player_inputs.py -v
```

正式提升的純測試、實際CLI及兩版zeroignored fresh由[整合收據](../evidence/full-model-prototype40-query7-integration-20261101.json)逐項記錄；候選18pure／10答3拒／兩版各6 fresh是不同來源時期。沒有新增native或遊戲對局。下方完整保留query6原文bytes（含更早歷史），各期分子與預設binding不回標為現在。

<details>
<summary>query6完整歷史：六族／原包178快取181</summary>

# 完整selected規格：六族與每版本精確來源查詢

目前default [bindings-v5](../models/native-readable-query-bindings-20261101-v5.json)固定綁[immutable ledger-v6](../models/prototype-readable-acceptance-20261101-v6.json)。完整選定族為 **6／125**：55／62／64／206／207／240；整體C與A–H仍未驗收。新增[神速／加速62](native-prototype62-haste.md)由獨立完整語義peer接受，不把「附身」或同名字技能補成相同效果。

| 目前適用定義 | 原包manifest | 快取候選manifest |
| --- | ---: | ---: |
| 原五族55／64／206／207／240 | 133 | 135 |
| 新62 | 45 | 46 |
| 六族適用ID | 178 | 181 |
| 跨manifest distinct ID聯集 | 181 | 181 |

181是聯集，不是兩版通用數。6303原包確有Prototype60及6參數配置，62的accepted_readable回Unknown；快取才是Prototype62及3參數。6302原包[100,3,1]、快取[100,2,0]逐值保留。原64的52／54與兩個cache-only ID仍分域；其他119族Unknown。

同一registry新增typed62，完整24087B五族程式前綴保留，composition facade原bytes不變，不加新wrapper。62核自己的完整peer schema與12criteria、明示ELF、scope.name與peer.profile、原字串id／Prototype／attributes／params字典／有序children與來源node。每個新增族仍要求ledger.accepted_full_spec完整ref與binding.source一致；manifest／row／param順序／ELF或來源不符均拒絕。

9個native_confirmed子條款、29個正式Unknown/null、取得v8與匿名持有舊快照不變。738現在可在這兩個精確版本的62完整選定域查可讀規格，但不因此另加native_confirmed子條款；2201舊有子條款仍為自己的範圍。900依原選取結果為58，不將遮蔽66升格。查詢接受不等於server／玩家合法性、有效runtime技能向量或全遊戲驗證。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 62
python -m sanguo.query skill 2201
python -m sanguo.query skill 6303 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m sanguo.query skill 6302
python -m unittest discover -s tests -p test_manifest_readable_query62.py -v
```

草稿binding002的18pure／13CLI／20fresh保持原來源時期；007只更正limits兩句並各版1fresh，沒有重標或重跑整套。這次正式locator提升的純QA／CLI／fresh另由promotion收據記錄；沒有新native執行、沒有以正式路徑冒充重新驗過整個遊戲。下方保留query5原17200B全文，其五族數字及再早歷史只屬各自截點。

<details>
<summary>query5歷史：五族／原包133快取135（完整17200B）</summary>

# 完整 selected 規格與每版本來源查詢

目前 `python -m sanguo.query` 使用 [bindings-v4](../models/native-readable-query-bindings-20261101-v4.json)，固定綁定 [immutable ledger-v5](../models/prototype-readable-acceptance-20261101-v5.json)。完整 selected-family 為 **5／125**：55、64、206、207、240；完整 C 與 A–H 仍未驗收。

| 目前適用範圍 | 原包 manifest | 快取候選 manifest |
| --- | ---: | ---: |
| 原三族55／206／207 | 77 IDs | 77 IDs |
| C64 | 52 IDs | 54 IDs |
| C240 | 4 IDs | 4 IDs |
| 五族當版本適用 | 133 IDs | 135 IDs |
| 五族 distinct ID 聯集 | 135 | 135 |

135是跨兩份 manifest 的索引聯集。6623、7063僅在快取候選有 C64 配置；原包回具體 Unknown 且不補 configuration。其他120族仍 Unknown。完整 spec 原樣保留兩版 rows，另外列目前 manifest 適用 IDs，不刪列求交集或用聯集補另一版本。

## 豪氣240的有型別接點

[240 descriptor](../models/prototype240-manifest-selection-0433-v1.json)只連接兩版的176、2200、3221、6756及已接受的[完整規格](../models/prototype240-readable-spec-0433-v1.json)／[獨立完整 peer](../evidence/native-prototype240-full-selected-review-20261101.json)。原始字串 id／prototype、attributes、children、params={}與來源 node 都保留，只附內部 identity／children 別名。3221的 Name與Description仍空；NE「豪气」沒有被補成可見名稱。

豪氣的簡短 exec 並非 noop，抵抗判斷在同步 onTrigger；查詢呈現的是完整機制規格與精確來源範圍。240的 ELF 由其接受 spec 的明示 scope 讀取，policy ref 就是該 exact spec；C64沿用它已接受的[歷史來源 policy](../evidence/native-prototype64-prior-partial-source-20261101.json)。缺少欄位時不以另一族或常數補值。

兩族仍在同一 [typed-domain registry](../src/sanguo/manifest_domains.py)，由一層 [composition](../src/sanguo/manifest_readable_query.py)直接使用固定 query3／[v2 parent](../models/native-readable-query-bindings-20261101-v2.json)。原64 handler完整 bytes 保留；沒有將 query4 再串成父 wrapper。每個新增族均核 ledger.accepted_full_spec 與 binding.source 的完整 file／bytes／SHA 等值，並核 exact peer schema、12條件、manifest、原始有序參數及 ELF；不支援的 mode／family、recursive parent或範圍矛盾會拒答。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 240
python -m sanguo.query skill 2200
python -m sanguo.query skill 3221 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m sanguo.query prototype 64
python -m unittest discover -s tests -p test_manifest_readable_query240.py -v
```

正式新測試15項全通（13.781秒），新時期真正 `python -m sanguo.query` 完成兩manifest的11次 child CLI（8答案／3拒絕）。另以兩個 fresh child 每版查10個入口，ignored讀取、ELF、optional VM、VM constructor、process／network及檔案寫入嘗試均0。原生案例沒有重跑；草稿15項、草稿peer及13次fresh CLI仍屬自己的來源時期，不回標成正式執行。

原 `readable_query.py`、v2／v3 bindings與舊測試 bytes 不改；原77 IDs、取得來源v8、9項native_confirmed子條款與29項正式Unknown/null保持原證據單位。本文與新查詢不驗證server等價、玩家持有／合法養成、有效runtime技能向量或所有互動組合。

下方完整保留 query4 文件的原13418B時點，內含其 query3／query2 歷史、舊預設binding與計數。這些歷史數字不作目前五族的執行結果。

<details>
<summary>query4原文：4族／原包129／快取131，完整13418B時期</summary>

# 完整selected規格與每版本來源查詢

目前`python -m sanguo.query`使用[bindings-v3](../models/native-readable-query-bindings-20261101-v3.json)，在固定[query3 parent](../models/native-readable-query-bindings-20261101-v2.json)之上，只增加已獨立接受的[C64](../models/prototype64-readable-spec-0433-v1.json)與[immutable ledger-v4](../models/prototype-readable-acceptance-20261101-v4.json)。完整selected-family為4／125；完整C與A–H仍未驗收。

| 目前適用範圍 | 原包manifest | 快取候選manifest |
| --- | ---: | ---: |
| 原三族55／206／207 | 77 IDs | 77 IDs |
| C64 | 52 IDs | 54 IDs |
| 四族當版本適用 | 129 IDs | 131 IDs |
| 四族distinct ID聯集 | 131 | 131 |

6623、7063只在快取候選中；原包查它們回具體Unknown且不造configuration。`prototype 64`回整份兩profile原規格，另列目前manifest的適用IDs／數量，既不刪兩列求交集，也不補原包成54。131聯集不能當兩版通用已驗數量；其他121族不自動升格。

[typed descriptor](../models/prototype64-manifest-selection-0433-v1.json)核對完整peer、每manifest原row／attributes／有序children及原ELF。C64完整spec沒有頂層ELF欄，因此由已在其source closure中的[歷史partial來源](../evidence/native-prototype64-prior-partial-source-20261101.json)讀明示library範圍；這不把舊partial時期改成full，也不以常量代填缺少的來源。兩版ID、attrs、param值／順序或來源hash不符均拒答。新增族也要求ledger的`accepted_full_spec`完整file／bytes／SHA與binding.source逐欄相等；不能只核spec_file路徑而接受矛盾底帳。

這是一個額外typed-domain registry與一層composition；未支援mode／family、recursive parent或替換已接受原三族均拒絕。原`readable_query.py`／其tests、v2 binding與immutable-v3原bytes保留，新的實作為[manifest_domains.py](../src/sanguo/manifest_domains.py)及[manifest_readable_query.py](../src/sanguo/manifest_readable_query.py)。原77 IDs、取得來源v8、9個native_confirmed子條款與29項正式Unknown/null不變；只有Card65等原卡的C64接受註解新增，其raw配置／持有／取得資料不重寫。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query prototype 64
python -m sanguo.query skill 6623
python -m sanguo.query skill 6623 --manifest evidence/client-resources/game-google-0.43.3/manifest.json
python -m sanguo.query skill 7063
python -m sanguo.query prototype 207
python -m unittest discover -s tests -p test_manifest_readable_query.py -v
```

query4草稿的17項純測試、12次child CLI與fresh-portability屬自己的時期；正式路徑的測試／CLI／fresh來源另記提升QA，不把草稿執行回標。此入口不執行原生戰鬥、不讀帳號／網路，也不因查詢接受而宣告server等價、有效技能向量、合法養成或全遊戲驗收。下列query3／query2原文保留其當時預設binding、計數與執行數字，不能當目前四族結果。

query4首次正式路徑、完整ref守門修正前的執行時期：17項純測試全通（unittest 7.793秒；外層monotonic量測7.781秒另存，不將不同計時器數值合併），真正`python -m sanguo.query`完成兩manifest的12次child CLI（9答案／3拒絕）。新fresh只使用正式module／bindings，ignored、ELF、optionalVM、VM constructor、process／network的讀取或嘗試均0；原包129／快取131、C64 52／54及global union131各自核對。沒有新native／UI／帳號操作；原C64機制與draft查詢時期沒有重跑或回標。

接續的來源一致性稽核保留了修正前7個正式檔原bytes：人工重pin一份只改64.accepted_full_spec SHA的矛盾ledger，舊facade仍接受；這不是原081c底帳有誤。新增完整ref等值守門後，同一份人工輸入明確拒絕，另測file／bytes／SHA、缺失、額外欄與錯型別。修正後18項純測試全通（27.357秒），兩manifest的64／6623／7063共6次真正CLI及fresh零ignored／ELF／VM／process／network另屬新時期。原17項、12CLI與其source／反例全部保留，沒有重跑任何原生對局或回寫舊QA。

<details>
<summary>query3原文：3族／77IDs及其更早query2歷史，保持原9080B內容</summary>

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

</details>

</details>

</details>

</details>


[P61來源規格](prototype61-source-reviewed.md)與[P250來源規格](prototype250-source-reviewed.md)已通過來源語義審核，已有有界native條款分開重用；完整十二項／F門檻尚未通過，所以不列入本accepted_readable C11查詢。來源可讀不等於full族接受，查詢未升格不代表沒有算法資料，詳[來源接受層](../models/health-source-semantics-adoption-20261102-v1.json)。
