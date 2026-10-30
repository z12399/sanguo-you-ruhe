# 錄入範本

這些是待填欄位，不是真實卡牌。所有數值與機制欄位為 Unknown/null；檔案放在 data 以外，避免進入正式統計。

| 目錄 | 用途 |
| --- | --- |
| general | 武將身份、陣營、品質、星級、逐級屬性、出場速度、普攻、技能與將緣 |
| skill | 技能類型、觸發、條件、目標、效果、各級倍率、冷卻、次數、消耗與排序 |
| status_effect | 套用、持續時間、到期、疊加、驅散、快照與各生命週期效果 |
| owned_instance | 持有武將等級、進階、裝備、培養後數值與資源成本 |
| observation | 實戰原始媒體索引與含不確定性、事件局部先後的觀測紀錄 |

複製適用檔案至 data 對應目錄，替換所有 `template:` ID、顯示名稱、日期與來源定位。先建來源，然後逐欄填寫 source_ids、scope、status；未見到的資訊保留 Unknown/null。

武將與技能需要分別建立實體；references、claims 與 relations 必須引用正式 ID。持有卡的 instance_of 連到 general；觀測 source_ids 連到實際原始媒體。請勿把範本名稱、template:source 或測試值當成正式資料。

完整欄位、可信度與規則驗證流程見 [docs/data-model.md](../docs/data-model.md)。
