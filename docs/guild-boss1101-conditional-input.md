# 今日1101：可換持有輸入分支的兩卡原生驗證

2026-11-01。Google國際Android0.43.3／102、凍結31ee與2026-10-31快取。這批只驗同一後端能接受不同持有輸入，兩卡card1／card2（109／28）、成本34為格式案例，沒有策略推薦含義。完整Card14與既有裝備原樣保留，未登入或消耗任何新試打／挑戰。

| 項目 | 結果 |
| --- | --- |
| 輸入與來源 | 120份pin保持；其中前116與原基準完全相同。7張初始卡的Card14、BP、RNG、八short時間及tuple逐欄讀回 |
| 控制 | 原構造Auto `[1,1,0]`；沒有舊manual／Auto投影。step23實際為5／2／2，仍自然繼續，未硬鎖舊5／2／3或11張卡 |
| main與CP | 各324exec、325完整views；兩份完整解壓語義及gzip bytes全等 |
| 觀測 | 每場688新事件＋152內建、兩場合1680；156對API、99對skill、77 HP stores，0未配對 |
| 終局 | native24／UI12，我方牆0；Card109仍state2、HP380，不能稱兩卡全滅 |
| 王體 | setup500M→來源推導T131274920→終值131270422；battle-net及9筆正回傳4498 |
| 其他對象 | 護衛回傳11497、敵牆回傳2940；請求、回傳、可用HP候選與完整gross分開 |
| 審核 | 獨立590／590，審核者0新VM／ELF／UI／私檔／Git |

逐回合候選見[CSV](../evidence/guild-boss1101-conditional-curve-20261101.csv)；完整gross、server積分公式及3%加成仍null。它們不從4498、舊144051或2116反擬合。原生終局與觀測CP相等不等於完整guest memory逐byte相同。

今日1101在顯式輸入／假設下的條件後端可執行另列1／1；正式可換陣容CLI仍0／1，焦點實服輸入0／14、C10／125、A–H0／8不升。只驗這一套兩卡輸入，不把338個來源組合器的逐卡Card14回查冒作338套戰鬥完成。

根代理第一份授權helper誤把卡陣列放在`cardsdown`，在任何ELF／VM前失敗，授權檔未建立；缺授權的runtime亦在VM前被拒。新helper只修只讀斷言到`playerinfodown.card`，原request與後端不改，成功授權後才另行啟動本兩場。原014、失敗與015保存。獨立review001的587／588則是審核者錯把Unknown/null要求False；002只修predicate並核全部原輸入hash未變，原稿與失敗保留。

這批推進B／D／G／H條件輸入及度量：生存不能只用場上卡HP判斷，牆與場位也須入模；沒有因此提供最優配隊。下一步為正式一指令入口、九技的API差分及分域計分校準。來源與raw見[保存索引](../evidence/guild-boss1101-conditional-preservation-20261101.json)、[獨立收據](../evidence/guild-boss1101-conditional-independent-20261101.json)及[安全觀測](../evidence/guild-boss1101-conditional-observation-20261101.json)。
