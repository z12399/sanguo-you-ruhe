# 六類技能的兩個 raw byte 不屬於技能旗標

2026-11-03；Google 國際 Android 0.43.3／102 的固定 arm64 原生庫。後續來源查核已確認：本次董白跨通路差異中的 `active_byte_raw`／`executed_byte_raw`，在六個選定類別中讀到了技能物件配置範圍之外，不能當成它們的 active／executed 旗標。原生戰鬥輸入、凍結 observer、全部原 raw 與先前接受收據均未修改。

[完整來源診斷](../evidence/observer-raw-field-boundary-20261103.json)保留生成時待審狀態；[獨立來源與全差異重算](../evidence/observer-raw-field-boundary-review-20261103.json)已接受下列有限結論。這是觀測欄位的解釋修正，沒有新增 native 或實戰。

## 已確認的配置邊界

`ConfigManager::createSkill` 的六個工廠分支，皆先呼叫 `operator new(0x58)`，即配置88 bytes，再傳同一指標給各自建構器。完整建構器沒有呼叫其他函式、沒有替換x0，最大寫入邊界是exclusive 88。共同尾段的vector assign只處理父物件內+0x40的子物件及其另配buffer；factory最後仍返回原88-byte父物件。

凍結 `Observer.skill` 卻對所有類無條件讀取指標+0x88與+0x89，即十進位+136與+137。這兩個位置超出上述六類的0–87範圍；配置器可能有對齊或鄰接配置，不會使它們自動變成該類的合法語義欄位。

| Prototype／本條SkillID | 類別 | active欄差異數 | executed欄差異數 |
| --- | --- | ---: | ---: |
| 7／1433 | ActiveSkillAttackDown | 122 | 122 |
| 10／3294 | ActiveSkillAlienate | 145 | 145 |
| 12／7025 | ActiveSkillDivineDamage | 210 | 210 |
| 42／1816 | ActiveSkillSuppress | 114 | 114 |
| 92／7027 | ActiveSkillCriticalByMale | 105 | 105 |
| 98／1438 | ActiveSkillConjureRandom | 3 | 3 |
| 合計 | 六類 | 699 | 699 |

審查由固定ELF跳表重新導出六個case，核完整factory、constructor、共同尾段與buffer分配，再直接讀兩份完整raw重新比較；全54,670條差異的path／舊值／新值與原保存diff完全相同。其中這1,398項恰好只屬上表六類。

## 對既有董白結果的影響

正常B與明示假設入口B的全部2,223份完整戰鬥view、initialization、terminal仍相同，各自main與完整coldCP也仍逐byte相同。王傷害與35條怒擊等機制主張由原生API、HP寫入、解碼狀態核對，沒有依這兩個raw欄作判斷。

原本的「兩個raw byte語義未決」現可在六類範圍內收斂為：它們不是該技能物件內的旗標。跨通路完整observer raw仍不相同；不刪欄、改值、過濾差異後冒稱原件逐byte相等。來源／實際結果兩階段和原pending文字各有原件可追。

## 保留的未知與後續約束

- 尚未識別被讀位置真正屬於哪個鄰接物件。兩byte差值+80／+5與位址偏移0x550的低位相符，但不據此宣稱完整分配器因果已解。
- 本次只審六類。其他119個Prototype的配置大小、欄位offset及型別不能自動繼承。
- 未來觀測器版本須先以配置邊界與來源型別檢查欄位，缺乏型別證據時保持未知；舊frozen版本與其證據不原地改寫。
- 沒有把單條跨通路戰鬥view一致外推為所有輸入、全遊戲或實服等價，也不提升完整技能族接受數。
