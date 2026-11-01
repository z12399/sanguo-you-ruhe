# 今日軍團邪神：三個持有卡機制方案

更新：2026-11-01。固定同一份1101張遼條件情境與256-byte亂數帶，三隊都以原持有Card14及既有銘文跑到UI40，並各完成一次完整冷配置重播。本批沒有Computer Use、登入或實戰消耗。這是已預先固定的三個機制假說，不是排列搜尋或最佳陣容認證。

## 原王曲線

下表的D是**原始王物件的已知settled HP損失候選小計**，正回傳下界本批恰相同。不是全敵傷害、共享HP淨差或已認證gross。伺服器分數仍待校準；「條件估分」只是假設這份小計就是基底時的有限假說包絡，不能當成實服上下界。

| 預固定方向 | 成本 | UI10的D | UI20的D | UI30的D | UI40的D | 原王條件估分 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 長戰成長growth | 123 | 23,748 | 106,850 | 222,976 | 370,558 | 3,634–4,150 |
| 生存／輸出替換survival-output | 123 | 26,092 | 114,996 | 234,532 | 385,004 | 3,752–4,427 |
| 前期爆發候選early-burst | 124 | 31,502 | 125,774 | 243,820 | 379,810 | 3,645–4,367 |

![三個固定方案的原王已知候選曲線](../evidence/guild-boss1101-mainline-20261101/curves.png)

前期爆發候選在UI10／20／30領先，但替換版在UI33超過它，UI33–40都維持領先，終局多5,194。替換版與成長版只有最後一個完整實例由左慈換成龐德，同成本22；兩隊都打滿40，後者原王候選多14,446（3.89845%）。最後十回合三隊分別再增加147,582／150,472／135,990，因此不能只用上場戰力或前十回合排方向。

這個「前期爆發」候選實際也存活到40回合，沒有實現放棄後段的短命極端。它對所有敵卡的條件估分14,294–17,025，遠高於只看原王的3,645–4,367；AOE／清隨從的收益必須與王體分開。使用者的目標仍是打在王本體的總量。

## 完整實例與機制前提

| 方向 | 固定出牌向量（匿名實例／CardID） | 選入前的來源假說 |
| --- | --- | --- |
| growth | 孫尚香card47／24、諸葛果card260／155、呂布card192／25、董白card194／153、王越card190／65、左慈card195／64 | 群療、生命成長與攻擊成長；左慈的物理上限及複製召喚參與生存與輸出 |
| survival-output | 前五個實例及順序相同；最後換龐德card214／157 | 在同成本下以既有高AT、幻化及固守替換左慈的完整技能組，觀測生存與總輸出是否交換 |
| early-burst | 龐德card214／157、呂布card192／25、童淵card146／62、張郃card58／4、張繡card172／41、鞠義card151／76 | 原幻化／吞噬、多次攻擊及降臨傷害集中前期；吞噬與死亡可能餵王加攻，不能當免費收益 |

以上是選入前的機制假說；數值曲線本身不證明每一條支援鏈都成立，也不證明單技能的邊際因果。左慈與龐德有不同召喚、國別與RNG消耗；同一外部亂數帶不表示每個後續事件取到同一個byte。本批只比較三套完整實例的固定情境結果，沒有改裝備、添不存在的卡或把稀有卡假定滿星。

機制caller的獨立核對另隨保存索引提供。群療分母、吞噬、死亡餵王與王越複製等，只有原trace／完整來源支持的觸發才能列為實際機制；數值碰巧相同不當成實例或技能身份證據。永動、所有RNG、所有卡與完整125族仍未驗收。

## 可重跑指令

使用[正常CLI](guild-boss1101-cli.md)，先安裝本專案native選配依賴，`check`只需正常套件。以下以同成本替換版為例，輸出目錄須全新：

```powershell
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1101-mainline-survival-output-scenario-v1.json --lineup card47 card260 card192 card194 card190 card214
python -m sanguo.guild_boss run --scenario models/guild-boss1101-mainline-survival-output-scenario-v1.json --lineup card47 card260 card192 card194 card190 card214 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild-runs/survival-output-new001
```

另外兩隊的情境為`guild-boss1101-mainline-growth-scenario-v1.json`與`guild-boss1101-mainline-early-burst-scenario-v1.json`；搭配上表原alias順序。情境仍保留原兩卡／兩零宣告，正常`--lineup`負責派生六卡的有效向量，沒有另造六零檔案繞過先前CLI問題。每次由指令保存有效scenario、完整request、原生raw、curve及conditional-score。

三隊共用明示T=131274920、位置0／third500M、既存敵卡／BP／時間／Auto及native上限80；觀測終局是UI40。size6是情境假設，成本166來自凍結來源，不從八個牌組保存槽推人數。唯一共同host預算改為600秒，不改遊戲數值。server最終Card／BP／tuple／RNG仍未閉合；見[真正需要伺服器觀測的缺口](guild-boss1101-live-gaps.md)。

後補[原事件與caller歸因](guild-boss1101-mainline-mechanisms.md)已確認選入假說的實際界線：董白／王越在兩長戰版、鞠義在前期版均未見上場；實際成長由諸葛果3394及3399／3404等已觸發鏈提供。左慈造的是我方587，current HP／AT1但base／max HP300000；不是王越複製魔王。三場未有王7026增攻端點，不能把其他批次的死亡規則冒作本場已觸發。接著只把王越190換為原夏侯霸206的[抗緩步對照](guild-boss1101-no-slow.md)，確實填第五場位，但原王已知小計降至350204；這個負結果保留，沒有回頭挑牌或seed。

三個指令完整main＋coldCP分別耗142.66／129.31／138.06秒，各main為2236／2010／2464 exec；這些時間含初始化、觀測及CP，不是純戰鬥效能，也尚未量測平行吞吐。足以先選少數機制假說比較，不據此估算大規模窮舉效能。

完整資料見[比較模型](../models/guild-boss1101-mainline-comparison-20261101-v1.json)、[曲線CSV](../evidence/guild-boss1101-mainline-20261101/curves.csv)及[四場保存索引](../evidence/guild-boss1101-mainline-preservation-20261101.json)。四場含成本166的輸入邊界，共4main＋4CP；64個原始alias、741,495,721B含完整journal以四個可逆bundle保存，main／CP僅在完整bytes相同時去重。A–H完整0／8、C10／125、焦點輸入0／14及server分數Unknown保持。
