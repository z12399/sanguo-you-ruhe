# 資料模型與證據規格

版本：1.0；更新：2026-10-30（Asia/Taipei）。目前只有資料結構與待驗證規則，沒有填入虛構卡牌數值。

## 五種目錄檔案

JSON 為主要資料來源；每檔為 `{ "schema_version": "1.0", "kind": "…", "records": [] }`。目錄可按陣營、版本或蒐集批次拆檔，ID 必須跨檔唯一，不能用顯示名稱當連結鍵。

| kind | 內容 | 關鍵欄位 |
| --- | --- | --- |
| sources | 原始來源索引 | id、title、source_type、url／locator、accessed_at、published_at、scope、notes |
| entities | 穩定實體識別 | id、entity_type、name、official_id、claims、relations |
| claims | 單一欄位的版本化斷言 | subject_id、field、value、status、source_ids、scope、verification、conflicts_with |
| rules | 可以進一步操作化的規則斷言 | claims 所有欄位，另加 question |
| observations | 實戰觀測紀錄 | scenario_id、scope、source_ids、recorded_at、initial_state、events、outcome |

實體種類：game、general、skill、status_effect、military_treatise、inscription、rune、bond、mode、progression、owned_instance。兵法、銘文、符文保持獨立類別。`official_id=null` 表示尚未取得官方 ID；專案自建 ID 不能冒稱官方 ID。

`entities.name` 僅為識別顯示標籤。涉及遊戲事實的名稱、陣營、稀有度、數值、技能規格仍應在 claims 記錄來源。實體可以有多個互相衝突的 claims；不能因為掛到同一實體就覆蓋另一筆。

## 卡牌定義與持有卡

`general` 是武將模板，保存身份與已知技能關聯；`owned_instance` 是特定持有卡配置，以一個 `instance_of` 關聯連回 general。等級、星數、進階、裝備、個人培養與資源成本寫在持有卡的 claims，不能倒灌為模板基礎值。不要寫入帳號、伺服器角色個資或登入資料。

逐級數值應用結構化 value，例如一組「等級→屬性」觀測點。公式未知時保留觀測點，不用直線插值冒充成長公式。技能倍率各級、出場速度、裝備加成亦依此處理。JSON 小數可表示輸入資料；實際公式的精度和取整另由規則與引擎決定。

## 欄位層級證據

每個重要欄位各自使用一筆 claim。必填 `observed_at` 為取得此斷言日期，日期格式 `YYYY-MM-DD` 或帶時區的 ISO timestamp。來源日期、遊戲版本與取得日期分開保存；不能以今天日期補成公告發布日期。

| status | 意義 | 檢核要求 |
| --- | --- | --- |
| Unknown | 尚無可採用資訊 | value 必須為 null；保留問題與蒐集計畫 |
| Reported | 來源如此記載，尚未獨立確認 | 非 null value 與至少一個 source_id |
| Inferred | 根據證據推導 | 非 null value，source_ids 或 depends_on；notes 說明推導 |
| Verified | 已完成指定方式驗證 | 非 null value、來源、verification.method 與 evidence_ids |

Verified 的範圍是該筆斷言：`document_check` 可確認商店頁面顯示的版本字串，不能等同遊戲內規則已實測。正式 rules 的 Verified 僅接受 `controlled_experiment` 或 `replayed_battle`，四個 scope 欄位必須完整，並且至少引用一筆完全同 scope 的 observations。引用的觀測不能跨 scope，來源若有明確相反的 scope 亦會拒絕。此結構檢查能防止缺漏；實驗設計、媒體內容及實際重播一致性仍需審核，填入標籤本身不是驗證。

scope 固定為 `{platform, release, server, mode}`，未知欄位用 null。null 表示未知，**不是通用或任意版本**。欲跨平台沿用須另建立具證據的斷言；規則覆寫與適用範圍合併尚不自動執行。若值確實適用所有伺服器或模式，必須先用證據界定集合，不可為了通過檢查填入「all」。

衝突以 `conflicts_with` 引用保留，推導以 `depends_on` 連結前提；推導不得循環。這兩者不會自動選出正解。未知依賴、版本差異及來源矛盾需要另做實驗或查證後，建立新斷言保留舊證據。

## 技能機制的擴充接口

templates 中技能欄位已拆成 trigger、conditions、target_selector、effects、coefficient_by_level、cooldown、usage_limit、cost、interrupt_policy、ordering_policy；狀態拆成 application、duration、expiry_event、stacking_group、stacking_policy、dispel_policy、snapshot_policy、on_apply/on_tick/on_remove。

現階段 claims.value 允許 JSON 值，代表「可記錄」，不代表所有效果已能執行。後續應將已確認機制編成有版本的效果規格：觸發事件→條件樹→目標選取器→數值表達式→狀態修改→後續事件；每個步驟連回 rule/claim IDs。先增加對應 JSON Schema、編譯器與實戰回歸案例，再開放執行。拒絕未知 opcode，禁止把自然語言 notes 直接當可執行 Python，禁止使用 eval。

技能原文、結構化效果與執行程式各有不同用途；原文保存在來源引用或合理長度摘錄，不能因為編譯方便而改寫證據。

## 實戰紀錄與不確定順序

observations 保存觀測，模擬輸出另外存放。每筆事件包含 id、event_type、time_range、after、payload、uncertainty。`time_range` 是相對影片起點的 `[最早秒數, 最晚秒數]`；無法定位時為 null。`after` 只填可確定早於此事件的 ID，允許多個事件無先後關係；驗證器拒絕循環與不存在的前驅。

payload 僅收錄看得到的生命值、文字、位置與動畫等。不可把未顯示的傷害前中後狀態寫成已知；每筆 uncertainty 說明遮擋、取樣間隔、動畫延遲或缺失。initial_state 應補雙方卡牌版本與持有配置、出場順序、模式設定；未知資訊保留 null。完整觀測仍須另做事件一致性比較，才能作規則驗證。

## 使用與檢查

`sanguo.data.load_dataset(data_dir)` 讀取所有 JSON 目錄；`validate_dataset(dataset)`／`validate_directory(data_dir)` 回傳錯誤串列，空串列才通過。錯誤包括跨檔重複 ID、斷裂關聯、錯誤狀態、來源缺漏、不合法日期、非有限數字與觀測順序環。JSON Schema 提供編輯器欄位提示；Python 驗證器額外處理跨檔關聯、日期與語義限制。

`dataset_summary(dataset)` 提供各 kind 數量、狀態分布與未完成規則 ID；它是覆蓋狀況，不能當成模擬精確度或可信度百分比。

`build_sqlite(data_dir, db_path)` 完整驗證後，以交易重建 records、evidence_links 與 assertions view。SQLite 是可再生查詢快取，JSON 才是版本來源；不要直接修改資料庫後期待回寫 JSON。未通過驗證不會清空既有快取。例：`SELECT id,field,status,release FROM assertions WHERE status='Unknown';`。

## 錄入順序

1. 建立 sources，記錄適用範圍及原始證據定位。
2. 複製 templates 的適用實體、claims；替換所有 template ID 與日期。模板不位於 data，不參與正式資料統計。
3. 只填可辨識欄位；每筆補來源和正確 status，其他仍為 Unknown。
4. 加入 entities 關聯並執行資料驗證；Reported 不會自動送進正式戰鬥模擬。
5. 實驗與重播確認後新增或提升指定版本的規則，保留歷史與衝突。
