# 遊戲資料與查詢來源

`data/`保存正式的版本化sources、entities、claims、rules與observations catalog；目前已有來源、數值及觀測，不是全遊戲機制的完整資料庫。所有JSON仍使用schema_version=1.0的catalog格式，規格見[資料模型](../docs/data-model.md)。新領域的型別資料不直接混入此loader的遞迴範圍。

現行來源依用途分層：

- `data/`：正式欄位斷言與觀測。正式規則共29項，來自`rules/core.json`的18項及`rules/dungeon-20261030.json`的11項；目前仍全為Unknown／null。空catalog代表該正式槽未蒐集，不代表遊戲沒有該系統。
- `evidence/`：原始配置、manifest、可公開觀測、小型審核與保存索引。完整本機raw的位置由索引記錄，hash供核對，不代替原件保存。
- `models/`：綁定原來源的規格、情境、接受台帳、機制案例與版本化查詢binding。`native_confirmed`、完整可讀選定族、條件可模擬與正式Verified是不同軸；各項範圍回讀其精確manifest及來源，不因收進models就升格。
- `src/sanguo/query.py`：唯讀聯結入口。card／skill／rule等查詢及新增的`target <configID>`各回傳來源版本、未知與適用範圍。見[target說明](../docs/boss-target-query.md)、[魔王儀表](../docs/full-game-model.md)與[條件台帳v3](../models/boss-focus-conditional-ledger-20261102-v3.json)；原32案逐欄保留，再追加2個完整六卡機制對照，共34案。負結果也保留，與案例本身的原生完整性接受分列。
- `docs/`：人讀導航與解釋，不能代替原始證據或把未驗證假設改成遊戲規則。

當前魔王焦點採正式輸入0／14與條件可模擬14／14分域。D(t)、假設與已跑案例各自保留輸入及來源epoch；尚未執行的完整情境不增加條件分子，已跑多隊也不重複計同一target。server gross與積分公式尚未閉合。

後續新增資料仍須記錄來源、取得日期、平台／版本與驗證範圍，分開使用者提供、已確認、假設與未知。原始觀測與整理後資料分開，不覆蓋歷史；不提交個資、帳號識別或大型媒體。`templates/`只是錄入範本；SQLite等查詢快取可再生，來源JSON及其精確binding才是版本依據。


已獨審但尚未完成全族驗收的[治療／攻擊吸血來源模型](../models/health-source-semantics-adoption-20261102-v1.json)另記source_semantics_reviewed，並保完整原資料及可逆source payload。它不加入accepted_readable C11，不把RawCatalog的uncompiled/null effect當空效果，也不改29項正式Unknown或native後端。
