# 資料來源索引

## 2026-12-28 整筆金券收益比較

- [整體收益總表](gold-portfolio-20261228.md) · [互動頁](gold-portfolio-20261228.html) · [計算與驗證](../evidence/gold-chain-20261228/portfolio.py)。2026/12/28 核對 Google Android 國際版 0.43.3 的 BuyCardReward，與 10/31 及 12/01 存檔的該段相同。用 12/05 累抽起點，計入至 300 萬元寶的獎勵。單項舊表的累抽列舉只到 70 萬。
- 合併普通卡包、自選、贈魂、累抽、寶庫所得及原有散魂，主卡上限依 12/26 持卡和 12/27 前補記。現成關數與卡片取得機率分開，沒有新增戰鬥模擬。

## 2026-12-28 金券換算到寶庫、抽卡與闖天關

- 使用者指定每張金券一律按 10,000 元寶換算。首頁按這個比例比較取得同一張南華的費用與 299 張金券可取得的獎品，銀禮券與所需時間分列。

- [299 金券的各條路線](gold-chain-20261228.md) · [離線對照頁](gold-chain-20261228.html) · [輸入、計算與核對](../evidence/gold-chain-20261228/README.md)。Google Android 國際版 0.43.3。用 12/25 節日商店、12/26 持卡、至 12/27 的散魂補記及八盤寶庫，配合 10/23～30 卡包快取與 12/05 超級十連畫面。
- 每週 30 箱來自使用者估計。盤面重現率、內圈等權與贈魂分法為條件假設。關數引用[闖天關預算階梯](smash-ladder-20261228.md)，沒有新增戰鬥模擬。

## 2026-12-29 跨服競技各模式對頂配

- [哪個模式最能貼近頂配](pvp-cross-20261229.md)。八種模式的限制與選卡 108 張讀自 12/28 設定檔，積分算式讀自原生程式；持卡用 [owned-now.md](owned-now.md)（12/25 版）。頂配是滿星 80 級、六階銘文的**假設隊**，沒有真實跨服排行榜資料。手機原生執行器、10/31 戰鬥設定檔。腳本與結果在 [evidence/pvp-20261229c](../evidence/pvp-20261229c/)。

## 2026-12-29 競技場 A 卡以下模式

- [進攻隊與防守隊](pvp-acard-20261229.md)。模式輪換（普通、無限城牆、陣營、女性、A 卡以下含 A）由使用者 12/29 說明，和 12/28 設定檔一致。卡片稀有度與技能讀自 Google Android 國際版 0.43.3 的 10/31 設定檔，持卡用 12/26 版。對手是依技能連動排的八種**假設隊**，不是排行榜陣容。腳本與結果在 [evidence/pvp-20261229](../evidence/pvp-20261229/)。
- 12/29 再搜過公開網頁，沒找到這款遊戲的 A 卡競技場陣容。
- 真實陣容：2026-12-29 16:08～16:13 開 Google 國際版（0.43.3.26）競技場英雄榜，使用者同意「只看不打」。抄第 1～14、16 名的卡、星級、等級、銘文、兵法；當天是「A 卡競賽」。兵法起始回合、符文、皮膚看不到。截圖含其他玩家名字，留本機 `E:/sanguo-you-ruhe-local/shots-20261229/`，不進 Git。去掉名字的陣容在 [real.py](../evidence/pvp-20261229/real.py)。
- 雙吞陣容的思路由使用者 12/29 說明，再用逐半回合追蹤核對。

## 2026-12-28 競技場與跨服競技

- [規則、對手分類、進攻隊與防守隊](pvp-20261228.md)。規則與獎勵讀自 Google Android 國際版 0.43.3 的 12/28 設定檔（Compete、EntireCompete、PVPLevelInfo、CommonConfig；和 12/23 版相同，PVPLevelInfo 除外）、2026 年公告（Billboard）與原包文字（TextStrings、help）。防守城牆倍率、先後手、回合上限由原生程式靜態反組譯確認。沒有開遊戲核對。
- 模擬用手機原生執行器、10/31 設定檔與 [12/26 持卡](../evidence/roster-20261226/cards.json)。對手是闖天關敵陣與我方隊型改等級後的**假設隊**，不是真實玩家。腳本在 [evidence/pvp-20261228](../evidence/pvp-20261228/)。
- 12/28 搜過公開網頁，沒找到這款遊戲的競技場陣容。

## 2026-12-28 闖天關養成與配隊成本

- [闖天關與金券估值](smash-value-20261228.md)及[互動試算表](smash-value-20261228.html)分列推關、跨排名及本期兌換差額。使用 Google Android 國際版 0.43.3 的 12/28 設定、12/25 節日商品與既有配隊戰績。開箱用有限次機率加權，未新增戰鬥或隨機模擬。

- [養成複核與替代隊](smash-review-20261228.md)對照 Google Android 國際版 0.43.3 的 12/26 持卡、12/27 實戰、12/28 設定與 Claude `1f3a052` 的既有結果。按原生進化與統率條件重查合道、滅吳和精銳。[151 組同隊對照及來源](../evidence/smash-review-20261228/README.md)均從既有彙總整理，未新增模擬。

## 2026-12-27 探地牢搜尋與闖天關現卡對照

- [修葺的優勢集中在哪些敵陣](smash-repair-20261227.md#修葺的優勢集中在哪些敵陣)核對 Google Android 國際版 0.43.3 的 12/25 設定、12/26 闖天關原隊與 Claude `69e9f89` 的地牢戰報，截到第 410 關。[修葺摘錄](../evidence/smash-strategy-20261227/repair-scope.csv)與[核對器](../evidence/smash-strategy-20261227/repair_scope.py)只讀舊資料。地牢離線解說未換算為闖天關勝率或層數。

- [探地牢助手啟動與規劃審查](dungeon-assistant-review-20261227.md)核對 Claude 分支 `bdd23d1`、Google Android 國際版 0.43.3 的 12/25 設定、前 333 關既有紀錄及助手測試存檔。Windows 以獨立資料夾驗證原 BAT，手機僅查連線與檔案，未新增戰鬥。
- 使用者於 12/27 確認[闖天關每場只能帶一種兵法](rules.md)。[單項升級與替換代價](smash-strategy-20261227.md)依 12/26 [原隊兵法、首放回合與勝率](../evidence/smash-retest-20261226/site-teams.json)核對。遊戲資料沿用 Google Android 國際版 0.43.3，未新增戰鬥。
- [五種兵法與推關門檻](smash-strategy-20261227.md)使用 Google Android 國際版 0.43.3 的 NumberConfig、12/25 設定與兵法成本、12/26 闖天關舊戰績。另從 12/27 台北 07:26、08:32 的地牢搜尋中，核對與闖天關共用敵陣的[159 組兵法對照](../evidence/smash-strategy-20261227/pairs.json)。只讀舊資料。
- [修葺與董襲的保牆時機](smash-repair-20261227.md)對照 12/24 呂布 303 的 11 份舊敗局、12/25 兵法費用與符文、12/26 定稿和水晶，以及 12/27 早上地牢兵法選用。Google Android 國際版 0.43.3。[核對器](../evidence/smash-repair-20261227/check.py)另比對陳武出現時間、牆血淨變化與 [12/26 同隊首放時點](../evidence/smash-retest-20261226/s2.json)。甄姬星移參考 [12/3 異模式紀錄](thursday-evening-20261203.md)，僅作機制線索。未新增戰鬥。
- Google Android 國際版 0.43.3，12/25 設定。台北 00:20:14 的探地牢搜尋供[雙敵選卡與情報測驗](dungeon-draft-20261227.md)使用。[跨模式候選核對](cross-mode-20261227.md)另參考 00:23、00:58 的計畫。遊戲實戰與地牢離線搜尋的分數分開記錄。
- 加入 03:32:45 的搜尋快照後，整理[換裝測驗](dungeon-transfer-20261227.md)及[孫堅 301 的 57 組對照](smash-pairs-20261227.md)。[節錄與兩份快照的雜湊](../evidence/dungeon-transfer-20261227/transfer.json)可用[核對程式](../evidence/dungeon-transfer-20261227/check.py)檢查。闖天關沿用 12/26 持卡，未新增戰鬥模擬。題庫現有程式基準，尚無模型成績。

## 2026-12-26 闖天關複核、探地牢模型測驗

- Google Android 國際版 0.43.3。[闖天關複核](smash-review-20261226.md)使用 [12/26 的 344 張卡](../evidence/roster-20261226/cards.json)、[同日既有搜尋](../evidence/smash-retest-20261226/)及 12/25 圖鑑資料。另列不同持卡時期的對照及未測候選，未新增戰鬥模擬。
- [探地牢題庫與評分](dungeon-quiz-20261226.md)採 12/25 設定、12/26 本機紀錄的[匿名數值摘錄](../evidence/dungeon-quiz-20261226/facts.json)。選牌名單、離線估計、測驗用機率及實戰結果分開註明。原始檔位置、讀取欄位與時點見題庫說明。

## 2026-12-26 網站持卡、幻境寶庫、亂世爭鋒

- Google Android 0.43.3，持卡採 [12/25 快照](owned-now.md)，主推隊的卡位以 `python tools/check_site_roster.py` 核對。週三早場另見[12/23 實戰](../evidence/wed-am-live-20261223/README.md)，晚場沿用[冥陣測試](smash-shamoke-20261222.md)。王平與左慈升星後未由本次重測。
- [寶庫六盤與取捨](vault-budget-20261226.md)依 11/01～12/26 盤面紀錄及 12/25 遊戲設定。另參照[12/26 既有闖天關報告](smash-vault-20261226.md)。內圈真實權重未知。
- [爭鋒精力分配](zhengfeng-budget-20261226.md)依 12/25 版 ExpeditionInfo.xml、12/23 進度和既有各路線模擬。沒有進入遊戲、消耗資源或新增戰鬥模擬。

## 2026-12-23 持有資料、命運!名單、兌換商店、12/17 改版核對

研究模擬器 emulator-5582（Google Android，遊戲 0.43.3，12/17 更新後的設定），取得日期 2026-12-23，只讀記憶體並用遊戲畫面核對，沒有消耗任何東西。

- 持有 321 張卡、16 種兵法、備用銘文、道具、127 種卡魂：[目前持有](owned-now.md)。暈眩 1→60 級要 628,000 元寶，更正舊的 413,000。
- 命運!會跳出的 96 張：[名單](fate-cards.md)。用原本的抽牌函式逐一核對。
- 兌換商店看過的 9 種交易與可能的箱池：[整理](exchange-shop.md)。完整商品表在伺服器，未取得。
- 12/17 現行設定和模擬用的 10/31 版逐檔比對：[結果](config-check-20261223.md)。

## 2026-12-19 幻境寶庫

[幻境寶庫十二格程式追查與三次盤面對照](phantom-vault-client-20261219.md)。已確認客戶端從伺服器回應讀取整盤商品，各格候選名單與生成權重仍未知。

## 2026-12-18 持卡快照

研究模擬器 emulator-5582 遊戲版本與 12/13 讀取器相符，以唯讀記憶體讀取持有卡 338 張；平台 Google Android，取得日期 2026-12-18。確認于吉重生5 那張升到 3★、多一張 1★，鞠義第二張 Lv63 帶衛道!，左慈升到 4★，另有多張卡換銘文。之後模擬改用這份。[差異與說明](../evidence/roster-20261218/README.md) · [公開卡表](../evidence/roster-20261218/cards.json)

## 2026-11-04 週三早場分數最大化

改以董白對女性花曼為主力，加華佗冥陣、于吉、鞠義、甄姬、樂進，15 帶平均 1,178,001（舊袁紹隊 77,497），15／15 同帶較高。俱滅約第 30 回合封頂，終局主因是花蠱。後三張由局部突變搜尋找到，該方法已依使用者指示停用。快速通道 main 3,015 場，未做 coldCP、新種子或實戰。[結果與機制](wednesday-morning-score-20261104.md) · [逐帶數值](../evidence/wednesday-morning-score-20261104/results.json) · [腳本](../scripts/wednesday_morning_score/)

## 2026-11-03 邪董白貪婪換明道

紅魔粽或青州兵單換明道，種子 6000 原王分別降到 1,210,356、968,263（B 1,518,442），被換卡施放次數從 37／35 降到 4／5 並提早陣亡。兩組 main／完整 cold CP 原件相同。未進篩選。[結果](guild-boss1100-mingdao-diagnostic-result-20261103.md) · [事前條件](guild-boss1100-mingdao-prereg-20261103.md) · [機讀結果](../evidence/guild-boss1100-mingdao-diagnostic-result-20261103.json)

## 2026-11-03 週五晚場王越首張獨立驗證

新帶 12400～12431 每隊 32 場。M 對原序 R 平均多 116,077，近似區間下界 +82,815；對張飛首張 K 多 136,178。中位 12415 與最低 12403 的 M、R、K 六條正常 main／完整 cold CP 原件與快通道曲線、步數、終局 UI 完全相符。[結果與配裝](friday-wangyue-validation-result-20261103.md) · [逐帶統計](../evidence/friday-wangyue-validation-result-20261103.json) · [六條重播](../evidence/friday-wangyue-validation-replays-20261103.json)

## 2026-11-03 洛神5 單次施放模型

洛神5（1108）的選卡、借攻、正對與傷害請求可由施放前場面與 RNG 帶重算。六組既有完整重播的 163 次施放終游標全吻合，147 筆直接 Divine 的受擊者與請求全相符；新增原生對局 0。[模型說明](luoshen97-request-model-20261103.md) · [選定原生函數](../evidence/luoshen97-selected-source-20261103.json) · [逐次重播收據](../evidence/luoshen97-replay-20261103.json)

## 2026-11-03 週三早場袁紹城衛

炮車1換五階城衛的兩條事前選定帶都確實補牆，但袁紹提早陣亡、原王傷害下降，未過門檻並停止。四組原件逐步核對。[診斷結果](wednesday-wallheal-diagnostic-result-20261103.md) · [逐步核對](../evidence/wednesday-wallheal-diagnostic-result-20261103.json)

## 2026-11-03 可攜研究查詢 v3

新增週二晚豪氣、週三晚于吉、邪張遼雙升與週五早華佗的完整 32 帶資料，另可按 seed 查兩隊王傷、回合差與重播。獨立審閱以 Git 原件建乾淨副本，核 42 個配置的 975 個欄值；修正清單跨目標配置或錯研究階段仍能被接受的問題，再驗拒絕路徑。17 項查詢測試通過。[使用說明](boss-research-query-v3-20261103.md) · [公開來源索引](../models/boss-research-index-20261103-v3.json) · [獨立審查](../evidence/boss-research-query-v3-review-20261103.json)

## 2026-11-03 週四晚場現裝新序獨立驗證

32 條新帶 K 對 R 平均多 277,817，成對近似區間下界 +194,735。中位例 K 的甄姬多活五回合，洛神對原王直接多打 101,410；最低例則提早陣亡，洛神少打 44,018。同樣召到陸抗時，整隊效果仍可反轉。根依 64 列快通道與四份完整原件核對每一回合扣血、原甄姬 1108 及陸抗出生。[可採用的八卡、星級及銘文](thursday-KR-validation-result-20261103.md) · [逐帶統計](../evidence/thursday-KR-validation-result-20261103.json) · [四條完整重播](../evidence/thursday-KR-validation-replays-20261103.json)

## 2026-11-03 週六晚場衛道高低例

兩個舊帶換衛道都提高霸刀每次有效命中的王傷，但高例失去豪氣防護後，被離間的宋朝打死甄姬，接著又打己牆。兩帶結果一升一降，未過保高尾門檻，保留宋朝豪氣。根依兩份完整 main／cold CP 核對原王逐回合扣血與霸刀命中、懼魔及衛道的技能鏈。[完整對照](saturday-weidao-diagnostic-result-20261103.md) · [來源與逐事件收據](../evidence/saturday-weidao-diagnostic-result-20261103.json)

## 2026-11-03 週五假死與一血孫堅自救

太史慈裝五階假死在兩個舊帶都能保 1 再補到 3,000，但兩例各失一項門檻。11400 的最終王傷大幅提高，己方首死卻提前；7800 則失去原本 UI40 的長局。11400 的兩張孫堅複製體各自用武烈將 1 HP 直接補至 25,000,001。根另核四條完整重播、逐 UI 原王扣血與兩筆自救寫入。[逐帶四隊事件](friday-taishici-diagnostic-result-20261103.md) · [機讀收據](../evidence/friday-taishici-diagnostic-result-20261103.json)

## 2026-11-03 銘文取得成本與六階替代

使用者指定五階以下（含五階）的銘文取得成本預設為 0，只有六階才評估下位替代。依凍結配置，週二晚三人所需的豪氣為五階。週二早六階衛道與悟法各有同技能類型的五階候選明道、多重5，參數不同，整隊收益分別驗證。[規劃模型](../models/user-inscription-planning-20261103-v1.json) · [原話與技能配置](../evidence/user-inscription-planning-report-20261103.json) · [晚場配隊單](tuesday-evening-1011-20261103.md)

## 2026-11-03 週四複製體與滿血鏡像的整隊效果

早晚 M 都觀測到己方複製體親生五億滿血鏡像，鏡像在 UI8 實扣敵方旁支 1,200。早場 M 的王傷輸給同序于吉，晚場 M 過歷史診斷，但新 16 帶只有 4 條勝于吉，P10 也低於兩隊。于吉 K 在這批 14／16 條勝原曹仁 R，另立新題。根依六份原件重建原王逐 UI 扣血、滿血子體首次行動，再從 48 列重算三隊均值與低端。[六條重播](thursday-countercopy-diagnostic-result-20261103.md) · [新16帶](thursday-countercopy-screen-result-20261103.md) · [于吉新32帶計畫](thursday-KR-validation-prereg-20261103.md)

## 2026-11-03 週六原王傷害與宋朝衛道對照

三條既有完整重播按原王實例分解。晚場高例的霸刀有 23 次命中、共 3,953,964，甄姬有 30 筆洛神、共 1,750,285。低例相應只有 10 次霸刀與 2 筆洛神。預先固定宋朝改衛道失去豪氣的兩條同帶驗收門檻。[傷害分解](saturday-primary-damage-20261103.md) · [原生來源](../evidence/saturday-primary-damage-source-20261103.json) · [診斷門檻](../evidence/saturday-weidao-prereg-20261103.json)

## 2026-11-03 新 32 帶後的養成取捨

週二晚于吉、張飛、太史慈各配一枚五階豪氣，週三晚則用于吉現有勇氣4。邪張遼暫不投入趙雲與陸遜雙 70。這次按七組成對差與 338 張持有卡重查裝備衝突。五階以下（含五階）的取得成本由使用者指定為 0。[養成更新](boss-investment-guide-addendum-20261103.md) · [跨關對照與逐帶重算](../evidence/boss-investment-guide-addendum-20261103.json)

## 2026-11-03 邪張遼七卡升級

單升趙雲、單升陸遜及雙升各與原裝同帶篩選。雙升進入新 32 帶，與原裝均打滿 UI40，平均 +0.39%，P10 下降。代表帶完整重播中，陸遜的鏡像跟到 70 級，甄姬洛神同為 31 筆，雙升多打 23,618。維持兩張原裝 60 級。[完整案例與統計](guild-boss1101-level-result-20261103.md) · [來源與機制收據](../evidence/guild-boss1101-level-result-20261103.json)

## 2026-11-03 週三晚場前排與治療

早晚五組歷史重播後，只有晚場第二張于吉進新樣本。先開發各 16 帶，再用完全不同的 32 帶驗證。于吉勝田豐 21 條，平均多打 9,361，仍無一隊撐滿。中位例的張郃多留十二回合，最低例則被朵思反死。兩例均保留成對完整 main／cold CP 與原王曲線。[歷史診斷](wednesday-survival-diagnostic-result-20261103.md) · [新16帶](wednesday-survival-screen-result-20261103.md) · [新32帶與重播](wednesday-survival-validation-result-20261103.md)

## 2026-11-03 週二晚場豪氣擴大複驗

四組同帶各 32 場。雙豪氣比現裝平均多 92,644，31／32 條提高；單顆于吉比太史慈平均多 56,851，27／32 條較高，取代初期八帶的單顆次序。中位代表 11614 的現裝／雙配置各有完整 main／cold CP，同帶兩名佩戴者各 9 次沉默、25 次封被動准入從允許變成豪氣拒絕。[最新配隊單](tuesday-evening-1011-20261103.md) · [完整結果](tuesday-evening-1011-holdout-result-20261103.md) · [獨立審核](../evidence/tuesday-evening-1011-holdout-independent-review-20261103.json)

## 2026-11-03 跨關養成與實例第一版

按 338 持有快照分開現裝可用、額外養成與同一卡在不同關卡的銘文衝突，涵蓋 14 個焦點目標。此版截止於週五華佗／法術前排結果，新樣本另按日期及版本更新。[養成對照](boss-investment-guide-20261103.md) · [逐帶效果與持有核對](../evidence/boss-investment-guide-20261103.json)

## 2026-11-03 週五早場華佗保留帶與法術前排

新 32 帶中，華佗隊 23 帶較高且 P10 上升，均值仍低於太史慈隊；原隊 7 條到 UI40 的高尾決定均值差異。中位 7904 的華佗實補 58,514。另一次固定 11400 的三個完整重播中，兩支法術隊能清徐盛，周瑜因此提早於 UI8 入場，兩隊首死和終局也提前。原王傷害與擊殺徐盛分開計算。[華佗結果](friday-huatuo-validation-result-20261103.md) · [華佗根審](../evidence/friday-huatuo-root-review-20261103.json) · [法術隊診斷](friday-caster-diagnostic-result-20261103.md) · [法術隊根審](../evidence/friday-caster-root-review-20261103.json)

## 2026-11-03 宋朝吞噬的可執行重建

141 次鯤崙呼叫以施術前場面和入口冷卻獨立計算，65 個實際准入目標均吻合，61 次成功的 122 個增益請求全等。共用條件、魔法准入和處決後狀態標為外部判定。原件、公開收據、六項純測及獨立精確分數檢查分別保存。[使用說明](songchao-devour-reconstruction-20261103.md) · [逐次證據](../evidence/songchao-devour-reconstruction-20261103.json) · [最終獨立審查](../evidence/songchao-devour-independent-review-addendum-20261103.json)

## 2026-11-03 邪張遼甄姬防護與悟法對照

兩條舊低例的物防支援完整重播。根重算 54 筆直接普通傷及 112 筆獠牙、神聖分攤，直接普攻確實減量，神聖傷害全額實扣。三隊新 16 帶都撐滿，甄姬帶格擋或堅韌每一帶王傷均低於悟法，停止兩個換裝方案。[歷史診斷](guild-boss1101-defense-regression-result-20261103.md) · [根審](../evidence/guild-boss1101-defense-regression-root-review-20261103.json) · [新16帶結果](guild-boss1101-defense-screen-result-20261103.md)

## 2026-11-03 週四保法正與減攻時序

早場 9400 三案各一組完整 main／cold CP。保法正方案的恩怨實補 24,005，童淵新推拿實補 34,417；提前曹仁仍於 UI8 才減到鏡像。早晚各 16 帶，保法正方案均值及 P10 皆低於現有曹仁隊。根直接核三份原王 HP 曲線、治療接收值與同帶篩選。[結果](thursday-support-result-20261103.md) · [原件審核](../evidence/thursday-support-diagnostic-root-review-20261103.json) · [逐帶重算](../evidence/thursday-support-screen-result-20261103.json)

## 2026-11-03 週六城主的承傷與隊伍代價

三個新城主輸入與三個原配控制各完成 main／完整 cold CP。44 次攔牆可回算牆傷率、城主折扣與佩戴者實際扣血。早于吉只攔一次；晚宋朝在舊低例延命、舊高例提早死亡。晚場新 16 帶城主均值 1,004,240、原配 1,374,388，5／16 帶較高，P10 也下降。依事前門檻停止城主方案。[診斷](saturday-city-diagnostic-result-20261103.md) · [新16帶](saturday-city-screen-result-20261103.md) · [根審](../evidence/saturday-city-root-review-20261103.json)

## 2026-11-03 週三鎮魂、重傷與敵方淨化

追加唯讀追蹤後，早晚兩案各四份正常 raw 與兩份狀態 raw 的壓縮、解壓 bytes 逐組相同。獨立審者核對 2,918 步、49,353 張次與 350 筆治療。朵思重生實讀鎮魂 1，晚場孟獲及兀突骨被涅盤選中時讀 0；敵方兵法淨化依原源碼與同微步槽清除定位。兩案是原種子診斷。[人讀結果](wednesday-status-result-20261103.md) · [逐事件收據](../evidence/wednesday-status-actual-review-20261103.json) · [淨化來源](../evidence/wednesday-status-cleanse-source-20261103.json) · [根審](../evidence/wednesday-status-root-review-20261103.json)

## 2026-11-03 研究查詢 v2

新增週四曹仁、邪張遼陸遜推拿與週五左慈站位三批。查詢將舊帶診斷、新樣本驗證與假設配置的完整重播分開顯示；原始 v1 保留。包含使用 Git 原始檔案建立乾淨副本的檢查在內，共 11 項測試通過。[查詢說明](boss-research-query-v2-20261103.md) · [增量索引](../models/boss-research-index-20261103-v2.json)

## 2026-11-03 週五站位六條完整重播

兩關各 15 條共用種子比較原序與首張左慈。根代理重算全部 60 場與六組原生 main／完整 cold CP，核對逐回合原王扣血與複製體出生、首次治療、首次受傷及末次打牆。首張左慈早場 1／15 同帶較高，晚場 0／15，停止此排法。六案屬事後機制診斷。[站位結果](friday-position-result-20261103.md) · [逐場證據](../evidence/friday-position-result-20261103.json) · [根審收據](../evidence/friday-position-root-review-20261103.json)

## 2026-11-03：邪張遼推拿對照、新32與完整成功／失敗例

[整合結果](guild-boss1101-result-20261103.md)保存新16四隊篩選、四條舊帶回歸及A／B新32，三類樣本分開；[整合證據](../evidence/guild-boss1101-result-20261103.json)與[根重算](../evidence/guild-boss1101-root-review-20261103.json)核對全部64條新驗證及三份B完整main／coldCP。B均4,956,546、A4,726,801，成對+229,745±335,401、17勝15負，未證穩定均值提升。B1046救回、1058仍UI13破牆、9306近中位；原王逐HP扣除／逐回合曲線對fast精確、各CP完整bytes同。135筆陸遜owner43推拿請求依原f32序核符，有效HP實增分列，不能把新2054當成每次多補600。未修改帳號、既有銘文或實服接受。

## 2026-11-03：可攜研究資料入口

[研究查詢](boss-research-query-20261103.md)與[索引v1](../models/boss-research-index-20261103-v1.json)從公開證據重建14目標、20個完整配置、41筆篩選／複驗記錄及12條選定CP；以來源SHA與JSON pointer核對配裝與逐帶資料。持有值與假設升星／換裝分開，CP只覆蓋精確目標／配置／seed、新樣本為0。7項測試含沒有outputs與原生依賴的乾淨副本實際查詢，根代理另核1005、法正與1101例。這是資料查詢驗證，不是新增對局、全模型接受或實服校準；週四與張遼新結果待下一次來源追加。

## 2026-11-03：週四曹仁隊新種子與兩份完整追蹤

[週四結果](thursday-result-20261103.md)保存早晚各四隊×8帶篩選、A／C各32新帶複驗，合計192條；C現有配裝平均早121,116／晚123,027、31／32及30／32條高於A，但各0／32到40。[結果證據](../evidence/thursday-result-20261103.json)與[根整合核對](../evidence/thursday-root-acceptance-20261103.json)分列作者、審者及非盲審範圍。兩條選定正常main／完整coldCP原始壓縮與解壓bytes相同，確見童淵先吞法正、曹仁群體減攻落地、窮奇持續成長與空位破牆。原[預註冊](../evidence/thursday-prereg-20261103.json)保留；先篩結果後補機制的偏差與2259名稱勘誤明列。未驗全部樣本死亡分布、單技能因果、實服積分；沒有帳號或裝備改動。

## 2026-11-03：邪張遼七卡低尾與中位診斷

[第一階段計畫](guild-boss1101-hypotheses-20261103.md)分開舊五卡258.9萬與七卡475.8萬；[診斷結果](guild-boss1101-diagnostic-result-20261103.md)及[獨立窄審](../evidence/guild-boss1101-diagnostic-independent-review-20261103.json)核兩條正常main／完整coldCP：1046甄姬被友方鏡像P221分攤致死、引發六次噬魂，1056無己死且牆滿到UI40。原王38／251筆HP扣除及每回合曲線等於舊fast，李典／徐盛／魯肅兩條都未入場。極端選樣不增加獨立樣本；[第二階段四組](guild-boss1101-hypotheses-v2-20261103.md)只改陸遜推拿與首兩卡序，新增隊效益尚未接受。原prereg、後續執行宣告與結果時點分開，所有換裝只在離線副本。

## 2026-11-03：六類observer raw欄位配置邊界

[來源診斷](../evidence/observer-raw-field-boundary-20261103.json)與[獨立全量重算](../evidence/observer-raw-field-boundary-review-20261103.json)核原factory、六constructor、共同尾段及兩份完整raw。P7／10／12／42／92／98都配置88bytes，而通用observer兩raw欄讀+136／+137；本次1398欄差異全部屬這六類，故不能作其active／executed旗標。原54670差異逐path／值重現、原raw與frozen程式不變；鄰接物件身分及其他類型仍未知。[可讀說明](native-observer-raw-fields-20261103.md)明列影響範圍，未新增native或提升接受數。

## 2026-11-03：週三四組負結果、花蠱實際時點與復活缺口

[週三來源／預註冊](wednesday-hypotheses-20261103.md)及[結果](wednesday-result-20261103.md)分開保存，禁卡36／65／72均排除。[獨立收據](../evidence/wednesday-result-20261103.json)重算120場與兩條正常main／完整coldCP：初位0／1／2／3及張郃對朵思請求接上，但沒有穩定隊或升星結論。花蠱7051在UI6入場後，自身counter到16的UI21才放行；早場六連吸收轉攻造成高尾，晚場則實受21933法傷並全空終局。朵思未復活不外推全隊封復活；晚場孟獲／兀突骨仍被涅盤送回牌庫，異常slot實值未直接保存，重傷也不宣稱永久斷療。40原件pin、摘要與request來源均核，原始raw留本機，沒有新帳號操作或實服升格。

## 2026-11-03：週五複製成立、整隊負結果與漏牆診斷

[原來源／三隊計畫](friday-hypotheses-20261103.md)先釐清嘲諷優先普攻、零傷不保證停止英魂及魔軀拒絕封印；[結果](friday-result-20261103.md)與[125KB收據](../evidence/friday-result-20261103.json)保存兩關共90場、三條選後完整main／CP。C提前左慈雖有高尾，整隊未改善；三原件均能複製孫堅並補起1HP，低例複製體仍1.5億HP而0位空著、原王58000直打牆。高例另觀察友方俱滅199999與英魂產物，但未將其視為穩定解法。57項來源pin重核、完整原件同bytes；新種子、全90場事件成功率及實服未驗。所有原預註冊時點與raw保留，沒有新帳號操作。

## 2026-11-03：週六早晚分開的成對比較與三條完整追蹤

[原計畫](saturday-hypotheses-20261103.md)與[結果](saturday-result-20261103.md)分開時點；[結果收據](../evidence/saturday-result-20261103.json)獨立重算64場開發及160場新種子驗證。早1005 H3平均442,694，32／32高於原七卡；晚1015 H1平均1,540,308、標準中位1,155,357，30／32高。三條正常main／完整coldCP各自全觀測原件相同，原王return與HP寫入直接重算；最高／最低是事後診斷，不增加獨立樣本。弱例補師太晚、曹操供給不及宋朝與高例宋朝吞于吉、牆先歸零均列明，原預註冊、ID純拒及所有raw索引保留。原生成功不提升實服接受；沒有新帳號操作。

## 2026-11-03：董白現有紅魔粽八卡與明示升星完整重播

[董白結果](guild-boss1100-result-20261103.md)及[獨立結果收據](../evidence/guild-boss1100-result-20261103.json)重算 60 場四組開發、90 場新種子複驗。現有 B 平均 1,575,494，較 A +126,528／8.73%，29／30 同帶較高且兩隊皆到 UI40；B seed6000 正常 main／完整 coldCP 的 2,223 份 view、35 條怒擊固定 1000 鏈及恢復／上限事件另核。法正五星 D 增益 1.87%，不替換既有裝備。

[新假設通路來源審查](../evidence/hyp-verify-independent-review-20261103.json)及[實際原件獨審](../evidence/hyp-verify-native-review-20261103.json)分開保存：13 項純測、14 目標組裝，B 控制與 D 升星各 main／完整 coldCP。工具不改正式凍結 runtime／binding，以新的精確來源 permit 執行，原持有 Card14 與假設輸入分列。B 跨通路全部戰鬥 view 相同，observer 位址及 raw byte 欄仍有 54,670 項差異，完整 diff 留本機、語義限制明示；不冒跨通路完整 raw 相同。原失敗及 pending 時期保留，未新增實戰或提升正式模型接受數。

## 2026-11-03：吞噬停止原因與成對研究工具

[P96 選定來源](../evidence/prototype96-selected-source-20261103.json)保存六個完整函式、原始指令與 XML；[三條完整事件獨審](../evidence/prototype96-trace-review-20261103.json)直接核對原 raw 與來源，確認左慈隱藏豪氣拒絕吞噬且不重選，三組實際成功 3／4／5 次。12 次生命增益依 float32 指令順序核算，892 項檢查通過；工具原執行版本與後續報表欄名修正分開保存。不是完整 P96 族、正常 main／CP 或實戰驗收，詳細見[機制文件](prototype96-devour-source-20261103.md)。

[成對工具](../handoff/gpt-20261103/tools/hyp-usage.md)補禁卡與使用者養成限制、固定首隊、失敗不計零傷害及結構化來源／逐種子輸出，10 項純測試通過；非週一／週二不提供未支援估分。[董白預註冊](../evidence/guild-boss1100-prereg-20261103.json)保留舊 75 帶候選、15 共同種子的重新成對計算及待執行的四組方案，舊搜尋消融的不同樣本均值不當成成對效應。工作範圍及進度見[本輪台帳](research-session-20261103.md)。全程離線，沒有帳號操作。

[週二宋朝成對結果](../evidence/boss1001-songchao-paired-20261103.json)另保存 60 場探索與 96 場新種子驗證。32 帶平均：張飛現有 986,650、宋朝改序 1,025,332、張飛換裝 1,166,768；宋朝對後者 32 帶皆低，不列週二優先養成。完整配裝、每帶與差值都保留；假設配裝正常冷 CP 及新實戰尚未完成，未改寫原 2026-11-02 樣本。

## 2026-11-02：新11場原生接受與14／14條件查詢

[逐王結果](boss-target-native-results.md)、[根採納](../models/boss-target-native-cohort-acceptance-20261102-v1.json)、[獨審](../evidence/boss-target-native-20261102/independent-cohort-review.json)、[本機完整保存](../evidence/boss-target-native-20261102/local-preservation.json)聯結11main／11完整coldCP與原值曲線。原21案逐欄保留，追加11已審基準；target-v2／ledger-v3／boss-v8只更新當前查詢與接受epoch，原執行v7和失敗更正不改。條件14／14、正式0／14、C11／125、A–H0／8；server gross／積分仍Unknown。下方prepared是前階段來源紀錄。全程0登入／ADB／Computer Use／實戰／資源變更。

## 2026-11-02：14目標索引與11個prepared情境

[查詢說明](boss-target-query.md)、[target index](../models/boss-target-query-index-20261102-v1.json)、[target binding](../models/boss-target-query-binding-20261102-v1.json)、[台帳v2](../models/boss-focus-conditional-ledger-20261102-v2.json)與[boss-v7](../models/boss-rotation-cli-binding-v7.json)聯結正式原件。11個新增情境逐組保留Card14／BP／tuple／RNG等假設，真正常check通過；原王index1、圖示與CardID、動態召喚及計分列表分域。舊三個完整request與五類原查詢答案全等，既有C11與0／14正式、3／14條件狀態不變。索引列10歷史案例及11未執行案例，沒有新增native、登入、Computer Use或實戰，也不把source-only標成已知王傷。


2026-11-02新增[半上限扣血反制的來源模型](guild-boss1100-percent-cost-countermeasures.md)：已核同一持續有效禁法、phase或穩定空對位不能只停7025而保留7024；選定百分比直進BASE，不經普通／魔法專用防護。P340等自身保護與原韓當的外授路徑分開；賈詡2053讀補師攻擊，韓當偷攻不直接增加該治療。這批收斂下一個機制問題，沒有新反制對局，不宣稱所有反制皆不可能；完整C11／125、條件3／14、正式0／14及A–H0／8不升格。

2026-11-02已完成[賈詡支援的三卡固定對照](guild-boss1100-jiaxu-support.md)：原韓當／孫權加入持有賈詡，成本64、261exec／UI10、王本體已知扣血9341，main與完整coldCP整份gzip相同。入場增加1400生命上限與當前生命、首次實療636，讓韓當通過原1250致死窗口，首次實現王儲存攻擊1350→1511的複製；下一筆半上限3975仍使韓當離場，沒有第二次偷攻。九筆生命寫入已逐筆閉合，這是整卡／裝備／時序條件對照，尚非穩定循環或單技能收益。[P43人讀來源表](native-prototype43-powerup-source.md)覆蓋277列／9種參數形態、持有61實例；仍有未測分支，完整族接受維持C11／125。條件可模擬3／14、正式0／14及A–H0／8不變；85–93分僅無加成100傷1分假說，server積分未知。全程離線，沒有登入、ADB、Computer Use或新實戰。

2026-11-01已完成[韓當／孫權攻擊資源鏈的固定啟動實驗](guild-boss1100-attack-feedback.md)：成本43、194exec／UI9、王已知7520，main＋完整coldCP整份gzip相同。真正2971偷150成立，但反彈後韓當僅剩264HP，後續1250魔法分派使其離場，沒有王複攻或再偷攻；最外Strategy1只保來源支持歸因。卡內position與field容器index分開，未hook中間值不補猜。作者與審者曾混用分析目錄，已保原並撤回錯稱的獨審1336；隔離後fresh直接獨審1716項通過、非盲審且明示曝光，沒有重跑戰鬥。[機讀案例](../models/guild-boss1100-attack-feedback-mechanism-case-20261101-v1.json)保留D1／C1／D2與每個斷點。條件3／14、正式0／14、C11／125與A–H0／8不變，分數72–75僅無加成100假說，server未知。全程無登入／ADB／Computer Use／實戰／既有裝備或真金改動。

## 懼魔完整規格與法正機制鏈（2026-11-01）

[完整規格](native-prototype235-magic-vulnerability.md)接受凍結Google國際0.43.3／102兩份manifest的普通P235選定域；原包4／快取5筆完整定義、12項獨立語義判定均Accepted_full_scope，源opcode與有限差分／真caller／同owner再觸發分列。數值37→111、部分盾27→81不外推所有極值；3600為calc／temp傷害，經假死後不能當最終HP實扣。小型[獨審](../evidence/native-prototype235-full-selected-review-20261101.json)、[C11查詢整合](../evidence/readable-query-C11-integration-review-20261101.json)及[完整本機保存索引](../evidence/boss-prototype235-local-preservation-20261101.json)可逐ref核對；raw／journal／失敗原件留本機。

[法正整卡機制對照](guild-boss1100-fazheng-mechanism-chain.md)預固定同六卡情境單槽替換，成本123→121，王體已知34347→46893，P236實療8634／請求21372；UI7首次群療全溢出且孫尚香已離場。2243複製偷攻、滿場延龐德與不同亂數消耗明列，不能當單技能或穩定循環收益。boss-v6／readable-v10／observed-v6／immutable-v11只更新當前查詢來源，凍結原生效果不變；C11／125，條件3／14、正式0／14及A–H0／8不變。全離線、0登入／ADB／CU／實戰／裝備修改／真金。

## 軍團1100與週六1015共用離線入口（2026-11-01）

[說明](boss-rotation-offline.md)、[精確來源v5](../models/boss-rotation-cli-binding-v5.json)、[本機完整raw／小結果索引](../evidence/boss-rotation-preservation-20261101.json)各自記錄兩個固定情境，原生main與coldCP逐bytes同。原route來源77、v5 gate191獨審與actual審核分列；王已知34347／8082，後者含曹操原HP上限光環+1400，net6682不同。這些只增加條件可模擬至3／14，正式0／14與server積分Unknown不變；沒有登入／ADB／CU／實戰。原338與敵方族的[111列compact](../models/boss-focus-prototype-coverage-20261101-v1.json)保留37sourcepins及完整本機原件雜湊；完整10族與selected條款不混算。往後每批Git內容≤2MiB／單份evidence≤256KiB，完整raw留本機，不改寫舊歷史。

## 今日1101：完整原王HP寫入副錄（2026-11-01）

[保存索引](../evidence/guild-boss1101-full-primary-HP-preservation-20261101.json)保留兩來源版本、40個native aliases／429021556B原檔及全部journal，壓為兩個可逆bundle；323個source／QA aliases另包，110＋111個來源pin均可按epoch還原。v4／v4b各2010exec、UI40及完整coldCP，186筆合格原王扣血均385004；整份舊語義gzip不變。source-v4 peer與v4b147項、actual3290項及66項增量分列；原錯誤比較、包裝失敗、初始ABI漏驗與後繼修正保留，未淨化草稿及其hash未公開。認證範圍與正常CLI見[說明](guild-boss1101-primary-hp-measurement.md)，[根代理有限接受](../models/guild-boss1101-primary-hp-acceptance-20261101-v1.json)另立，沒有改寫原審核的pending-final欄。凍結.so效果不變，Python觀測包裝按新binding記錄；server公式及0／14不升。0新登入／ADB／Computer Use／實戰／帳號裝備變更。

## 今日1101：實際觸發、手牌抗性與吸收（2026-11-01）

[本批保存索引](../evidence/guild-boss1101-mechanism-followup-preservation-20261101.json)保留原三路caller ledger、26完整抗緩步源、26完整155吸收源與雙方窄審、F(Begin)39份來源及失敗／更正稿。新NoSlow單替換是1main＋1coldCP，137.09秒、各2204exec／UI40；16個原alias共231030244B完整保真，含219248120B journal，壓為7995996B單bundle，沒有複製舊三場大raw。來源與效果的範圍分別見[原三隊](guild-boss1101-mainline-mechanisms.md)、[P230實測](guild-boss1101-no-slow.md)、[3399／3404](guild-boss1101-card155-absorb.md)及[新Begin接口盤點](guild-boss1101-live-begin-readiness.md)。原王只按初始pointer追蹤，友軍587複製物與四個敵護衛不合併；來源條件下端點不冒全族／server驗收。0新登入／Computer Use／實戰／裝備修改／真金購買。

## 今日1101多卡與三方向比較（2026-11-01）

國際Google0.43.3／102、凍結原庫31ee、原338持有Card14／裝備與既存Guild1101條件來源；本批不重新登入或採實戰。新[CLI binding-v3](../models/guild-boss1101-cli-binding-v3.json)保留原78個external，active22／external82；[多卡與估分](guild-boss1101-lineup-and-score.md)有53項正常測試、1117來源核及成本166原生536獨立核對。完整[三方向預固定輸入](../models/guild-boss1101-mainline-preregistration-20261101-v1.json)、[結果與曲線](guild-boss1101-mainline-comparison.md)及[四場位元組保存索引](../evidence/guild-boss1101-mainline-preservation-20261101.json)分列；4main＋4CP、64原alias、完整journal在四個可逆bundle，不刪截。估分是已知小計的有限假說投影，100傷1分／蜀群3%仍按Reported UI與client source口徑，不升server已確認。舊recorded實際六張起手卡，2116只對完整原輸入及metrics fingerprint診斷，不套新陣容。

2026-11-01已接受[共享HP的schema2離線入口](guild-boss1101-T-parameters.md)1／1：只改明示T與獨立歸因；兩個預先固定假設131274920／131274919，各main＋coldCP共4終局，首次reset精確保留1HP差、各324exec／UI12，王已知候選均4498，末T131270422／131270421。Control142／odd141獨立核對，1417個完整差異逐項有源歸因、0未解。原v1六模型／接受／raw不回寫，新binding保原75個外部來源；0只是明示輸入邊界，未驗自然終局，全部T／338／14關與gross／server公式仍未閉合。

2026-11-01已補[完整死亡派發對照](guild-boss1101-death-dispatch.md)：三組×兩cold共6片段，310步／2372事件、獨立507核過。我方Card62死亡讓王7026攻擊1000→11000；護衛死亡則王active0仍queued／exec且AT保持1000，同時我方呂布25／1721合法加200至5470。同Player指戰鬥同邊，與魏蜀吳群國別分開。原API批D06 Unknown保留，新證據只接受選定條款；完整C10／125、焦點0／14與A–H0／8不變。[免反擊來源候選](guild-boss1101-counter-source.md)另排出三個目前未持有且不可取得的直接卡源，factory／reset／實際抑制仍未驗，不當成持有卡方案。

2026-11-01已保存[今日邪神API差分](guild-boss1101-api-differentials.md)：10個原API變體＋1control，159步／585事件，7個選定端點吻合、3個Unknown，1037獨立核對。舊training另見五次噬魂各加10000儲存攻擊、11次按當前攻擊一半的反擊，以及緩步wait+5；我方召喚物死亡也可餵王加攻。這些是D／E／F的有界觀測，不是九技完整分支或新實服驗收。[計分來源](guild-boss1101-score-producer.md)另有23完整函式、357獨立來源核對：F32逐次加成helper已讀懂，真正caller與server公式仍Unknown。今日CLI及後端各1／1，焦點0／14、C10／125與A–H0／8不變。

2026-11-01新增[正式今日1101離線指令](guild-boss1101-cli.md)：14正常module＋6小models，原生算法不重寫；兩profile完整raw與既有正式來源逐bytes相等，84來源／350條件實際＋49記錄實際／11可攜測試分域。v1舊import與兩次reviewer誤predicate全保留；CLI1／1獨立於B0／14／C10／125／A–H0／8，gross和server公式仍Unknown。

2026-11-01新增[兩卡持有分支原生驗證](guild-boss1101-conditional-input.md)：120pins、7張完整初始卡、原Auto、main／CP各324exec，獨立590核對。新input不套舊23步停點；UI12牆0但仍有活卡，王體net4498，gross／server分數Unknown。root前授權host錯鍵與review001誤predicate原稿完整保存，未改source補過；條件後端1／1與正式CLI0／1分列。

2026-11-01新增[今日1101九技與排程規格](guild-boss1101-mechanisms.md)及[原生基準／同輸入重播](guild-boss1101-native-baseline.md)：來源規格55＋14條、183源／119完整函式，與新main＋CP實際778exec各自分域。1519來源與422實際核對通過；84後端來源、兩完整raw、metrics及journal可逆保留，原host失敗不刪。王體net144051不是完整gross或積分公式；正式0／14與CLI0／1保持。

2026-11-01新增[軍團邪神唯一訓練實測](guild-boss-live-training-result.md)：2116個人分與共享HP淨差144051分列，九份安全源完整可逆封裝，244與14361既存審核收據及兩次review helper失敗保留。原outcome臺北13:02:50與「13:13」轉述標籤並存；不是新server response、gross或積分公式驗證。同期[ADB新頁面](../evidence/guild-boss1101-adb-readonly-observation-20261101.json)補40回合及蜀／群每張3%文字，0新挑戰，原識別媒體與hash留本機。

本批[95完整規格／Query10／焦點整合](../evidence/full-model-prototype95-query10-focus-integration-20261101.json)接受C10／125與303／305精確SkillID；原10main＋2CP沿用，98正式回歸、16 fresh及13 CLI為新實際整合驗證。14來源盤點與338出生技能索引可攜保存，焦點輸入接受仍0／14。軍團邪神每100傷害1分只有[client/UI來源](../evidence/live-guild-boss-score-rule-client-reported-20261101.json)，server積分校準未完成；正式data／Verified計數不升格。

2026-11-01最新使用者範圍：魔王與UI軍團邪神為主線；一般Story／legacy及地牢新工作暫緩。來源分類為12 SpecialBoss＋2 GuildBoss，另6 GuildInstance分開，焦點輸入接受0／14；分類不等於實戰校準。V6活動包**2888元寶為使用者提供的確認**，先前4888已更正。見[有效範圍](../models/active-boss-research-scope-20261101-v1.json)及[取得研究範圍v2](../models/acquisition-research-scope-20261101-v2.json)，歷史來源與量化快照保持各自時期。

取得日期：2026-10-31（Asia/Taipei）。來源按批次保存在 `data/sources/`，支持的欄位斷言在 `data/claims/`；下表為初始公開調查來源，後續快照批次列於文末。

初始調查9個來源、10項Reported資訊；加入新將、地牢、客戶端快照、國際服UI與普通戰報及魔王批次後，總計129個來源、226項欄位斷言（196 Reported、30 Unknown），另有29項Unknown規則與6項戰鬥觀測（2份完整普通劇情、1份完整魔王正式挑戰、3份部分試打）。來源被收錄不代表文中每一項資訊已驗證；官方商店、包內描述與實戰結算證據分開處理。

目前主要運算入口已擴為[原生全遊戲模型](full-game-model.md)。Google完整52表、更新快取候選與全圖鑑離線運算證據列於[本頁新增批次](#2026-10-31google全量配置與原生全圖鑑運算)，另存`evidence/`及`models/`；沒有藉此增加上述正式data計數或升格實戰Verified。

2026-11-01新增首份[完整選定Prototype可讀規格](native-prototype55-wall-repair.md)：55族18個定義已經獨立逐條審核，當批主底帳為1／125。原生來源、80個接受案例／5次CP與保留失敗的界線見[整合收據](../evidence/full-model-prototype55-acceptance-20261101.json)。後續206及[207物理上限](native-prototype207-physical-cap.md)各通過12項獨立完整審核，當時為3／125；[207與查詢整合收據](../evidence/full-model-prototype207-query3-integration-20261101.json)記錄該版77個精確查詢ID。後續[64族](native-prototype64-attribute-copy.md)曾增至4／125、129／131個ID；當時再加[240豪氣](native-prototype240-hao-qi.md)至5／125、133／135；後接[62神速](native-prototype62-haste.md)至6／125、178／181，再接[40暴擊／無劍](native-prototype40-critical.md)至7／125、249／252，見下方各時期批次。其餘族、實服與全遊戲門檻不隨之升格，正式data計數不變。

後續[幻境當期來源v8](saturday-phantom-vault.md)補普通商店與實際入庫的兩份typed商品向量，以及非零銘文ID的真正Name／SkillConfig consumer。30次普通抽取／gross4500到100%只是一輪有界實測；沒有寶庫抽取／刷新，不推未來完整池、指定卡機率或免費資源收入。獨立寶庫入口仍Unknown，正式data計數與Verified狀態不變。

另新增[FirstBattle原XML來源](native-firstbattle-source.md)與[GuildInstance六個context](native-guild-instance.md)正式實作、13個subject與可攜5＋12項純回歸。原生解析／有條件初始化／人工終局、host-only修補及移位測試各用自己的來源時期，詳見[來源整合](../evidence/full-model-source-producers-integration-20261101.json)。server生成及實服未升格，原始formal data計數不變。

再補[升階238／239真來源](native-card-evolve.md)，保留原32／84B body、60B Card含`+3a`、Pill／opaque scalar及收到evolve的getter。4組人工exchange／1次CP／20負例與正式9pure均有獨立審核；沒有battle、Cocos、真庫存或帳號動作，server合法性與完整Common仍未知。詳見[整合](../evidence/full-model-card-evolve-integration-20261101.json)，不增加上述正式data計數或Verified。

接續已加入[327張完整持有實例](owned-roster.md)、[實際已載入Card／Skill欄位全量對照](../evidence/live-active-config-match-20261031.json)、[全配置建立／引用能力](native-capabilities.md)、[Def Replay](native-def-replay.md)、[豪氣互動](native-interactions-affliction.md)及[兩場真實魔王條件對照](live-boss-calibration.md)，第二場先固定預測再恢復Auto。資料版本、原始私有媒體位置／雜湊、匿名方式、拒絕結果及尚未驗收範圍均另有收據；本頁129來源、226斷言、29規則與6觀測的正式data計數未因此改寫。

後續[Expedition Replay](native-expedition-replay.md)、[神速／附身詞查核](native-haste.md)與[傷害／吸血／治療](native-damage-heal.md)另補原始函數、真原生回查、完整人工對局及重播。附身未找到可綁技能、非空初始extra未閉合等缺口保持明示；詳見[本批整合收據](../evidence/full-model-expedition-haste-numeric-20261031.json)，不把局部回歸增加為正式data的Verified。

| 來源 ID | 連結 | 類型 |
| --- | --- | --- |
| `source:official-home-20261030` | [上海珑思网络官方主站](https://www.longsgame.com/) | official_website |
| `source:google-play-20261030` | [Google Play：三國又如何－最燒腦卡牌策略遊戲](https://play.google.com/store/apps/details?hl=zh_TW&id=org.longs.cardgame.google) | official_store |
| `source:apple-tw-20261030` | [台灣 App Store：三國又如何－十二年經典硬核搭配卡牌](https://apps.apple.com/tw/app/id1189069195) | official_store |
| `source:taptap-android-20261030` | [TapTap 官方 Android 商店頁及遊戲資訊](https://www.taptap.cn/app/15537/all-info) | official_store |
| `source:taptap-server-20261031` | [longsgame：2026年10月31日新服預告](https://www.taptap.cn/moment/864962175582601497) | official_announcement |
| `source:taptap-moderators-20261030` | [TapTap 三國又如何官方論壇人員資訊](https://www.taptap.cn/group/28178/info) | platform_metadata |
| `source:taptap-guide-event-20251003` | [longsgame：2025國慶攻略徵集公告](https://www.taptap.cn/moment/723180795597949761?group_id=28178) | official_announcement |
| `source:taptap-inscriptions-20190819` | [銘文攻略（一）普通銘文：官方帳號轉載玩家文章](https://www.taptap.cn/moment/15214065047570063) | official_repost_player_guide |
| `source:official-guide-undated` | [官方域名上的開局、卡組與技能文章（待複核）](https://www.longsgame.com/guide-start.html) | official_domain_undated_guide |

商店版本只是渠道展示資訊，不代表玩家的伺服端規則配置。主站與 Google Play 的搜尋／開啟結果有日期及頁面快取差異；舊銘文攻略屬玩家文章轉載，另有無日期文章含異常文字，均已在來源 notes 中記錄。沒有把它們的未核實數值導入正式規則。

新增來源須附網址或可持續取得的檔案位置、取得日期、發布日期（未知留 null）、適用範圍及限制。原始遊戲錄影或圖片另存，索引記錄來源位置與可選 SHA-256；不把大型媒體無限制提交 Git。引用轉述應保持精簡，避免整篇文章轉存。

詳見 [公開資料初查](public-research.md) 與 [資料模型](data-model.md)。

## 本輪新增證據批次

| 資料檔 | 內容 |
| --- | --- |
| `data/sources/general-release-candidates-20261030.json` | 沮授官方公告與新卡描述的歷史版主攻略 |
| `data/sources/jushou-panel-20261030.json` | 沮授技能面板原圖、SHA-256與截斷限制；小圖已保存於evidence |
| `data/sources/dungeon-20261030.json` | 官方版本史、卡池報告、闖關回顧及排行榜／獎勵截圖索引 |
| `data/sources/client-resources-20261030.json` | 官網直裝0.42.0 APK與包內Rog說明，2個來源 |
| `data/sources/client-0433-20261030.json` | TapTap 0.43.3 APK、CardBaseInfo、CardSkill及Rog說明，4個來源 |

兩批APK均為 `org.longs.cardgame.longs`，與Google Play渠道套件不同。每批九份 XML 保留原始 bytes、ZIP CRC與SHA-256，查詢前會比對凍結manifest：

| 包內快照 | 取得入口 | 凍結清單 | 配置記錄 |
| --- | --- | --- | --- |
| 0.42.0（96） | [官網直裝APK](https://cdn.longsgame.com/download/sgyrh_420.apk) | [official-0.42.0/manifest.json](../evidence/client-resources/official-0.42.0/manifest.json) | 466 Card、4,135 Skill；舊包未找到沮授 |
| 0.43.3（102） | [TapTap正式商品頁](https://www.taptap.cn/app/15537) | [taptap-0.43.3/manifest.json](../evidence/client-resources/taptap-0.43.3/manifest.json) | 472 Card、4,261 Skill；含沮授Card 182完整技能記錄 |

Skill筆數含等級／變體，Card筆數也不是可用武將數。完整APK來源的 `content_hash` 指APK本身，XML來源的hash指對應原檔；manifest另外保存逐檔雜湊，不能混用。新版4個來源依序為 `source:client-0433-apk-20261030`、`source:client-0433-cards-20261030`、`source:client-0433-skills-20261030`、`source:client-0433-help-20261030`。詳見[0.43.3快照](client-snapshot-0433.md)與[查詢限制](client-catalog.md)。

本次 `org.longs.cardgame.longs` 中國渠道／混服流程啟動後，另完成畫面標示4.53M的熱更新，登入畫面顯示 `Version 0.43.3.18`；未提取、雜湊或比對該熱更新資源，因此正式包內來源的 release 保持 `0.43.3`。該流程的註冊與進服尚未完成，姓名／身分號彈窗只記為該渠道觀測，沒有把登入／註冊畫面當作遊戲機制或實戰觀測。上述快照均標示 `packaged_not_live`，不能取代現行面板或伺服器規則。

使用者更正研究目標為國際服，原先提供的免姓名／身分號實名資訊已獲本輪流程觀測補充：五個APK正常安裝，OS確認套件 `org.longs.cardgame.google`、0.43.3／102、minSdk 23／targetSdk 35；本輪註冊表只有帳號、密碼與確認密碼。明確重填研究憑證登入後，已建立新角色並進入董卓新手序章。登入頁預設116區「擒孟達」，公告國際117區「失街亭」將開；2026-10-30該日尚未驗證普通實戰、地牢或完整登入持續性；2026-10-31後續已取得普通戰報及再次重啟結果，見下節。

實際安裝檔來自APKFab鏡像，並非Google Play直接下載。五個APK簽章驗證成功且使用同一證書，但該證書與longs參照不同，官方Google渠道公鑰尚未核對，是否由Google Play App Signing造成差異仍未知。九份XML與既有TapTap 0.43.3逐bytes相同，因此不重複凍結或改寫既有longs來源身分。靜態結果見[國際客戶端收據](../evidence/international-client-0433-20261030.json)，後續本機結果見[國際服實機收據](../evidence/international-runtime-20261030.json)與[完整界線說明](international-client-20261030.md)。

註冊期間曾短暫出現來源／關聯未知的22級角色，未在該畫面戰鬥或消耗資源；該畫面隔離，不視為研究帳號持有卡或策略資料。本機啟動與新手進入不將來源簽章升格為官方公鑰認證，也不使正式規則或實戰觀測自動變更；2026-10-30該輪未新增正式sources／claims；2026-10-31後續批次另列如下。

新來源的版本與可信度限制分別見 [新將候選](new-generals.md)、[沮授技能](jushou-skills.md) 與 [探地牢](dungeon.md)。公開來源存在不等於最新十張名單完整，歷史模式條文也不自動視為現行設定。

## 2026-10-31國際服UI與普通戰報

- `data/sources/international-ui-20261031.json`：14來源、18項Reported斷言，含本輪登入版本上下文、四個圖示標籤、程遠志教學面板、等待／目標／勝利說明、沮授兩組圖鑑三技能全文，以及地牢50級入口提示。
- `data/sources/campaign-baselines-20261031.json`：7來源，支持`data/observations/campaign-baselines-20261031.json`的2場獨立普通劇情重打。B錄到開戰至結算，C另含升級及返圖；角色等級／生命不同，不當同條件控制實驗。登入截圖被兩批分別作上下文引用，來源記錄數不是唯一原檔數。

圖鑑文字與教學說明維持Reported，戰報只記可見事件及保守偏序；沒有規則升為Verified。原始媒體含識別只留本機，Git來源記錄位置與SHA；未把後拍截圖拼進影片。候選A只錄到戰前，不計實戰。逐項取得時間、限制與雜湊見JSON，採集流程及缺口見[本輪紀錄](international-session-20261031.md)和[收據](../evidence/international-session-20261031.json)。

## 2026-10-31魔王資料

- `data/sources/boss-packaged-20261031.json`：8來源，支持24項Reported斷言及10個候選實體。四份新凍結XML為CommonConfig、SpecialBossLevelInfo、GuildBossLevelInfo與GuildConfig，另引用既有CardBaseInfo、CardSkill、help與TextStrings。六類魔王共12個BossInfo變體；另存兩類邪神，不混用模式。10筆主卡記錄及44個唯一技能引用保留原節點；[八個魔王主卡ID的36筆Skills_5文字](boss-skills-0433.md)另供閱讀。
- `data/sources/boss-ui-20261031.json`：現行國際客戶端登入／入口上下文、Lv10魔*曹植頁、周總與本輪獎表、各灰色按鈕嘗試及軍團邪神入口提示；另引用同日早一批活動說明七條。來源記錄數含不同批次對同一原圖的上下文引用，不等於唯一原檔數。

新XML取自Google鏡像base APK0.43.3／102，與TapTap指定member逐bytes相同；原兩批九份XML與manifest未改。新目錄透過`.gitattributes`停用XML換行轉換，完整來源與信任界線見[包內說明](boss-packaged-0433.md)及[manifest](../evidence/client-resources/boss-google-0.43.3/manifest.json)。它們不代表0.43.3.18熱更新或現行伺服端配置。

該116區批次的UI說明與獎勵表只記Reported，未開戰。外門顯示10級開放，Lv10能進入內頁，開戰提示卻停在未填值的「%d」；不以包內boss=30填補實測缺口。特殊卡區域被提示遮擋，部分獎勵道具只有圖示，未自行補名字或ID。[魔王總覽](boss.md)與[採集收據](../evidence/boss-collection-20261031.json)記錄該批80張新畫面、免費升級及所有限制；原圖含識別，只保留本機。

## 2026-10-31：28區既有帳號魔王實戰

使用者授權的既有角色Lv76，伺服器28區排眾議，登入畫面0.43.3.18；APK來源與熱更新信任界線沿用上文。帳號識別與登入憑證未納入Git。

| 批次 | 已收錄內容 |
| --- | --- |
| `boss-owned-enemy-20261031` | 12來源、26斷言；當輪狀態、特效卡、敵方魔*曹植／曹操／曹真完整面板與雷暴Lv45 |
| `boss-owned-player-20261031` | 18來源、38斷言；六張目前持有卡的培養面板與技能、淨化Lv60，13實體區分一般卡與持有實例 |
| `boss-owned-summons-20261031` | 9來源、24斷言；試打C中虎豹騎、典韋、青州兵完整詳情與曹植當下HP顯示 |
| `boss-owned-inspections-e-20261031` | 6來源、19斷言；試打E的友方夏侯霸、敵方張郃當下詳情與技能；來源、基底及唯一實例對應另留Unknown |
| `boss-owned-trials-20261031` | 4來源、4觀測；A／B／C為部分試打，D為開戰至結算的正式挑戰；087原片混合段落依時間區間分開 |

來源記錄數包含上下文的重複引用，不等於唯一媒體數。當前面板、技能文字與初始培養狀態分開保存；召喚初始值、實例對應與因果尚未確認時保持null。三次試打A／B／C的原片均未錄到結算，完整技術解碼不能改變其partial分類。長片087包含C尾段、D正式挑戰及E補錄開頭，D觀測只使用自己的時間區間；E沒有完整連續戰報，不另計正式觀測。

原片、幀圖與工具命令日誌在本機`outputs/boss-owned-20261031/`，含識別不提交。小型來源、欄位斷言、事件觀測與[採集收據](../evidence/boss-owned-collection-20261031.json)納入Git；完整結果及限制見[魔王採集](boss.md)，資料分層與待驗證機制見[案例模型](boss-model.md)。

## 2026-10-31：早期Python候選與校準證據

早期`battle_model`、`roster_model`及`model_analysis`以15個卡牌模板、65列技能完成曹植局部候選與搜尋。這不是目前原生主後端的全量範圍；720種牌序結果保留為歷史未校準研究。工具及下列收據另記於`models/`、`evidence/`，本頁開頭的129個來源、226項欄位斷言、29項Unknown規則及6項戰鬥觀測計數維持不變。

| 證據 | 適用範圍與用途 |
| --- | --- |
| [原生機制靜態證據](../evidence/native-mechanics-0433-20261031.json) | Google國際包0.43.3／102的arm64程式與包內配置；記錄來源雜湊及局部機制還原，範圍為 `packaged_not_live`，不代表0.43.3.18熱更新或伺服器完整規則 |
| [原生技能排序補證](../evidence/native-skill-order-0433-20261031.json) | 補足非null、長度N≤30技能向量的同priority保序證據；保留前份凍結證據，另記XML、skin、祝福槽與extra技能的輸入順序及未知部分 |
| [圖鑑與模型對照稽核](../evidence/catalog-model-check-20261031.json) | 對照圖鑑預覽、包內候選與模型輸入，區分出生基底及戰鬥中受傷／光環後的當下值；圖鑑預覽本身不證明敵方實際召喚等價 |
| [徐庶八門轉錄修正](../evidence/model-transcription-correction-20261031.json) | 重讀本機044原圖，將先前10%誤錄更正為100%，保留前後文字、原圖位置及雜湊；屬Reported文字修正，不是實測機率或規則Verified |
| [可執行模型與全枚舉收據](../evidence/executable-model-run-20261031.json) | 保留輸入／程式雜湊、720種六卡牌序×3個共同seed×2個profile的4,320次完成結果摘要、64seed結束回合範圍及實戰差異；完整結果留本機，不視為校準通過 |

排序補證已支持上述包內小向量範圍的穩定排序：一般卡先依XML `Skills_N` 子節點順序，再接祝福槽1、槽2；skin可能替換主列表，extra依供給向量追加。`skill_tie_reverse` 因此改分類為 **adversarial ordering stress（對抗排序壓力測試）**，不是另一套同等可能的原生規則。原 `declared-model` 仍是候選，因為模型技能列與實卡的skin、glyph／銘文及extra技能向量尚未完全綁定；初始化證據也不涵蓋所有動態複製／增刪技能的狀態。

來源可追溯、模型可執行與規則已驗證分開處理。正式`simulate`的Verified門檻仍受限制；`model-run/search/compare`保留為Python IR局部研究，新證據沒有把既有Unknown規則自動升格。歷史操作及校準界線見[早期可執行模型](executable-model.md)，目前主要入口見下節及[引擎](engine.md)。

## 2026-10-31：Google全量配置與原生全圖鑑運算

本批完整索引同一Google國際包0.43.3／102的52份`assets/config/*.xml`，原始bytes逐份列manifest，已有相同快照以引用保留；大型APK／ELF仍只存外部。簽章身分界線沿用前述Google鏡像收據，並未改稱官方Google公鑰已核實。

| 配置範圍 | 原始來源與清單 | 配置數量與界線 |
| --- | --- | --- |
| Google APK0.43.3基底 | [52表manifest](../evidence/client-resources/game-google-0.43.3/manifest.json) | 472個Card配置、4261個Skill節點／唯一ID、125種Prototype、241個圖鑑列名；`packaged_not_live` |
| 2026-10-31 app資源快取候選 | [唯讀採集收據](../evidence/runtime-config-collection-20261031.json)、[overlay manifest](../evidence/client-resources/runtime-cache-google-20261031/manifest.json) | 28份快取覆蓋加24份原包引用，共52表；477個Card、4333原始Skill節點／4332個唯一SkillID、126種原始Prototype、243個圖鑑列名 |

登入UI的0.43.3.18只是候選版本上下文，不是XML內嵌標籤。快取狀態為`observed_cache_candidate`；**實際FileUtils搜尋路徑／快取優先順序與伺服器等價仍未知**。477個Card配置包含敵方、召從及特殊卡，不能當可用武將數；243個圖鑑列名也不證明所有養成／裝備組合合法。

候選快取Skill900出現兩筆不同定義；[原生鍵選擇證據](../evidence/native-config-key-resolution-0433-20261031.json)以載入器及實際lookup確認第一筆Proto58被選用，後筆Proto66保留為shadowed。這解決該表的重複鍵選擇，不代表整份overlay已證實在實服生效。全量可查模板及原參數見[原包底帳](../models/game-catalog-0433.json)、[快取底帳](../models/game-catalog-runtime-20261031.json)與[全遊戲模型](full-game-model.md)。

| 新證據 | 支持的成果與限制 |
| --- | --- |
| [完整原生技能機制](../evidence/native-mechanics-complete-0433-20261031.json) | 指定ELF的factory／類別／函數依據；效果可交原始客戶端函數執行，程式依據不等於live Verified |
| [原生依賴審核](../evidence/native-dependency-audit-20261031.json) | 核對已知共用運算設定依賴；八表缺載時拒絕開戰，有界呼叫掃描不冒稱所有虛擬回呼已完備 |
| [原生整合收據](../evidence/native-battle-bootstrap-0433-20261031.json) | 八表回查、21項測試、7組完整離線案例及checkpoint精確重播，涵蓋兵法、召從、VIP敵陣、預置卡與特殊勝利條件 |
| [全部圖鑑ID原生運行](../evidence/native-guide-runtime-check-20261031.json) | 243／243個不同圖鑑CardID各一場指定人工對局終局，0執行失敗，觀測103種exec入口；完整gzip trace留本機並逐檔hash，不代表全部效果成功、分支／搭配覆蓋或實服校準 |
| [原生基礎勝負／回合](../evidence/native-victory-0433-20261031.json) | 牌庫／手牌／場上全空可結束，墓地不計，城牆HP非唯一條件；保存超時、牌空、HP覆寫先後與獨立flags。UI直接支持ceil(nativeTurn/2)，預設80內部turn＝UI40 |
| [敵方producer證據](../evidence/encounter-producers-0433-20261031.json)、[關卡覆蓋底帳](../models/encounter-coverage-runtime-20261031.json) | 1012個encounter、7340主要卡位、575預置卡、449特殊勝利條件；保留敵方instance身分與raw覆寫。972個legacy及20個boss／mode關卡尚有初始化缺口，不因可執行特殊條件就宣稱整關可執行 |

目前以`native-run`執行明示輸入；使用方式見[全遊戲模型](full-game-model.md#執行與重建)。所有原生scenario保留`domain=hypothesis`，包內程式與候選cache範圍分開記錄。建構成功、exec入口、效果成功、分支覆蓋、完整終局及實服校準是不同層次；本批沒有新增正式戰報或改變129／226／29Unknown／6觀測的data計數，也未產生配隊推薦。

## 2026-10-31：原生輸入與玩家約束接續

- [魔王response初始化證據](../evidence/native-boss-initialization-0433-20261031.json)：三條實際producer欄位、原始initPlayers、8個原包／快取候選人工對局及配置checkpoint重播；保留20筆XML-only缺失response。此證據更正[舊producer](../evidence/encounter-producers-0433-20261031.json)對HP欄的文字誤標：currentHP／HPBase被覆寫，maxHP不被該tuple覆寫；舊原檔保留。
- [玩家養成／裝備合法性審計](../evidence/native-loadout-legality-0433-20261031.json)：evolve輸入、等級／星數／養成上限、造型及銘文／符文UI門檻、兩個有方向的衝突getter、原生窄查詢與函數雜湊。配置相容、玩家持有、實服接受保持分開。快取新裝備需evolve8但客戶端養成上限7的衝突另存，沒有自動放寬。
- [原生legacy關卡生成](../evidence/native-legacy-encounter-0433-20261031.json)：972關／7137個descriptor的真正load/getCard回查、483個顯式初始化libc返回值，以及固定卡／隨機卡／隨機銘文／特殊勝利條件的4類完整實驗對局與重播。154個nested RandomCard.rune候選、74個卡位在新wrapper保留阻擋；加上196個外層rune卡位共270個卡位／34關。最終runtime Card producer未證，沒有把972關升格為已校準對局。

以上為離線來源／模型證據，沒有新增帳號操作、正式戰報或data層Verified規則。

## 2026-10-31：地牢狀態、復活身分與Replay時間更正

- [地牢原生狀態收據](../evidence/native-rog-state-0433-20261031.json)：凍結Google國際ELF及原包／快取候選的六種成功response，完整RogInfo／Card池、六個保存Deck、原getter及assignment；12次往返與12對checkpoint、2個置換及10個負例，零戰鬥。CommonConfig Load原始失敗保留，模式level／HP／統率仍阻擋；付費閘及結束狀態consumer不當server費率／剩餘命數。
- [死亡／復活／複製收據](../evidence/native-revive-copy-0433-20261031.json)：兩配置、18個原方法情境及4次完整自動原生運行，分開同一實例復活與100重建新模板、鎮魂閘及所測繼承欄。原假死準備失敗、API移墓與真正致死caller不混算。
- [額外欄位布局](../evidence/native-replay-extra-fields-layout-0433-20261031.json)及[解碼更正](../evidence/live-replay-datetime-eight-short-20261031.json)：DateTime16B有八個signed16，原JSON僅六鍵；Card+0x3a、BP+0x60、Dialog與RNG初始reset各有獨立依據。18項mock通過及獨立重跑，不回填舊採集。
- [稍後實機唯讀核對](../evidence/live-replay-datetime-later-check-20261031.json)：取得當時八欄時間，舊六值及明列遊戲來源欄一致。這不是原預測的新來源或全terminal快照；受限ADB通道已驗helper、完成104次／12690B唯讀後關閉，未修改帳號。

各批來源版本、原始失敗、獨立審核與界線集中於[接續整合收據](../evidence/full-model-rog-lifecycle-datetime-20261031.json)。這些證據沒有新增正式data戰報或把Unknown自動升為Verified。

## 2026-10-31：地牢初選實來源、有源context與裸Replay wire

本批[整合收據](../evidence/full-model-rog-live-wire-20261031.json)連結已審核的程式／測試及根代理保存的public來源；[地牢來源說明](live-rog-calibration.md)截止於`drafted001`與045空布陣，沒有地牢戰鬥或跨層結果。新[匿名初選模型](../models/rog-initial-draft-observed-20261031.json)保留二十候選、初選後八張Card14、十二個Common raw值及有限UI約束，沒有私有未知欄位的值／個別hash，也不是完整RogInfo輸入。

| 證據／入口 | 支持的範圍 |
| --- | --- |
| [LiveRog布局](../evidence/native-live-rog-layout-0433-20261031.json)、[15項mock QA](../evidence/native-live-rog-check-20261031.json) | 有界唯讀cache、GOT／guard／17函式指紋與雙讀；工具自身沒有帳號操作，後續實機capture另保留時間與transport |
| [初選popup布局](../evidence/native-live-rog-card-choice-layout-0433-20261031.json)、[7項mock QA](../evidence/live-rog-card-choice-decoder-20261031.json) | 原GetCard response→popup候選與required count、已選callback→request欄位；實讀20／7／8有獨立public來源，未將RogInfo兩個opaque向量改叫候選 |
| [有源原生context](../evidence/native-rog-context-0433-20261031.json) | 原三getter、兩配置RoleExp全表及有界Common投影；有源初始cache算出50／18800／124，未宣稱完整Common Load、live RoleExp／server等價或實服DerivedVerified |
| [裸wire v1原生運行](../evidence/native-wire-replay-20261031.json)、[v2匿名域更正](../evidence/native-wire-replay-anonymous-converter-v2-20261031.json) | 真writer／parser、額外metadata與單一ordinary入口；run003兩場及CP綁ccf52舊source，v2 ee2bcf只補converter檢查、4pure，原source／tests／doc bytes在v2保存清單定位 |
| [新地牢整合與實來源稽核](../evidence/full-model-rog-live-wire-20261031.json) | initial001/002、choice001、20候選popup、drafted001及九圖有限投影審核；另有稍後第二場Replay990B derived codec獨立解碼，沒有初始化／run、真server packet或改寫原預測 |

活動說明八段有獨立轉錄審核，保留50／100邊界文字重疊、100關後頻率未明及排名嚴格高於50層。文字、原生client程式、cache觀測、條件運算及server規則分層；新證據不自動改變正式129來源／226斷言／29Unknown／6觀測計數。

## 2026-10-31：地牢空槽v2、保存編隊與前戰bridge

本批[整合收據](../evidence/full-model-rog-zero-slot-20261031.json)截止於`deckv2001`及其前戰bridge，原v1／前批收據已正式保存且不重標。056圖只取「陣容保存成功」、無兵法與119/124的有限UI約束，原圖含識別只留本機；沒有合併本次地牢戰鬥、scene error或後續posthoc。

| 證據／來源 | 支持的範圍 |
| --- | --- |
| `deck001/cache.public.json` | v1的60次／34786B唯讀後在decks階段拒絕空槽，沒有state；helper已驗、連線關閉，原失敗保留 |
| [v2布局](../evidence/native-live-rog-layout-v2-0433-20261031.json)、[19項mock QA](../evidence/live-rog-snapshot-v2-check-20261031.json) | 原生Rog編輯／保存／getter證明空槽0；raw signed64位置向量完整保留，27函數指紋與雙讀，未證負數／large64仍拒 |
| `deckv2001/cache.public.json` | 根代理152次／48638B實讀，helper已驗並關閉；pool八張不變，八格`49,4,41,106,52,206,7,0`，strategy0／turn0；安穩client cache仍不是server received旗標 |
| [原生狀態v2](../evidence/native-rog-state-v2-zero-slot-20261031.json) | 只重跑兩配置的四種RogGet空槽案例、八次往返及八對query CP；沒有冒稱重跑v1六kind套件 |
| [真來源離線bridge](../evidence/rog-deckv2-real-bridge-20261031.json) | 已保存cache→匿名derived fixture→原writer／parser／assignment／七卡getter；原生成本119對單一UI約束，Common成本域實際讀0次，不是完整Common Load或serverbody |

未知scalar／兩日期／opaque／Card3a與尾欄只保私有輸入結果，不公開值或個別hash。原context綁v1來源，未因v2出現而自動放寬；正式129／226／29Unknown／6觀測、完整模式未完成及server等價未知均維持。

## 2026-10-31：第一場地牢事後校準及結算路由

[實戰校準收據](../evidence/live-rog-stage001-posthoc-calibration-20261031.json)保留實際7對8初始Replay、256B tape、原兵法、582步及checkpoint重播，與原影片的UI13、敗北、0／7584及六張場上卡值／位置吻合。原生與視讀分別獨立審核；max80僅靜態條件，完整terminal／逐事件／RNG／狀態／佇列未驗。原[預註冊](../evidence/live-rog-stage001-preregistration-20261031.json)不修改，[計畫偏差](../evidence/live-rog-stage001-policy-deviation-20261031.json)明列手動流程未成立與scene快照錯誤，不將事後吻合當forecast。

[RogEnd路由證據](../evidence/native-rog-end-route-0433-20261031.json)分開正常mode15敗北send、aux非零跳過及回頁Get流程；後採15／0並不證明首戰當時路由或server是否接受End。原媒體／失敗／時間均留本機，DTS警告未清除或掩蓋；版本及界線集中於[本批整合](../evidence/full-model-rog-stage001-calibration-integration-20261031.json)。正式data計數不變，完整遊戲與地牢模式仍未完成。

## 2026-10-31：法術免疫、零傷與反彈的局部回歸

新[機制說明](native-magic-damage.md)及[原生證據](../evidence/native-magic-damage-0433-20261031.json)對Google國際ELF `0.43.3/102`、原包與快取候選分別建場。真配置764／60、574／230、513與595／233、701／232補上免疫與零傷的不同callback、遞延400與反彈180；1019／60的divine格只實裝230／232，對233僅有靜態分流依據，沒有配置實驗。人工blessing組合不宣稱玩家可合法裝備。

[固定輸入](../models/native-magic-damage-0433-v1.json)與[4項測試](../tests/test_native_magic_damage.py)保存12次完整原生終點、6次獨立API差分及1組checkpoint精確觀測重播。首輪錯窗失敗、run002實跑test來源與現comment-only AST相等界線，以及兩次peer的範圍／觀測欄位澄清，均保存在[整合收據](../evidence/full-model-magic-integration-20261031.json)。原始65份引用、23個完整函數與12段指令已獨立窄審；本次文件整合不重跑VM或該整批核對。

只覆蓋所列SkillID、空條件、單目標、固定成功亂數帶及非致死首次施放；未將低層繞入口、exec入口或同一終局HP當完整效果證明。原生core、兩份配置及正式129來源／226斷言／29Unknown／6觀測不變，E／F整體、實服及server等價仍未驗收。


## Prototype499兩ID的靜態用途審計（2026-10-31）

補充[兩個Prototype499的用途審計](native-null-skill-499.md)：原生銘文候選載入器明確排除ID1145／1146，兩份52表卻都缺相應Inscription條目；工廠null與候選排除已證，真正producer仍Unknown，沒有補noop或宣告契約C通過。這批只有靜態來源審核，沒有新增VM／實場效果覆蓋。來源為[原生／XML收據](../evidence/native-null-skill-499-0433-20261031.json)及[整合審核](../evidence/full-model-null-skill-499-integration-20261031.json)，使用原包與快取候選兩份52表，各版本分開保留。正式129來源／226斷言／29Unknown／6觀測不變。


## 第二場地牢條件預測（2026-10-31）

新增[第二場地牢條件預測](live-rog-stage002-conditional.md)：預測先推送後，實際UI12勝利、城牆16843／2130、四場位AT／HP與四次兵法序列吻合。遊戲自然停在首個兵法點後才按Auto，字面不中斷政策未成立；max80未成功實讀、完整G仍未通過。成功後觀察到進度0→1及下一關銘文popup，尚未選取銘文。完整[來源、失敗與獨立審核](../evidence/live-rog-stage002-calibration-20261031.json)另批保存，不回寫前戰或第一場posthoc的截止點。


## 一般request的來源身分綁定（2026-10-31）

新增[一般關卡context綁定](ordinary-context.md)：以真正開戰的Story ID與Difficulty零基索引，嚴格對回兩份配置各552個既有encounter來源及原XML片段。10項純測試與1104個來源身分回查通過；這只閉合來源身分，XML到最終敵Card、rune、初始化抽樣及server response關聯仍未知，972個legacy關卡未因此解除阻擋。完整[來源與正式API收據](../evidence/native-ordinary-context-0433-20261031.json)與[整合審核](../evidence/full-model-ordinary-context-integration-20261031.json)分開保存；沒有新增原生對局、實讀或配隊結論。


## 地牢銘文候選有源模型（2026-10-31）

新增[地牢銘文候選模型](live-rog-inscription-choice.md)：唯讀取得五個Inscription ID並由原生consumer接回名稱與技能配置；首份torn保留、第二份穩定。第一項修葺4顯示1040，尚未確認或賦予，未操作主帳既有銘文；1618／1620／1621的候選與模式池路徑仍與server產生器及實際效果驗收分開。[來源與整合](../evidence/full-model-rog-inscription-choice-integration-20261031.json)保留失敗、靜態／純測試與實讀各自截止點。

## 2026-11-01：實際地牢賦予及B閉合計數

[實際2063／模式Card49](live-rog-inscription-choice.md)將事前計畫、原模式快照與去識別主帳不變量提升為正式證據，保留候選歷史全文及不同時點庫存差異；[獎勵收據](../evidence/full-model-rog-reward-actual-20261101.json)明示來源窗、私有配對及server限制。[B對照](native-encounter-producer-closure.md)按原20身分與兩版XML核對，主0／972、0／20及接收端6／20分層，FirstBattle在兩分母外。此批0新遊戲操作／VM，不增加正式129／226／29Unknown／6觀測或完整C／A–H通過數。

## 2026-11-01：64完整族與每manifest可讀查詢

[64完整規格](native-prototype64-attribute-copy.md)完成52／54精確域與12項獨立接受，C主指標4／125；[整合收據](../evidence/full-model-prototype64-query4-integration-20261101.json)保存full peer、metadata delta及原生時期／失敗。新查詢原包129／快取131，不裁spec或外推cache-only，18新pure／6相關CLI與原17／12分時期；完整ref矛盾反例修正後拒答。0新VM／UI／帳號操作，B的0／972、0／20及正式129／226／29Unknown／6觀測不變。

## 2026-11-01：玩家三欄UI限制與實讀

[玩家限制](player-ui-limits.md)保存9原函數／11anchors／4GOT／2literal及唯讀公開capture：cost166、牌組8槽、繼續升階UI7；12region二讀／helperclosed。原source與capture exact，formal callback只有locator變更、11pure/fresh另記新時期；[整合收據](../evidence/full-model-player-ui-limits-integration-20261101.json)索引源／callback／promotion獨立peer與41refs。私有frames／地址／UID不附Git；所有權、配置載入、session、裝備成本及server合法性未升格，正式129／226／29Unknown／6觀測與C4／125／A–H0／8保持。

## 2026-11-01：豪氣完整族與五族查詢

[240豪氣](native-prototype240-hao-qi.md)每版4個原始定義、12條語義驗收經獨立full peer接受；原18主／4configCP／6前置反例與舊180API／8終局分期保存，3221空文字不轉noop。新查詢五族133／135、聯集135、C5／125及其他120Unknown分開，原64與parent3／v8／9／29不變，15formal pure／11CLI／兩版fresh另記，0新原生／UI。見[整合收據](../evidence/full-model-prototype240-query5-integration-20261101.json)，B主0／972、0／20及正式129／226／29Unknown／6觀測不升。

## 2026-11-01：神速完整族與六族查詢

[62神速](native-prototype62-haste.md)原包45／快取46個raw選定定義、12條語義經獨立full peer接受；24主／2configCP與舊16API／16CP／4自然終局分期，空手牌錯oracle及202校正不抹除。新六族178／181、聯集181及119個其他Unknown分開；6303原包60／cache62保留，63xx不是跨版本一律套用。原五族24087B前綴及通用完整ref守門未改，18formal pure／6答3拒CLI／兩版共6 fresh入口另記，0新原生／UI。見[整合收據](../evidence/full-model-prototype62-query6-integration-v2-20261101.json)，B主0／972、0／20、client6／20與正式129／226／29Unknown／6觀測不升。

## 2026-11-01：當次338卡、銘文記錄與成本查詢

[玩家輸入子域](player-current-input-model.md)新增同窗338Card14／實收Common48B／三cap、原UID與64B的匿名跨窗對應及其獨立peer、338原getCost＋整份338 CP、11新增Card原14JSON與normal false出生＋11 CP及各自結果peer。當次338模型是327相同輸入舊結果沿用＋11新結果；共同12欄338與base／本批出生CP僅11分開，不重標舊結果或補缺欄。完整匿名庫存另列111正ID/count與raw0，不宣稱可裝類別或完整Rune庫存。

[成本／限制查詢](observed-player-input-query.md)新增兩個純資料模組、獨立binding與單一應用composition；六族／原327保持，23新formal pure／6答5拒CLI／6fresh入口有獨立審核及來源移位AST對照，0新native矩陣。私有父目錄、真原API／身分proof矛盾和同64B對應欄位均保留原反例及修正。原碼／預註冊以UTF8 exact archive保存、private journal仍本機；候選／proposed等原字句保留生成時點，正式存放與審核見[整合收據](../evidence/full-model-current-player-input-integration-20261101.json)。正式129來源／226斷言／29Unknown／6觀測、B主0／972與0／20、client6／20、A–H0／8不變。


## 2026-11-01 B可觀測來源契約與分群

新增[黑箱驗收說明](native-encounter-blackbox.md)及[機器契約v1](../models/encounter-blackbox-contract-20261101-v1.json)：逐列來源表含runtime992與原包959個適用variant，直接按manifest成員實際path與XML獨立回查1951筆；33個原包缺列不補快取。當次來源分25群，25train／47heldout位置只是提出清單。Story0／1／2先固定，舊UI／leveling暴露及training0當次3AP／10次報價另存，實付未知。原48群／110位置草稿、兩個來源假設失敗、root獨立審核及原公共來源text epochs均保留精確bytes；監工inbox／replies內容及原識別媒體留本機。沒有新增VM或遊戲戰鬥，各新黑箱分子0、client6／20及正式data計數不變。

## 暴擊／無劍40與七族查詢（2026-11-01）

[40完整規格](native-prototype40-critical.md)由真正[完整語義peer](../evidence/native-prototype40-full-selected-review-20261101.json)接受，原包／快取各71列。34接受main／2 config CP與一個原錯oracle失敗分開，原014全文、71列原始來源、100清Rune校正與取整／生命周期來源均正式存檔；未因查詢提升重跑native。

[查詢語義peer](../evidence/native-query7-C40-semantic-review-20261101.json)核245refs與18pure，保存的CLI／fresh另由[結果peer](../evidence/native-query7-C40-saved-query-review-20261101.json)回查。正式提升的測試衍生、zeroignored fresh及中央一致性見[整合收據](../evidence/full-model-prototype40-query7-integration-20261101.json)；歷史候選QA不是正式路徑新測。C完整族為7／125，兩manifest精確ID249／252、聯集252；其他118族、B／G及29正式Unknown不升格。

## Story0實收來源、原初始化與保留期待凍結（2026-11-01）

[入口與限制](native-story-pilot-rule.md)、[機器binding](../models/story-pilot-rule-0433-v1.json)及[完整期待](../models/story-pilot-heldout-expectations-20261101-v1.json)分開原始來源時期與正式locator。初始Replay／context／Battle與7卡39技能rawcountry補讀均保存匿名projection；不是raw server packet或原live64完整相等。原生003 main／整份config CP各init＋1step的保存結果經[實際結果獨立審核](../evidence/story-pilot-20261101/independent-native-training-result003-review.json)，不是拿readiness代替結果peer。

002原flag失敗、003metadata歸屬修正與全部原程式／預註冊／舊pending文字以[歷史epochs](../evidence/story-pilot-20261101/program-sources-original-epochs.json)保留，不回寫或換數值。root回圖只觀察attempt10→9、XP+222及含被動恢復的體力淨-2；報價3與實扣分開，未見完整terminal不升G。training不計sourceprediction通過，B所有主分子仍0，正式129／226／29Unknown／6觀測不變。

## Story1原始來源預測與原UI初始化（2026-11-01）

[Story1實收](native-story-ui-initialization.md)的25項raw預測全等，由[sourcepeer](../evidence/story1-ui-initialization-20261101/independent-source-review.json)獨立核；原固定一步的兩modelview同為(0,0,0)，由[failurepeer](../evidence/story1-ui-initialization-20261101/independent-fixed-step-failure-review.json)核未進CP。原私人journal留本機，只發布有歸屬的public state／metadata衍生，不出口private hash／pointer。

原onWebBattleStart→processStartExtraCard的[完整source／v3規範](../evidence/native-story-original-UI-loop-source-20261101.json)與[readiness](../evidence/native-story-original-UI-loop-readiness-20261101.json)分域；原getter第2次firstTrue即停的兩整run、925B body與10卡48槽全等actual，由[posthoc結果peer](../evidence/story1-ui-initialization-20261101/independent-posthoc-result-review.json)另核。原失敗／期待不改，不把source預測成功與事後初始化校準相加成完整保留驗收；Story2新Start前另須發布此v3與GitHub全文回讀。正式129／226／29Unknown／6觀測不變。

## Story2規則事前發布與逐關接受（2026-11-01）

[Story2完整證據](native-story2-source-acceptance.md)將2b2da0c原規則／literal期待、32d6403原UI算法全文回讀及其後單Start分開；[獨立peer](../evidence/story2-source-acceptance-20261101/independent-source-result-review.json)核65refs、全部source／state／13卡61槽／965B body／整CP與條件來源。新增[接受底帳](../models/encounter-blackbox-acceptance-20261101-v1.json)，僅此runtime逐關1／972，原件false／0不改。來源及exact aliases保存於[archive](../evidence/native-story2-source-acceptance-archive-20261101.json)；terminal後窗聯合fence未建立及AP淨值混恢復均保Unknown，沒有完整G結論。

## 334完整規格與八族正式查詢（2026-11-01）

[334完整規格](native-prototype334-ignore-defenses.md)的c58e獨立全族接受、999f metadata派生與兩版4列／46原fn／12ends時期均保留；正式[immutable-v8](../models/prototype-readable-acceptance-20261101-v8.json)只改334/counts/update，其他124族及schema逐值不變。sourcegraph/archive包含原caller及失敗訂正，原生大trace／CP／ELF仍本機。

[Query8來源archive](../evidence/native-readable-query8-source-20261101.json)保存原None-lineage blocker、typed nonmissing修正、兩個錯測試期待與兩個真formal失敗時期；18＋23已通後不重跑，原41來源精確重用，再完成fresh／CLI。來源語義及正式API未用空值或缺key遮掉Unknown。C8／125、253／256，B1／972、群0與G／A–H不增；完整[整合](../evidence/full-model-prototype334-query8-integration-20261101.json)另核正式bytebindings。

## 使用者取得範圍及卡魂目標（2026-11-01）

使用者直接確認「寶庫＝幻境寶庫」，要求比較一般450／勢力500／V6活動2888並排除金券支出；[研究範圍層](../models/acquisition-research-scope-20261101-v1.json)標明使用者提供與原cached證據。普通／兩勢力同40魂、V6另14且零交集，134個有序row與268份分版模板沿v8 exact；整卡相對普通差25／21、相對勢力四卡／反向29另列於[來源](../evidence/saturday-card-soul-relative-source-20261101.json)。沒有由raw float推概率、由魂數推整卡／滿星或由VIP池推真金獨占；本批0新遊戲／native／query。

## Story3／4預註冊source與原UI循環（2026-11-01）

[完整sourcearchive](../evidence/native-story34-prestart-source-archive-20261101.json)、[manifest](../evidence/native-story34-prestart-manifest-20261101.json)、[prereg](../evidence/native-story34-prestart-prereg-20261101.json)及[獨立readiness](../evidence/native-story34-prestart-readiness-20261101.json)固定兩新Story3／4、原XML/訓練hypothesis/外生白名單與rawfirst／整CP／firstTrue邊界。root正式拷貝的rule／期待為exact副本，不冒新執行；當頁Story3的報價與staleReplay基線另存。未Start、未VM、未加逐關／群／G，詳細範圍見[採集規範](native-story34-source-plan.md)。

## 203完整規格與九族查詢（2026-11-01）

[203來源圖](../evidence/native-prototype203-portable-source-graph-20261101.json)與[full peer](../evidence/native-prototype203-full-selected-review-20261101.json)接受兩manifest28／27列；[immutable-v9](../models/prototype-readable-acceptance-20261101-v9.json)只改203/counts/update203，其他124族及schema不改。原14ends分11先驗main＋1原失敗同rawposthoc＋2整CP，原C334控制另計。

[Query9 archive](../evidence/native-readable-query9-source-20261101.json)保存完整原C8測試來源、共用facade27／28域錯誤及原零測試失敗、manifest scope／碰撞／dispatch修正、cost舊hash失敗與current fixture、80current／fresh12／13CLI的原始stdout／stderr／verdict。host最末ValueError與未執行runner002分清，獨立saved結果接受不冒原host成功。來源審核、metadata及實際結果審核分軸；[整合](../evidence/full-model-prototype203-query9-integration-20261101.json)列正式byte refs與不升格項。

## Story3／4兩個事前來源接受（2026-11-01）

[兩關說明](native-story34-source-acceptance.md)與[接受v2](../models/encounter-blackbox-acceptance-20261101-v2.json)保存原Story2、Story3／4各實際source／overlay／38raw／8card42skills／firstTrue1及整CP；Story3／4真正獨立actualpeer與另一提升portablepeer分工。31算法subject／期待在5c59e13全文回讀後未改，才各單Start，不是事後調值。

Story4 baseline的scene_node_budget_exceeded、root漏state host失敗、原resultfalse／0與peer status誤標更正全保；sourcearchives的完整原文與51exactaliases可核。兩場當頁3AP／10次，後窗各9次／XP+282；AP淨+1／−2含恢復而實扣null，私人媒體／hash不出口。B3／972、boss0／20、群0／25與server/G/完整B分軸；C9／125／Query9、正式29Unknown及A–H0／8不變，見[整合](../evidence/full-model-story34-source-acceptance-integration-20261101.json)。

## DailyBoss當頁一次唯讀來源（2026-11-01）

[原snapshot](../evidence/live-daily-boss-cache-and-normal-limits-20261101.json)與[獨立savedpeer](../evidence/native-daily-boss-cache-saved-review-20261101.json)保存cached1000／40及normal12列各40、754nodes／4016reads58066B／closed9.719754秒。reader的9fn／3GOT／6anchors、原14pure與source-build失敗全文以[白名單archive](../evidence/native-daily-boss-cache-sourcearchive-20261101.json)保存；舊readiness與授權明示projection，不冒exactalias或直接看私圖。

當頁未開始／剩10／40限制／灰色trialchallenge由root UI摘要提供；不把倒數當已驗clock，也不把cached1000當active。80屬原callback正常normal路徑條件推導，B/G/C不加；[整合](../evidence/full-model-daily-boss-cache-source-integration-20261101.json)列正式存放與未閉合模式輸入。

## GuildBoss當頁一次唯讀來源（2026-11-01）

[原snapshot](../evidence/live-guild-boss-cache-and-guild-limits-20261101.json)與[獨立savedpeer](../evidence/native-guild-boss-cache-saved-review-20261101.json)保存cached1101／40、guild兩列1100／1101各40、719nodes／3820reads55698B及closed9.099556秒。[sourcearchive](../evidence/native-guild-boss-cache-sourcearchive-20261101.json)以40個exactUTF8來源保真vptr／selector／第二vector、reader／prereg、原16作者與16獨立pure和準備失敗時期；rootauth安全projection明示非原私圖。

UI GuildConfig與原battle normalcallback不混一，沒有從表40推80或active／callback-time／server來源；[提升peer](../evidence/native-guild-boss-cache-promotion-review-20261101.json)只查4asset／40RT／分期及metadata，不冒重審自身舊readiness。B3／972／boss0／20／群0及C9／125與G不升，見[整合](../evidence/full-model-guild-boss-cache-source-integration-20261101.json)。


## P43雙版有界原生結果與未接受大值域（2026-11-02）

[人讀機制與接受邊界](native-prototype43-bounded-results.md)連到兩版各277完整定義、九形態、原始10欄可逆資料與150檔原source閉包。008兩版各58 API＋1自然終局main及完整coldCP，009另各12條件API main／整CP；獨立actual及root保存bytes核對分域，原pending／failed時點不回寫。[有界接受層](../models/prototype43-bounded-acceptance-20261102-v1.json)明示完整C43=false，真Card567／Skill1268的2.5B大值轉整數與FPCR仍Unknown。原件、失敗及完整journal共953檔逐entryZIP回讀保留本機；Git只收來源／結果／索引。本批0登入、ADB、Computer Use及新挑戰；依#11不再開C43 native epoch，C11／125、正式0／14、條件14／14及A–H0／8不變。


## 14個既有魔王基準的終局瓶頸（2026-11-02）

[人讀總表](boss-baseline-bottlenecks.md)採現行target-index-v3的14個baseline，完整讀原main raw共5,385,429B並對exact summary／metrics／result；根盤點與獨審數值、終態無差。11牆0、1全空、2timeout，71筆HP跨零中12筆後有正HP；最高三回合不代全部回合總額、queued最後牆傷SkillID保持Unknown。[有界接受層](../models/boss-baseline-terminal-acceptance-20261102-v1.json)只接受這14份既有基準的診斷，1101明確為recorded144051，沒有換成另385004情境。原581／28審者pointer-schema失敗及窄28／0更正全保，沒有重跑native／CP或修改原raw。[14目標實戰缺口頁](boss-target-live-gaps.md)只列來源、校準與保留驗證的資料下限，不是新Begin實作或挑戰授權；C11、正式0／14、條件14／14及A–H0／8不變。


## P61治療與P250攻擊吸血完整選定來源（2026-11-02）

[P61人讀](prototype61-source-reviewed.md)／[P250人讀](prototype250-source-reviewed.md)按各自兩manifest完整列出79／81與65／66原定義、全部原params／Condition／Star／Summon及持有來源；[現行採用](../models/health-source-semantics-adoption-20261102-v1.json)接獨立語義審核、P61原207請求與共用writer有限證據。原source/draft、失敗及code可逆保存，root只調導航及接受邊界文字；沒有新native／ELF／帳號操作或配隊推薦。來源算法已決與F數值觀測欠項分開；完整C11不升，正式0／14、條件14／14及A–H0／8不變。


本批亦更正一份來源封裝的本機定位欄：[投影勘誤](../evidence/source-metadata-locator-projection-20261102/erratum001.json)保留原始metadata於本機ZIP；公開只另列同31ee、原常量及code引用的明示安全投影。回血來源保留144份完整原payload，另1份metadata為非原件投影；既有14基準的portable來源封裝同樣採15份原件＋1份投影。診斷資料、算法、計數與Git歷史不變。


## 幻境寶庫與超級十連抽實機核對（2026-12-05）

[人讀紀錄](phantom-vault-super-pack-20261205.md)：Google 國際版 0.43.3.23，研究模擬器只翻頁截圖，未轉、未刷新、未購買、未儲值。寶庫 12 格、超級十連抽卡包預覽機率（與 10/23 快取一致）、儲值活動各檔獎勵與兌換商店金禮券價格均為已確認；寶庫完整獎池、刷出時間與累領規則仍未知。截圖含帳號名稱，留本機 `E:/sanguo-you-ruhe-local/private/live-20261205/`。
