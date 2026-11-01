# 11個SpecialBoss候選：來源／完整輸入獨審

**PASS_BOUNDED_SOURCE_INPUTS，沒有未解來源欄位阻擋。** 這不是正常CLI已支持或native可接受的判定；11個候選目前仍被舊gate拒絕，條件3／14、正式0／14均不變。

直接核對394項，0失敗：原兩版SpecialBoss XML、28個敵方slot的完整14欄、17個完整CardBase行、84個完整選定Skill行與整份CardPool，均由本人另用標準XML解析核對，未沿用作者95／59為本人核數；未執行作者產生器或任何對局。

| 重點 | 獨立核對 |
| --- | --- |
| 1005 | 原順序592／1／136、等級120／200／200、星5／5／4；未沿1015把原王變150級，未塞入1015護衛Card2。 |
| 1003／1013 | 原順序[68,597]，primary597留index1；護衛68分別Lv200／300，不換序。動態Card+10 position保持null，不冒成初始vector index。 |
| 1010 | 原第一卡583，沒有用Battle.icon=582替換。 |
| Card14與技能 | 原id／level／star／ins／rune逐欄保留；缺少gear及UID／exp／bless／skin／evolve／lucky／locked的0明列模板假設。AT／HP逐項依配置term先F32轉整數，再base＋(level−1)×growth的來源投影相符；這只是明示raw輸入，不冒成false-ctor實際有效值或server最終Card。全部原技能有序向量／raw attrs／children保留。 |
| BP／tuple／上限 | Battle XML部分level／icon／HP／StrategyID／StrategyLevel保留；gate7、匿名／中性補欄明示假設，未把AI7當作gate來源。response T刻意選XMLbaseHP，明示合成滿血假設；不當實收serverHP。limit40→80與原正值callback乘2路徑相容，僅為顯式選定配置的離線上限。 |
| 模板範圍 | 除列明的target／敵卡／BP／tuple／上限／attribution及up的3a向量長度外，其餘root欄位與1015模板相同，含完整六卡alias、down BP、tape、八short clock、Auto、成本及預算。 |
| 特別欄與召喚 | 完整BossInfo raw保留Special／Abandon與其他子節點，沒有偷偷改套bonus或形成合法性結論。specialinfo仍空；pool未預插入敵陣。原direct skills／完整pool保留不等於已驗全部動態召喚、wrapper與subskill閉包。 |
| 日曆 | 已親讀getNowBoss及DateTime(long)完整保存函式，另從凍結ASM完整擷取DateTime::now與ClientInfoManager::getServerTime橋接。now取調整後server time，long ctor用localtime，weekday=(tm_wday+6)%7，Monday0；getNowBoss取weekday×24+hour、start含／end不含、末個符合row。凍結配置1005為Saturday10–15、1015為18–23，不能冒成現行server開放時間、台灣時區或實測時鐘。 |

目前的具體執行阻擋：

1. rotation.TARGETS仍僅1100／1015，11份保存normal check都在supported_rotation_resource_config_pair拒絕，VM／ELF／native constructor均0；1015控制成功只是既存作者的source check收據，不是本審重跑。
2. 現行ENEMY_SOURCE及io.load_sources固定舊兩目標index／dependency；候選outputs index不是可直接冒用的canonical alias。要一個版本化後繼保留原兩目標、追加11目標及全部來源pin。
3. rotation.py仍硬要求primary index0，1003／1013必須改成來源綁定index1及Card597；scoring／report的第二份兩目標allowlist亦須統一遷移。不能靠換序或假標1015通過。
4. 完成整合與純來源／輸入驗證後，真正effective birth、穩定primary量測、main＋完整coldCP、D(t)及假設估分仍須另行有界驗收，才可增加條件分子。本收據不授權native。

所有來源與候選未被修改。原calendar evidence引用選錯的舊稿、count-label更正及歷史失敗保留；本審沒有失敗核對。0 VM／ELF／native／live／帳號／網路／ADB／CU／正式檔／Git操作，只寫本審目錄。不擴125族、韓當或P340。
