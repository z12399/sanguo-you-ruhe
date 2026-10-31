# 全配置原生建立與引用閉包

日期：2026-10-31。本批只在隔離AArch64模擬器執行凍結ELF，沒有讀取帳號、操作裝置或改動既有核心。新增[能力查詢模組](../src/sanguo/native_capabilities.py)及[機器收據](../evidence/native-capabilities-runtime-20261031.json)，補足圖鑑以外的模板、所有配置星域、裝備及部分間接引用；沒有重跑243場圖鑑對局或原333項suite。

整數 getter 的解讀以[signed32 更正收據 v2](../evidence/native-capabilities-runtime-signed-v2-20261031.json)為準。原公開收據及 raw run 保留原 bytes；它們的 `arbitrarily=4294967295` 是未解碼 W0，不是正的萬用條件參數。正確 signed32 值為 `-1`，代表沒有 Proto502。這次只從保留結果作 ABI 解碼，沒有以新程式重新跑原生矩陣。

## 已查範圍

配置仍為28份快取加24份原包引用的候選manifest：477個Card、4333原始Skill節點、4332個已選ID。原生程式為Google國際包0.43.3／102，整批不稱實服或伺服器等價。

| 查詢域 | 結果及含義 |
| --- | --- |
| 全477模板，包含234個未列圖鑑ID | 2134個`1..CardConfig.maxstar`輸入，逐一真makeInfo、getSkills、BattleCard建立及getter回查 |
| 全4332個已選SkillID | 4330個非空物件，涉及124個Prototype；2個Prototype499回傳null |
| 裝備／造型配置 | 324個非零銘文、40個符文及1個造型，365個獨立原生建立profile |
| wrapper346／347／348 | 245個param2子技能引用，逐一有定義、工廠可建立，原生dynamic_cast通過ActiveSkill型別閘 |
| Proto98召喚選卡 | 118個Skill共31組p2／p3／p4，真正getBattleRandomCard產生候選集合，唯讀觀察完整vector後仍由原函數取樣 |

每個case復原同一已通八表回查的checkpoint，使用明示人工Lv70、星級及裝備欄。這個星域不是合法養成結論；裝備直接放入欄位也不證玩家可取得、可裝備或彼此相容。符文ID取自凍結Rune XML，但這裡驗證的是Card欄位及SkillConfig所驅動的原生getter，不宣稱另外完成整份Rune載入器所有欄位的回查。函數的共同參數向量、原生類別型別、技能順序、country／speed／sex及條件getter回查，和技能觸發／效果成功分開記錄。

## 原始文字與原生載入結果

Card70各星末尾的空SkillID保留於XML及Catalog；真正原生getSkills略過該項。Card720各星的` 1837`也原樣保留，而原生getter讀回1837。10個literal異常有逐星回查，不靠Python先trim或補效果。

Card212是有數值、maxstar3及技能配置的真模板，不能把legacy關卡的空卡位敘述和同數字CardID混成placeholder。Card998則在這份配置中具有零AT／HP／成長，沒有Skills子節點；原生仍可建立並讀回空列表。收據保留它的5個星域，遊戲用途維持Unknown，沒有刪除模板或給它補一個noop。

Skill1145／1146的Prototype499在本ELF工廠確實回傳null。這只證明此factory不產生效果物件；「隨機獲得銘文」文字及舊檔的`native_null_nonbattle`名稱，均不足以證明完整非戰鬥producer。它們不被改成通用noop。重複Skill900仍按先前原生鍵選擇證據使用第一筆58，後筆66繼續保存為shadowed。

## 間接引用的限度

346／347／348的原始exec會取param2，呼叫createSkill，再經ActiveSkill的真RTTI閘才執行。本批只驗證245條引用及型別；沒有宣稱死亡、受傷、機率、冷卻或實際子技能效果均發生。copy65、copy-card100及double-skill344等依戰場選擇既有技能／實例的路徑，不能由這張有限靜態圖取代。

Proto94固定CardID引用及配置卡池均保留來源。Proto98直接呼叫原始選卡getter：在`0xa39c9c`完成候選向量時以唯讀hook取`SP+0x20/+0x28`、0xf0步長、CardID+0x30；不重寫篩選、不攔截隨機值或改選中結果。人工亂數帶為`[1]`，因此這是集合與引用證據，並非均勻性、分布或召喚成功的驗收。

原生初始化向量共出現3890個不同SkillID，接上固定wrapper引用後為4119個；餘下213個已選ID（含2個499 null）另外列出，沒有標成無用、非戰鬥或可略過。所有對局互動、事件分支、動態copy及實服保留案例仍須獨立測試。

## 真正保留的阻擋：新增卡的extra技能入口

本批嘗試同時套skin、銘文、符文與非空extra vector。皮膚替換及兩個裝備欄成功，但原始`initExtraSkill`在`0x9db658`讀取BattleCard+0xe8的目前技能iterator，再於`0x9db668`解引用舊skill。新Card在此時沒有有效iterator，detached呼叫與凍結`initialize_battle(extra_skills=...)`路徑都fail-closed。

沒有用host寫pointer、刪技能、補零或更換入口讓它通過。這是仍未接對producer時機的實際阻擋，和SpecialInfo的預置ExtraCard是不同機制。收據的`construction_complete`因此保持false；全卡／星域、工廠查詢及365個裝備profile的完成數不隱藏這個失敗。使用非空extra的分析不得假裝該入口已支援。

新10項測試包含這個預期失敗及VM poison回歸，也拒絕超過signed32的工廠ID、未定義getter ID與缺失wrapper目標。原失敗run001、兩份測試error log、相應原始來源及後續接受的原生查詢均另存雜湊，沒有覆寫成成功。

## signed32 更正與舊資料保留

原生 `getArbitrarily 0x9db500` 在沒有 Proto502 時用 `mov w0,-1` 返回。ARM64 寫 W0 會清除 X0 高位，因此原 helper 保存為 4294967295；直接交給以 `>=0` 判候選的條件模型，會把普通卡誤當萬用見證。純回歸案例中，場上只有 Card10，條件 `a999` 在錯值下誤過，解碼為 -1 後拒絕。

新程式對 `country`、`speed`、`arbitrarily` 三個 int getter 作 signed32 解碼。前兩個也有缺少 CardConfig 時返回 -1 的原生分支（`0x9d34b4/0x9d3754`）；本批有效配置 profile 沒有觀測到它們的負 sentinel。`female` 及兩組 match arrays 是 bool，維持原值。

派生完整報告在 `outputs/native-capabilities-20261031/signed-v2/derived-signed-report.json`。2,500 個 getter profile 中，2,495 個 `arbitrarily` 從 W0 4294967295 解為 -1；其餘 4 個 0、1 個 1，以及全部 country／speed 正值不變。星域、裝備、layered equipment 分開計數。反向投影 W0 後整份報告與原始物件完全相同，失敗、計數及 `construction_complete=false` 原樣保留。

原矩陣與原10項測試仍綁定 source `6b579bbd…`，沒有改掛到新 source。此次新增3項純回歸；新 suite 實際通過8項純測試、明確跳過5項 native 測試，沒有重新執行 VM。原4檔逐 bytes 備份、原 raw run、新程式、新測試及後處理指紋均列於 v2 收據。後續使用 `decode_legacy_getter_w0` 時須給明示舊 source/schema；它拒絕不符來源、已經解碼的負值或非 W0 值，並保留原報告，不修改輸入。

## 重建與證據層級

設定既有`PYTHONPATH`、optional native dependencies與凍結ELF路徑後，可呼叫`audit_native_capabilities(library, repository)`取得完整機器結果；`reference_inventory(catalog)`可只重建原始引用圖。輸出自行寫到尚未存在的新路徑。針對性測試為`python -m unittest discover -s tests -p test_native_capabilities.py -v`。

完整每星／每ID／每裝備結果留於本機`outputs/native-capabilities-20261031/run002/`，公用收據提供逐模板／Prototype索引、所有符文及召喚候選集合、函數與檔案SHA、原失敗和重建來源，避免在Git重複堆入多MB原始trace。原有[全圖鑑exec入口觀測](../evidence/native-guide-runtime-check-20261031.json)及[327持有實例](owned-roster.md)維持各自口徑，本批沒有增加完整對戰或效果覆蓋數，也未改正式data計數／Verified狀態。
