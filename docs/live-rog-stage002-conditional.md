# 第二場地牢：終局前固定的條件預測

日期：2026-10-31。Google國際服28區，APK0.43.3／102、UI0.43.3.18的當次實場。凍結ELF及快取候選配置與前批相同；server規則版本未知。[證據收據](../evidence/live-rog-stage002-calibration-20261031.json)分開保存來源、原生運算、發布、影像與失敗。

**已先固定的條件數值預測，與實際UI12勝利、城牆16843／2130、四個場位AT／HP及四次兵法序列相符。** 但預註冊字面的「不中斷Auto-from-start」沒有發生：遊戲自然停在UI3的第一個兵法可用點，根代理在發布後才按一次自動。此偏離保留，不能宣告嚴格政策流程或完整G通過。

## 預測固定與來源

沿用七張卡有序編隊`[49,4,41,106,52,206,7,0]`，成本119／124，雷暴ID1／Lv60／智能turn0。八格原向量與壓縮七張戰鬥Card分開；這是採集用編隊，沒有評為最佳配隊。

批准的[preinput registration](../evidence/live-rog-stage002-preinput-registration-20261031.json)在新對局來源及VM運算前，先以commit `8eedfb7f91b4719de9ac5c1c18c42e143feaadc2`推送，GitHub工具讀回相同6315B。未事後改寫原註冊或第一場posthoc。

worker先預載八表；錄影開始、暫存媒體有正長度後，唯讀collector先驗舊Replay為strategy0才armed。15次候選仍不符合新來源，全部保留；第16次於14:59:12.772656 UTC釋出新gate，來源為7對8、strategy1／Lv60、完整BP／Card、256B tape、RNGposition0、八個raw時間short全0與空command prefix。這只辨識當次初始Replay備份，不證明戰鬥尚未行動，也不把0當日曆時間。

錄影ready記錄引用的是當時391B啟動log；錄製完成後同一log按原工具追加到578B。整合另核舊391B前綴hash完全相同，不冒稱目前整份log仍是舊hash，也沒有改寫原ready。原生receipt的`attributed/replay/...`則是內存輸入命名空間，以原驗證器與相同JSON序列化重算bytes／hash，沒有偽造一個曾存在的磁碟檔。

投影只按預先規定將`turnofstrategy=[]`交原生Auto，原來源commands另存；預測兵法必須以前綴開頭，否則失敗。沒有事後挑施放點、改牌、換tape或替換失敗候選。原始新來源及輸入分別保留本機與[公開匿名輸入](../evidence/rog-stage002-input-20261031.json)。

## 原生預測與實場對照

原生入口為`rog_start`、boss tuple為None；492個microsteps／493個完整觀測snapshot後到原生23（UI12）。max80仍為正常Rog靜態路由的明示條件值，初期live snapshot為torn，沒有成功讀到實機max，不能將它補成已驗值。

| 項目 | 先固定的預測 | 實際可核來源 |
| --- | --- | --- |
| 勝負／回合 | 我方勝，native23／UI12 | 影片UI12勝利banner與結算modal |
| 城牆HP | 我方16843、敵方2130 | 215秒原尺寸影格；214秒敵城2338仍在動畫，不作終值 |
| 我方第0格：Card4／張郃 | AT1133、HP2124 | 215秒畫面 |
| 第1格：Card52／嚴顏 | AT770、HP5260 | 同上 |
| 第2格：Card206／張苞 | AT618、HP2852 | 同上；213秒仍有數字插值，不作終值 |
| 第3格：Card7／王異 | AT705、HP3400 | 同上 |
| 我方兵法native turn | 5、11、17、23 | 稍後真Replay commands完整同序列 |

圖像不顯示唯一CardID；ID綁定來自原Replay／native來源，圖像只核名字／形象、場位與可見數值。原生終局保留16個不同實例，不能按同名或同template合併場上與墓地記錄。敵方場上已空，但完整live zones、hidden effects、maxHP、RNGposition與queue均未取得全量終局對照。

稍後Replay和初始來源的state遞迴比較共有15個差異節點：commands由空變成上述四值，以及JSON6／native8時間欄更新；兩側BP、全部Card14、tape／position、Special及其餘欄逐值相同。Replay是初始備份，不能把它當終局BattleCard狀態。

## 時序成立的範圍與政策偏離

[預測](../evidence/rog-stage002-forecast-20261031.json)於14:59:15.575325 UTC落盤，commit `f119aaacfcd8136aa6f429ad8d5548d3344b98d9`於14:59:39.427867推送完成，14:59:41.065944核實遠端HEAD。發布lag25.490619秒，小於註冊180秒；GitHub工具另讀回三檔逐byte相等，原publication收據當時的pending標記未回填。

獨立影片審核採15:01:28 UTC為**第一個可見終局結果**的保守下界：真正host截圖的開始時間、UI11仍無結果，後續同一段影片才出UI12勝利。遠端核實早於此界106.934056秒。scrcpy啟動時間沒有冒充首幀UTC，Replay日期也沒有用作影片時鐘。實機`BattleLogic.battle_end`實際寫入UTC仍未知。

發布後截圖及影片121秒仍見UI3的釋放／下回／自動；根代理15:00:11.295373開始、15:00:12.709832完成一次Auto點擊，122秒出雷暴與跳過。沒有手動釋放兵法或按下回。實際四次command同預測支持這次事件排程的條件吻合，**不能因此說字面Auto-from-start已實現**；原註冊政策未整體通過，G=false。沒有把這次改名成無偏離的保留實場。

錄影599.826356秒、1080×1920、H264、10127幀、無audio；完整解碼exit0但保留22行non-monotonic DTS警告，不稱clean。獨立視讀為有界影格取樣與終局區間細查，沒有稱正常速度全片審核或逐事件驗收。原錄影與含識別資訊的原圖只留本機。

## 成功後的模式狀態

勝利modal時、返回地牢後各採一份v2 cache：progress_raw與highest_progress_raw由0變1，prebattle_selection_gate_raw由1變0，其餘公開state逐值相同。畫面顯示最大關數1、太史慈第2關。這是一次成功後的觀測轉移，不是全部server關卡公式或回覆封包認證。

按地圖挑戰只出五選一新銘文popup，沒有開始第2關戰鬥；此時cache又與返回時全等。候選仍須追真正popup response，不能將RogInfo的opaque向量按外觀改名。沒有選取、賦予、改動或熔煉銘文，也沒有分解卡牌；主帳既有裝備未操作，元寶維持8075。

初期live Battle快照torn、稍後穩定結算採集為not_battle_scene，失敗各自保留，沒有從勝利圖或Replay填入缺失state。mode15／aux0僅為稍後原碼／GOT／guard雙讀的當時值，不是初始或送出RogEnd時的flags，更不是server acknowledgement。

本場新tape與前一場不同；不能用一次無兵法敗北、一次雷暴勝利就推兵法提升勝率。全模式、全部技能分支、跨層server、合法性與完整A至H仍未通過；正式129來源／226斷言／29Unknown／6觀測不變，不提供配隊推薦。
