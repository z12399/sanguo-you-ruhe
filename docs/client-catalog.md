# 客戶端 XML 目錄查詢

`python -m sanguo.client_catalog` 使用 Python 3.12 標準函式庫讀取 APK 已解出的明文 XML，提供摘要、文字搜尋、卡牌／技能 ID 查詢及衍生 JSON 匯出。它不執行 APK，也不修改 `data/`。

`--resources` 必須指向包含 `assets/` 子目錄的根，而非 `assets/` 本身。此次官方 APK 是 `org.longs.cardgame.longs`、versionName `0.42.0`、versionCode `96`；這些 APK 身分應由提取紀錄另外核實，程式不從目錄名稱猜測版本。之後換包時必須同時更換資源根與聲明版本。

## 指令

在倉庫根目錄執行：

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$taskResources = 'evidence\client-resources\official-0.42.0'
python -m sanguo.client_catalog --resources $taskResources --package 'org.longs.cardgame.longs' --release '0.42.0' --version-code '96' summary
python -m sanguo.client_catalog --resources $taskResources --release '0.42.0' search '沮授' --resource cards
python -m sanguo.client_catalog --resources $taskResources --release '0.42.0' search '连锁' --resource skills --limit 10
python -m sanguo.client_catalog --resources $taskResources --release '0.42.0' card '1'
python -m sanguo.client_catalog --resources $taskResources --release '0.42.0' skill '1'
python -m sanguo.client_catalog --resources $taskResources --package 'org.longs.cardgame.longs' --release '0.42.0' --version-code '96' export --output 'outputs\client-catalog-0.42.0.json'
```

`--resources`、`--package`、`--release`、`--version-code` 放在子命令之前。資源根若有通過比對的 `manifest.json`，未提供的 package／release／versionCode 採用該快照值，標示 `metadata_origin=snapshot_manifest_operator_declared`。CLI 有提供時必須與 manifest 完全一致，否則拒絕查詢。外部 XML 若沒有 manifest，未提供的身分仍保持 null，標示 `metadata_origin=operator_declared`；程式不將缺值補成目前最新版。

| 子命令 | 輸出 |
| --- | --- |
| `summary` | 每份原始資源的 SHA-256、大小、節點計數、卡牌記錄與技能記錄筆數、診斷 |
| `search 詞` | 比對原屬性／當前節點文字的去配色顯示版；可選 `--resource` 與 `--limit`，完整命中數另列 |
| `card ID` | 保留原 Card 節點，按原 `Skills_1` 等分組連到 CardSkill 記錄；重複 ID 全部列出 |
| `skill ID` | 該 ID 的全部 Skill 原記錄、參數子節點及來源定位，不選一筆覆蓋其他筆 |
| `export --output 路徑` | 全部可解析 XML 原樹的衍生 JSON，只允許目前工作目錄 `outputs/` 內的新 `.json` |

支援的資源名為 `cards`、`skills`、`inscriptions`、`runes`、`strategies`、`rog`、`help`、`text`、`text_t`。對應 `CardBaseInfo.xml`、`CardSkill.xml`、`Inscription.xml`、`Rune.xml`、`Strategy.xml`、`RogInfo.xml`、`help.xml`、`TextStrings.xml`、`TextStringsT.xml`。搜尋預設涵蓋全部；使用原文關鍵字，不自動將簡繁字或同名卡合併。

## 凍結快照與版本綁定

資源根的 `manifest.json` 由 `scripts/extract-client-resources.py` 產生。讀取時對 manifest 本身計算 SHA-256，並逐一比對其中九份允許 XML 的原始 bytes 大小和 SHA-256；缺項、重複 member、額外路徑、檔案異動、格式錯誤或 CLI 聲明身分衝突都會列為 error。

任何上述錯誤發生時，`summary` 仍提供診斷與實際讀取檔的摘要；`search`、`card`、`skill`、`export` 全部回傳 `query_blocked=true`，不回傳卡牌／技能內容或寫入衍生檔，CLI exit code 為 2。阻擋時 `total_matches` 或 `found` 保持 null，避免把未執行的查詢誤讀成不存在。即使只修改一個等長字元、檔案大小不變，SHA 比對仍會失敗。

每份查詢、摘要、匯出及匯出回條都包含 `snapshot_manifest_verified` 與 `snapshot_manifest`。後者列 manifest SHA、九份資源的預期／實際 bytes 和 SHA、各項比對結果、原取得時間，以及明示的 `container_apk_reverified=false`、`server_rules_verified=false`。未附 manifest 的外部 XML 可以沿用查詢流程，但始終明示 `snapshot_manifest_verified=false`，沒有快照版本綁定保證。

這項驗證只確認「本次讀取的九份檔案與指定 manifest 相符」。它不重新取得 APK、不重新驗證套件身分或官方簽章，也不證明伺服器採用該資源。manifest 內的版本仍屬封存時操作者聲明；manifest SHA 和原 APK／Git 提交紀錄需一同保留，才能辨識整份快照或 manifest 被替換的情況。

## 保留與限制

每個輸出節點保留 `tag`、所有 `attributes`、`text`、`tail` 與有序 `children`；XML 註解與 processing instruction 也保留。屬性數值維持字串，例如 `AT="0123"` 不改成整數，不擅自把 `AT`、`APL`、`cost` 翻成已驗證的遊戲語義。原始 XML 的字節、引號、實體轉義或格式則以凍結檔及 SHA-256 為準；XML 解析器輸出的是邏輯節點樹。

`display_attributes` 只是另行移除 `{cg ...}`／`{/cg}` 配色標籤的顯示版；原屬性文字保持不變。卡牌 `Skills_1`、`Skills_5` 等分組照原名顯示，不宣稱這些名稱等於星級或任何已確認養成階段。每個引用都有 `resolved`、`missing` 或 `ambiguous` 狀態，且保留原引用節點及所有匹配記錄。

同名卡與不同 ID 不合併；ID 按原字串查詢，`007` 與 `7` 不自動視為同一 ID。此次約 4135 筆 Skill 是含等級與變體的客戶端記錄，不能宣稱有 4135 種獨立技能。程式輸出 `independent_skill_count=null`。ID 由大到小不等於推出順序，`latest_ten_generals` 明示 Unknown。

RogInfo、help 和文字表只列原節點與原文字，不因讀到費用、回合、獎勵或開放時間便將其當成現行伺服器規則。此官方 0.42.0 資源也不自動取代不同渠道的 0.43.3 商店資訊，或 2025 年玩家技能面板。技能在 XML 中存在不保證可在特定帳號、模式或當期卡池取得。

## 可見診斷

缺檔、無法讀取、非 UTF-8、壞 XML、DTD/entity 宣告會列出資源及錯誤；其他可解析檔仍可查詢，但整體 `status=incomplete`、CLI exit code 2。來源檔讀取成功時，即使解析失敗也保留該檔 SHA-256。

同一父節點、同標籤之下重複的 `ID`／`id`／`key` 會列 `duplicate_id`，全部節點仍保留。不同父節點下的相同引用不當成重複定義。Card 或 Skill 定義缺 ID、卡牌技能引用缺失、引用對應到多筆定義也會列報；診斷不自動修正原資料。`loaded_with_diagnostics` 仍可查詢且 exit code 0，應檢查警告內容；一般成功同樣為 0。

引用 ID 若有前後空白，原字串仍保留；去空白後確有對應記錄時，診斷另列 `whitespace_trimmed_candidate` 供人工複核，`candidate_applied=false`。這不是自動修復或已驗證的引擎 ID 解析行為。

匯出拒絕覆寫既有檔，不寫入正式 `data/`。衍生 JSON 附上每份來源 SHA-256、聲明版本、未知伺服器適用範圍及診斷；仍須保留原始 XML 與 APK 來源紀錄。`outputs/` 已忽略，不代表已備份至 GitHub。

## 此次資源實跑結果

2026-10-30 讀取官方 0.42.0 提取檔：466 筆 Card、4135 筆 Skill 記錄；Card／Skill 定義 ID 分別有 466／4135 個，沒有把等級記錄合併為獨立技能。搜尋卡牌名稱「沮授」及全資源「匹敌」「良谋」「矢北」均未找到；只說明這批靜態 XML 沒有命中，不推斷目前遊戲不存在該卡或技能。後續需比對正確渠道的更新資源及遊戲畫面。

此批有 7 組同父節點重複 ID：Card 第 362 個節點的五個技能分組重複引用 `866`，以及 RogInfo 兩處重複 `RandomCard id=150`；原排列與重複次數均保留，不將其當作已證實錯誤或機率權重。另有 10 處技能引用無精確匹配：Card ID `70` 五組各有空 ID；Card ID `720` 五組各有前導空白的 `" 1837"`。後者有可供人工比對的 `1837` 記錄，工具不默默去空白連接。
