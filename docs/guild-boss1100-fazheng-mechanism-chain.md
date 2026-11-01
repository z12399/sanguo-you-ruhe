# 軍團1100：法正的法傷、王的弱點與群療連鎖

在同一組明示離線條件下，六卡第五位由王越換成法正，**王本體已知傷害候選34347→46893，增加12546；成本123→121，終局UI12→13**。這次找到了可實際啟動的「法術打王→王受法增傷→法正依傷害群補」鏈，但首補晚於前排死亡，沒有形成永動，也沒有打滿UI40。

來源日期2026-11-01，Google國際版Android0.43.3／102、凍結原庫`31ee9c66…a1e4a`及固定runtime配置候選。[原1100情境](../models/boss-rotation-guild1100-scenario-20261101-v1.json)與[法正情境](../models/guild-boss1100-fazheng-magic-heal-scenario-20261101-v1.json)沿用相同敵585、BP、三值覆寫、原RNG帶、時鐘、Auto及80內部turn上限；這些仍是明示條件，未稱當前server輸入。原Card14與既有裝備完整保留，沒有改銘文或帳號。本頁整理已完成的離線結果，不需Computer Use、登入、Android模擬器或挑戰次數。

## 比較的是哪兩隊

|輸入順序|兩隊共同的卡|持有實例alias／CardID|
|---|---|---|
|1|孫尚香|`card47`／24|
|2|諸葛果|`card260`／155|
|3|呂布|`card192`／25|
|4|董白|`card194`／153|
|5|基準王越 → 新法正|`card190`／65 → `card161`／80|
|6|龐德|`card214`／157|

法正使用來源中原有銘文2243；這是完整卡片與裝備的一次替換，沒有抽掉技能作消融。持有alias只是匿名實例識別，與CardID分開。六卡／成本166為這份scenario的明示限制，未當成所有模式的實服規則。

|已完成的觀測|王越基準|法正替換|
|---|---:|---:|
|成本|123|121|
|原生exec／pass|373|380|
|終局UI回合|12|13|
|原王已知settled候選|34347|46893|
|無加成100傷1分的條件投影|331–343|457–468|
|main／完整coldCP|各1次，整份gzip相同|各1次，整份gzip相同|

法正場原王34筆BASE合計46893，已知正回傳也是46893；原王HP由500000000變499953107，這場沒有觀測到原王HP增加，故net恰好相同。**三者相等仍不把它升成certified gross或server積分。** 條件分數只把已知小計作假設基底，分別整場與逐BASE call取整，無國別加成、不套1101的3%或2116實測；不是信賴區間，也不是實服得分界限。

![兩隊原王已知傷害曲線](../evidence/boss-p235-mechanism-20261101/owned-comparison.svg)

[曲線JSON](../evidence/boss-p235-mechanism-20261101/owned-comparison.json)與[CSV](../evidence/boss-p235-mechanism-20261101/owned-comparison.csv)保留逐回合值。UI7為3292／6441，UI12為34347／42734，法正隊UI13再到46893。圖中基準在UI13維持34347只是終局後累積線延伸，沒有合成一個基準新回合。

## 為什麼這三段可以連起來

法正3284／P2「暴電4」的原參數為`[800,40,3,100]`：依當次攻擊，以原float32步驟計算800＋40%攻擊的魔法請求。當前只有一個原敵585，並未驗證這個技能打三目標時的所有互動。

原王的7040／P235是`[200,2]`，其局部算法先把200加100，再按float32算三倍。它在受魔法流程的type12同步觸發／計算，之後queued exec只設done，不再乘第二次。[完整P235規格](native-prototype235-magic-vulnerability.md)已有兩固定manifest全selected定義的獨立接受；**本次法正場沒有hook原calc，不能把這場當成額外量到所有三倍中間值。** 這場看到的是原法術caller、王235的onTrigger／exec、精確receiveMagic→BASE呼叫點及數值相符，完整calc差分屬另一批證據。

BASE返回後，原receiveMagic流程只掃**實際施者自己的**type15技能。法正3289／P236「恩怨4」為`[120,100,1]`，在這條單敵鏈中以傷害返回值的120%分攤給當時場上己方受療項目，再由原F32步驟轉整數。回復請求與HP實增分開計；滿血者也可能收到請求，但不增加HP。

五次法正施法的實際鏈如下。n是原heal呼叫的項目數，沒有擅自改成不同target的去重數。

|UI|施法前AT|gate觀測incoming|原王BASE返回|群療n|每項請求|實療合計|
|---|---:|---:|---:|---:|---:|---:|
|7|732|1092|3276|4|982|0|
|8|1032|1212|3636|4|1090|3270|
|9|1032|1212|3636|4|1090|1410|
|10|1032|1212|3636|3|1454|1454|
|11|1032|1212|3636|2|2181|2500|

五次3284對原王BASE共17820；五輪共**17次**治療請求（4＋4＋4＋3＋2），請求量21372，**實際HP增加8634，溢補12738**。舊人讀收據的19次為誤記，原稿保留；[次數更正](../evidence/boss-p235-mechanism-20261101/heal-count-erratum.json)按原P236 exec的呼叫範圍與施者指標計數。不能把heal函式的W0當實療，也不能把理論療量全算成額外生存。

第一條可定位事件是`3284 entry317 → gate318(true、incoming1092) → 王235.onTrigger320 → 235.exec323 → 原receiveMagic的BASE325(3276) → 法正236.onTrigger328 → exec330 → heal331/333/335/337`。它按原owner、target、caller及先後關聯，不是挑同額事件拼接。[逐鏈收據](../evidence/native-prototype235-owned-fazheng-partial-chain-20261101.json)保留全部五條及實療。

本場只有單一原敵、每次只有一筆原施法的BASE→type15寫入鏈，故可作上述來源支持的歸因；P236的+68傷害slot沒有直接旁錄，**不外推為多目標逐hit FIFO**。多目標後續命中可能覆寫slot，需另按實際caller判斷。

## 啟動瓶頸在同一回合內

孫尚香在UI7、內部turn13、step112被原王2499／P205物攻反彈930，HP353→−577，event182已進墓地。第一輪群療要到step144／event331才開始，雖同樣顯示UI7，仍然來不及救她。

首補對象是諸葛果、呂布、董白與**法正本人**，四人當時全滿血，4×982＝3928請求全部溢補；龐德尚未進場。來源鏈啟動不等於資源回到需要的位置。後續確有8634實療，卻沒有「關掉群療但其他一切不變」的對照，不能斷言它保住哪次死亡。

法正UI7入場、UI11離場；此場普通出牌容量與順序使龐德由基準UI7延至UI8入場，最後由UI12延至UI13死。孫尚香、諸葛果、呂布並沒有一起活得更久。法正末段先受7025按當時生命上限取50%的3130，再受普通2520，HP2098→−422。終局晚一個UI回合，不代表已建立40回合穩態。

## 原銘文是第二條輸出與成長支線

法正原有的2243／P65會從隊友技能建構法正owner的臨時技能。這場第一個原複製發生在UI7：董白3352／P85把王AT1200→900，法正AT732→1032。首發暴電已先結算3276；往後四次gate輸入由1092變1212，BASE由3276變3636，包含這300點加攻的效果。

UI8另見複製呂布332／P60，百分比路徑對原王BASE1400；UI9、10複製董白3347／P7。UI11雖有P65入口，沒有巢狀clone入口，不能稱第五次複製成功或補猜原因。法正自己的3294／P10、其餘隊友與牆傷路徑也仍存在。

因此，12546是**完整替卡的整隊差額**，不能拆稱P235單技能收益、群療淨收益或最佳隊。兩場輸入RNG帶相同，但末位置88→102，牌序、場位、複製與動作數已改變，後段不再是逐事件使用同一個隨機值。[A獨立實際收據](../evidence/native-prototype235-owned-fazheng-partial-review-20261101.json)有2484項輸入／raw／CP核對，另有78項機制核對；兩者不等同全遊戲或實服驗收。

## 尚未跑的來源提案：韓當、孫權與王的複攻

另一個值得測的資源循環，是讓韓當偷攻、王從真正正對角色複攻，再補回可偷的攻擊池。這只是**來源提案，沒有執行C陣容，也不保證收益或40回合存活**。[來源交接](../evidence/boss-p235-mechanism-20261101/conditional-feedback-source-review.json)保留原source-only狀態，[斷點補充](../evidence/boss-p235-mechanism-20261101/conditional-feedback-source-spec.json)列出反彈及施者自己的type15限制。

韓當2971／P85的`[101,10,5,1,100000,0]`是依目標當前getAttack的10%作F32／轉整數，每名上限100000；要求counter>1，且a17每次都檢查同邊孫權Card17在field，手牌或牌組不算。它轉移的是AT，P235不放大這個偷取量。[完整來源解讀](../evidence/boss-p235-mechanism-20261101/conditional-feedback-source-base.json)另列全部前提與stored／one-turn區別。

王7024／P64的`[100,0,99999,0]`只複攻：真正正對且state2的角色getAttack高於王，才將stored AT改至來源攻擊與`王ATBase×99999`上限之內。本選定585的ATBase1500，來源上限為149998500。王copy不消耗對方AT，因此在資格、站位及生存都維持時，確可重新生成可偷的AT，不能把初始王攻擊當整場固定總池。

但getAttack是stored與one-turn AT的W32和；copy寫stored沒有扣one-turn，所以不能一律寫「copy後王總AT等於韓當」。真正要驗的是同一韓當instance依序偷攻→王正對他且copy→同一韓當再偷攻，逐段保存stored／one-turn AT、位置、孫權state2、counter、魔法資格及中途writer。任何一段不明就保Unknown。

這條鏈也有反作用：韓當普通攻擊可能受到2499反彈，攻擊長大反而更快自傷死亡；王本身還有7025半上限真傷與普通攻擊。**韓當自己的法傷不會自動啟動法正3289群療**，因為type15掃的是實際施者自己的技能；C原六卡也沒有法正。若另案由法正2243複製韓當法術，施者改成法正，是另一條需要真owner見證的路徑。這些斷點未測，不能把來源上的正回饋寫成永動機。

## 重跑與查詢

在專案根目錄使用正常CLI。原庫留本機，須符合凍結版本；輸出目錄必須是尚未存在的`outputs/`子目錄。

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1100-fazheng-magic-heal-scenario-20261101-v1.json
python -m sanguo.guild_boss run --scenario models/guild-boss1100-fazheng-magic-heal-scenario-20261101-v1.json --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild1100-fazheng-NEW
```

`check`只核完整輸入／來源，不執行戰鬥；`run`才執行固定輸入main與完整coldCP，產生curve、條件估分及假設。此指令是可供另次重跑的入口，本頁整理沒有再跑一場。原始結果、[法正曲線](../evidence/boss-p235-mechanism-20261101/owned-fazheng-curve.csv)、[假設](../evidence/boss-p235-mechanism-20261101/owned-fazheng-assumptions.json)、[條件估分](../evidence/boss-p235-mechanism-20261101/owned-fazheng-conditional-score.json)與[事前預鎖](../evidence/boss-p235-mechanism-20261101/owned-fazheng-preregistration.json)均可回查。

```powershell
python -m sanguo.query prototype 235
python -m sanguo.query skill 7040
```

查詢接受版讀的是固定manifest的選定可讀規格；P236的本次條款與所有其他族不因此一併接受。server分數、實服覆寫與合法性仍Unknown，焦點正式輸入0／14不升。大raw與完整journal留本機，原檔不刪；正式小結果與索引依[每批2MiB保存政策](research-evidence-storage.md)留存，不重複塞大型raw。
