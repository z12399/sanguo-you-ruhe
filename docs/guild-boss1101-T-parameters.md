# 今日1101共享HP T：有界離線入口

schema2的明示T參數入口已接受1／1：兩個T情境，各main＋完整coldCP，共4個原生終局，均324exec／UI12。Control142項、odd141項獨立核對通過，1417個完整跨T差異全部按原對象／caller／寫入來源分類，0未解、沒有丟欄或正規化。它們是同一Auto-from-start控制profile下的兩個T，並非新做兩種控制profile，也不是全部T／338／14關完成。

```powershell
python -m sanguo.guild_boss check --scenario models/guild-boss1101-scenario-v2-odd-T.json --lineup card1 card2
```

正常`run`入口沿用既有明示library與新output規則。schema1仍固定`[0,131274920,500000000]`，recorded仍是原手動5／2／3＋Auto，不接受T或持有alias跨域覆寫。原v1六models、binding、接受與raw都未回寫；新正常binding-v2精確綁21個active＋78個外部正式來源，原75完整保留。

T必須是精確signed32整數，不能經float32或以缺值補0。此literal-current-HP profile收明示0至500M：500M取自保留的third／HPBase與原resetAttribute的min(T,500M)，不是已驗server上限。0只通過明示條件輸入邊界，未驗自然終局或實服開戰合法性；負值及超過此literal範圍會改路徑或飽和，未擴到raw tuple實驗。應只將使用者真正提供的T標為attribution.shared_current_hp=user_provided，固定position／third歸因分開。

| 本批明示假設 | 初始logic T／首次原reset HP | 原HPBase／maxHP | 終局T／王HP | 王已知候選與正回傳下界 |
| --- | --- | --- | --- | --- |
| 131274920控制 | 131274920 | 500M／500M | 131270422 | 4498 |
| 131274919奇數 | 131274919 | 500M／500M | 131270421 | 4498 |

兩者完整Card14與裝備、敵方、BP、牌序、RNG、time8及控制全同；只改明示T與其版本／來源metadata。奇數T若誤轉float32會回原131274920，這次原ABI與首次reset都精確少1HP，確定參數沒有失真。首次完整state差為view0的context.T_current；後續HP／logicT／原傷害觀測快照等1417個差異全保留。這兩個數字是預先固定的scenario_assumption，不能稱為使用者／server新觀測。

控制組完整main／CP gzip與原v1兩卡b1edf…逐byte相同，metrics亦是原aa02…完整bytes，依既有正式檔canonical alias重用，沒有改舊範圍。奇數T的新完整main／CP、metrics、兩場journal及每份request／plan／auth／scenario／結果／CSV／summary／assumptions均可還原。CSV保持原CRLF。兩次process約70.1497／69.2171秒；沒有新增遊戲操作。

獨立classifier001原先有2個terminal_tracked_copy的logicHP欄位未分類；原helper與needs_review報告保留。002按正式archive的完整playerDie來源補分類，沒有改raw、T、模型或忽略欄位。9個完整T producer／consumer來源、25 source candidate、host／helper／版本、root051／052／053／055／056及原生前預測／採用／logs全有原日期和hash定位。pre-host歸因guard舊body亦按原binding hash精確還原，標為歷史來源而非新增測試。

初始500M到T的setup clamp不是傷害；signed net、request、原回傳、候選分欄。gross／server積分公式／合法性仍null，T=0自然終局及其他T／牌組未驗。這批不新增策略排名、不升完整族、0／14、G或A–H；原生producer／runner／runtime／observer／metrics算法未改，只有版本／驗證／來源binding及T metadata。

見[有界接受](../models/guild-boss1101-T-parameter-acceptance-20261101-v1.json)、[完整保存](../evidence/guild-boss1101-T-preservation-20261101.json)、[來源與輸入還原表](../evidence/guild-boss1101-T-source-restoration-20261101.json)、[控制獨立核對](../evidence/guild-boss1101-T-control-independent-20261101.json)與[奇數獨立核對](../evidence/guild-boss1101-T-odd-independent-20261101.json)。原始歷史許可只供查證，不作新執行授權。
