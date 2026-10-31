# 遊戲規則與待確認事項

更新日期：2026-10-31（Asia/Taipei）。機器可讀規則位於 `data/rules/core.json`。

使用者提供的目標是為《三國又如何》建立 AI 攻略、數值與機制模型。官方商店支撐出場速度、牌序、連攜、兵法施放回合及多模式目標的存在，參見 [來源](sources.md)；這些概述不等同於可執行的結算規格。

目前 **18 項核心規則均為 Unknown**，另新增11項地牢專屬待確認規格（`data/rules/dungeon-20261030.json`，詳見 [地牢研究](dungeon.md)），沒有已通過實戰驗證的正式規則。規則問題中列出的防禦、資源、槽位等概念是調查範圍，不表示已證實遊戲一定存在該屬性。

| 規則 ID | 待確認問題 | 狀態 |
| --- | --- | --- |
| `rule:initial_state` | 初始生命、城池、待命區、資源及先手如何初始化？ | Unknown |
| `rule:formation` | 上陣總數、場上容量、位置與重複卡限制是什麼？ | Unknown |
| `rule:entry_timing` | 出場速度如何轉換為回合或時間？受哪些效果改變？ | Unknown |
| `rule:simultaneous_entry` | 同時出場以牌序、位置、先手或其他因素如何排序？ | Unknown |
| `rule:round_boundaries` | 回合開始與結束的邊界事件，以及待命時間何時更新？ | Unknown |
| `rule:attack_timing` | 新出場、召喚或復活武將何時可攻擊，每回合行動幾次？ | Unknown |
| `rule:target_selection` | 普通攻擊與各種技能如何選取合法目標，空位如何處理？ | Unknown |
| `rule:damage_formula` | 攻擊、防禦、生命、技能倍率如何換算傷害與生命變化？ | Unknown |
| `rule:skill_trigger` | 各技能的觸發條件、次數、冷卻、消耗與中止條件是什麼？ | Unknown |
| `rule:simultaneous_skills` | 多個觸發、連鎖反應及打斷如何排序與結算？ | Unknown |
| `rule:status_resolution` | 增益、減益、控制、持續傷害、護盾與治療何時結算與到期？ | Unknown |
| `rule:death_revive_summon` | 死亡、離場、復活與召喚的狀態繼承及結算點是什麼？ | Unknown |
| `rule:victory` | 各模式的勝負、同歸於盡與平局如何判定？ | Unknown |
| `rule:randomness` | 哪些效果隨機？目標抽樣、獨立性、機率與保底如何運作？ | Unknown |
| `rule:round_limit` | 回合、時間、觸發次數或連鎖上限及超限結果是什麼？ | Unknown |
| `rule:rounding` | 各公式在哪一步取整，採無條件捨去、四捨五入或其他規則？ | Unknown |
| `rule:modifier_stacking` | 加算、乘算、覆蓋、上限、來源分組與快照如何處理？ | Unknown |
| `rule:mode_overrides` | 模式專屬初始條件、敵方規則、資源與計分如何覆寫通用規則？ | Unknown |

每個規則保留 value、來源、平台／版本／伺服器／模式、驗證方法、原始觀測與衝突。Unknown 必須是 null；多個假設分開建 Inferred 紀錄。不可用0、空效果、固定先手等值補掉未知規則。

正式模擬須滿足必要規則完整、範圍一致、無未解衝突及通過保留實戰案例；目前 CLI 明確阻擋。軟體人工算例不會把這張表升為 Verified。

2026-10-31已取得教學對等待回合數、正對目標、空位攻城牆與勝利條件的Reported說明，及兩份普通劇情重打的[可見事件觀測](../data/observations/campaign-baselines-20261031.json)。這些縮小調查範圍，但不足以涵蓋同回合排序、所有模式或隱藏效果，因此上表及地牢11項仍全部Unknown；同幀首次可見事件不強加先後。

同日[魔王採集](boss.md)補入六類魔王的包內配置及技能原文，以及現行UI的每輪10次、100傷害得1分、特殊卡額外加分與獎表。116區Lv10研究角色的開戰門檻提示停在字面「%d」，不能把包內boss=30升格為實測門檻；後續28區Lv76既有角色已可開戰。

28區批次另存當輪敵方、六張持有卡與兵法、戰鬥中虎豹騎／典韋／青州兵的詳情面板，以及彼此獨立的試打與正式挑戰觀測。技能文字與面板保持Reported；錄影中的當下值不替代基底值，也不由同幀動畫強加事件順序。[案例模型](boss-model.md)保留召喚、複製、復活、光環、傷害轉積分、加成疊加與取整缺口。上述資料未使29項正式規則升為Verified，實戰適配器仍須以受控及保留案例校準。
