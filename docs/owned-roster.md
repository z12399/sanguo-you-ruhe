# 匿名持有卡與活躍配置核對

> 這是 10/31 的舊紀錄。現在的卡、兵法、銘文、道具看 [目前持有](owned-now.md)。

日期：2026-10-31。本輪已把客戶端持有map中的327個實例轉為匿名、完整14欄Card輸入，並全部經真正原生JSON parser與normal BattleCard初始化。這批做的是實例重建與初始profile核對，完整對局次數為0；沒有據此提供勝率、配隊排名或實戰`Verified`。

公開資料為[匿名持有卡](../models/owned-roster-20261031.json)、[原生初始化結果](../models/owned-roster-resolved-20261031.json)。[持有卡收據](../evidence/owned-roster-native-20261031.json)與[活躍配置收據](../evidence/live-active-config-match-20261031.json)保存來源整檔SHA、檢查範圍與失敗沿革；UID、帳號識別、程序位址及逐節點讀取雜湊留在本機私有來源，不公開。

## 327個可運算的實例

兩次分開的持有map採樣都得到327個實例、171個模板。根節點可達性、子父連結、鍵值排序、鍵與Card payload UID、map筆數及header前後讀值均通過；兩次匿名14欄與未知`+0x3a`值亦完全一致。這些是有界一致性檢查，不是原子快照或逐卡每欄的雙讀保證。

| 本次來源／運算範圍 | 結果 |
| --- | ---: |
| 持有Card實例／不同模板 | 327／171 |
| 等級／evolve範圍 | 1–80／0–6 |
| 已裝銘文的非0槽 | 187 |
| 已裝符文／造型的非0槽 | 0／0 |
| 原生JSON完整14欄讀回 | 327／327 |
| 原生getMaxLevel與evolve公式相符 | 327／327 |
| normal profile原生AT／HP與來源float數值相符 | 327／327 |
| 初始化技能向量的唯一SkillID／Prototype | 758／102 |
| 未知u16 `+0x3a`非0實例 | 0 |

空的已裝槽不能證明沒有相應庫存或取得管道。758／102是原生初始化物件的覆蓋數，不是技能exec、全部分支或效果已經實戰生效的數量。

每個公開`uid`僅為1–327的snapshot-local ordinal，`instance_id`也只在這份快照內有意義。原UID與其個別雜湊不成為公開身分。所有`client_constraints.player_legal`仍為null；持有觀測與已知養成限制通過，不代表所有模式、編隊或伺服器接受均已證明。

原始Card中的exp／evolve／bless／lucky／locked及獨立銘文、符文、造型欄均保留。實際戰鬥物件只承接原生constructor使用的欄位；不把14個Card欄位全部稱為BattleCard戰鬥屬性。normal false模式以配置getter產生初始AT／HP，來源float另存，[完整原生初始化文件](native-player-initialization.md)說明與carryover模式的差異。

未知`+0x3a`值保持記錄。本次皆為0；未來非0時，呼叫者須尊重`full_json_initialization_blockers`，不能自行補0。Card尾端對齊位元不解讀為遊戲欄位，也不公開。

## 活躍資料匹配的精確範圍

本機ConfigManager中477個Card記錄、4332個唯一Skill記錄，與同凍結ELF原生loader載入更新快取候選後的離線baseline逐筆相同；本輪重新比較及canonical JSON bytes比較都得到0差異。

| 記錄 | 比較欄位 |
| --- | --- |
| 477 Card | id、shili、rare、pre、cost、maxstar、AT、HP、APL、HPL、female，以及依1–5星的5組有序技能列表 |
| 4332唯一Skill | id、prototype、summon_flag、condition_star_flag、params、conditions |

這是上述12個Card欄及6個Skill欄的結果。名稱、描述、圖片等未列欄位，以及Stage、Strategy、Inscription、Rune、Skin、CardPool、CardGuide與其他CommonConfig內容，沒有因此全部被核對。

候選XML仍保留4333個原始Skill節點、126種Prototype。重複ID900按原生unique-key插入保留第一筆Proto58、參數`[50,1,0,0]`；遮蔽的Proto66原節點仍保存。因此，本次4332個已選唯一記錄所涉Prototype為125，不與raw XML的126混算。

活躍表匹配縮小了這兩個資料域的版本缺口，仍不證明52表整體搜尋路徑優先序、唯一實體檔案producer、未來熱更新或伺服器等價。所讀函式指紋與參考ELF匹配，也不是整個live binary已完成雜湊。

## 普通編隊與成本欄的分開觀測

普通編隊來源保留raw selected deck index2、8槽順序與兩個空洞，6張均已對到匿名實例；兵法為id11、level60、round gate0。ClientInfo的成本上限166、槽位原值8為此來源的觀測，不是通用固定上限。特殊模式可能另傳deck index，不能自動沿用這份普通編隊。

原始context把CommonConfig原XML與記憶體陣列相比，記下銘文L9為0對4、原match flag為false；原檔沒有被改寫。後續[loader審計](../evidence/native-deck-cost-loading-0433-20261031.json)證實原生只讀L1–L8，未寫入的第9槽為static BSS0，故觀測陣列符合已審核的loader-effective值。[成本重驗](../evidence/native-deck-cost-recheck-0433-20261031.json)另保留30筆原生結果。這不是將所有CommonConfig判為已匹配。

## 來源版本與保留沿革

公開roster由builder v1產生；原生327卡結果仍綁同一份roster SHA與NativePlayer source SHA，沒有重新標成新版程式跑出的結果。後續builder v2明拒UID0 sentinel；實際327筆皆非0，新版對同一凍結輸入重建後，除builder provenance外完整JSON相同。新版7項測試與重驗收據另存；原模型、原生結果及v1原碼均保留。

初次in-memory重建比較曾因Python整數dict key與JSON字串key產生假差異；經JSON roundtrip後再比較，資料本身沒有改動。owned-native、active-config與context的失敗run001也保留，成功結論只使用對應run002。

這些新增收據沒有修改正式data的129來源、226斷言、29項Unknown規則及6項戰鬥觀測。接下來可用匿名實例、[配裝／編隊限制](native-deck-constraints.md)及[初始Replay入口](native-replay.md)建立有來源的候選對局；真實戰鬥校準、模式輸入、完整合法性與策略結論仍分開驗收。
