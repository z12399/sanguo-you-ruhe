# 今日軍團邪神1101：有界API差分與舊training自然端點

後續已用[新死亡派發試驗](guild-boss1101-death-dispatch.md)補驗moving→onDied→type16→原7026：我方死亡active1加10000；同邊護衛死亡active0仍入列／執行、不加王攻，另保留我方1721合法加200。兩cold三組共6片段及507獨立核對；下方原epoch012的Unknown與來源時點保留，不回寫舊結果，不宣稱完整341族已通過。

2026-11-01。Google國際Android0.43.3／102凍結原生庫31ee，配2026-10-31快取候選配置；UI版本0.43.3.18與原生庫來源分列。只適用1101原王586 Lv80★5與四張原護衛587 Lv80★3，以及已保存的完整訓練輸入。原response tuple仍屬來源推導輸入，不是本批新取得的server資料。

## 本批實際完成了甚麼

epoch012已在兩份新root精確授權後，從同一個動態started checkpoint執行**10個原API變體＋1個無介入control**；它們不是10場完整戰鬥。先沿原Guild初始化、原完整技能／裝備／tape與原手動→Auto控制，23步來源投影吻合，再掃120步取得第一個來源有效CP。全批159 gate steps、585 events：**7個選定端點吻合、3個Unknown、0failed**，保存的預測各一次，沒有自動重試。

CP在native turn12、phase2，原王／至少一原護衛及原我方牌在場，passive／cleanup／summon三佇列均0；這不代表moving等全部生命週期工作也空。11次還原的公開完整context一致，observer事件／曲線prefix及重建CP hash吻合；沒有宣稱逐byte比較全部guest記憶體。600秒是原計畫時限，沒有另存可獨立量測的實際walltime。

| 原API變體 | 實際可核對端點 | 判定 |
| --- | --- | --- |
| wall10001 | 牆返回−1、HP維持499965600；queued C342對原王請求／返回／HP扣損1000 | matched |
| guardD1001 | 當前N=2：其他兩卡各400、本人200；aggregate返回1000，餘1不補，王份額400 | matched |
| bossD1001_attacker | 原王受1001，對我方反擊500的完整pair吻合；CPAT1000的一半與incoming1001的一半都截為500 | **Unknown：非判別碰值** |
| bossD1001_null | 原王受1001，沒有本次C204反擊divine端點 | matched，限null源API負對照 |
| boss_percent10 | 原percentage→base鏈以basis7000產生700，返回及HP吻合 | matched |
| guard_percent10 | 同一路以basis2000產生200，返回及HP吻合 | matched |
| boss_stun_magicgate_true | type5／value1經原負值gate；240同步onTrigger及gate返回false，沒有新增Stun | matched，限此caller |
| boss_stun_magicgate_false | 明示API跳過magic gate，仍於340 property mask的BNE拒絕type5 | matched，非玩家合法繞過抗性的證明 |
| ally_lethal | request22257、原返回22256；rawHP22256→−1，dieCard/state3、移入grave已見，沒有本次C341端點 | **Unknown：後續死亡派發未閉合** |
| guard_lethal_same_player | request269079、原返回269078；rawHP269078→−1，dieCard/state3、移入grave已見 | **Unknown：後續死亡派發未閉合** |

兩個lethal不是「只改HP」；但也不能說onDied／type16已驗。已保存scheduler把onDied交給execMovingCard；本fixture只drain原execPassiveSkillInList，未補跑moving／tick。缺完整onDied/type16 hook及端點，保留Unknown；本批未補跑moving／tick，後續須另立明示試驗。

D04先按完整CP技能／property、entry ID及parent_API_stack定位唯一percentage→base鏈，再驗request／return／store／HP；不能挑amount符合預測的那筆。完整唯一350對700應failed；多重／缺鏈或有明示interception證據才Unknown。只有可唯一歸因的正值非致死交易才作效果等式；raw signed HP、保命校正、available HP、返回值與gross分開，不能將請求或負HP差普遍當傷害。

## 舊training另有可讀的自然端點

以下來自既有baseline完整raw，**不是新對局、不是heldout，也不回填本批D03的Unknown**。

| 7026 onTrigger步 | 參數指向的我方實例 | exactcaller attackChange配對的storedAT |
| ---: | --- | --- |
| 544 | 原Card61 | 1000→11000 |
| 663 | 原Card25 | 11000→21000 |
| 720 | 我方新造Card10 | 21000→31000 |
| 754 | 原Card64 | 31000→41000 |
| 761 | 我方clone587 | 41000→51000 |

五次都保存真onTrigger參數、同技能後續exec及自身attackChange(10000)完整pair；HP與one-turn AT沒有被這個加攻改動。同ID不能代替實例身分：新10由Card61的2784/P94建立；我方clone587由state3的Card64、2869/P346→臨時2886/P100建立，64位返回／producer／owner一致。新10在step718、新clone587在760也有同實例dieCard→dieConjureCard/state4，再接上述王+10000，沒有把我方clone當敵護衛或把出生currentAT1／currentHP1、ATBase400／HPBase及maxHP300000混為通用基值。

自然7029有11個完整反擊pair，5個在王增攻後。例step575，exec AT11000→請求5500／返回5500，而incoming5270的一半只有2635；可區分這兩個數值解釋。11對onTrigger與exec的AT都相同，因此**不能單靠這批數字區分trigger時AT與exec時AT**，執行時讀值另有原source支持。反擊目標是我方，不能計成王體傷；例如向1HP clone請求20500，只返回1，請求不是實得傷害。

原王7028可對齊11次：10次同一手牌wait+5，一次負值gate拒絕後不變。例step152對我方157手牌，gate通過、wait1→6，同turn phase4且沒有draw tick／其他skill混入；step775對我方64，gate拒絕、wait2→2。原gate amount−1、Prototype tag63、bypass false；排除我方Card61複製出的同SkillID施放，不稱延後固定五個UI回合。

945四原護衛均見hand→field後下一步exec（92→93、142→143、199→200、265→266）。1000法傷gate四次通過，其中三次有唯一base store／返回／HP扣損1000；step200沒有baseHP端點，原因不在此強補。四次均有beginReceiveAffliction(type5,value1,sourceowner,true)，控制gate三次通過、一次拒絕；baseline curve/fullview沒有最終Stun5值欄位，所以**最終Stun值未觀測**，不能把void返回或入參當已成功施加。

## 對組合搜尋的限制（條件推論）

這批端點可先約束後續的機制假說：我方召喚物死亡可能餵高王攻，再提高反擊風險，不能把造牌當成無代價續航；護衛分攤的aggregate也不能代替王體傷。百分比技能須按原7000／2000 basis計算，不能按王的共享數億HP外推。這些是選擇對照試驗的依據，尚不表示少攻擊、少召喚或某張卡必然最優；需保留完整技能、出場與死亡鏈後比較累積王傷。

## 保存與未驗範圍

10個變體及control的11份原gzip逐bytes保留，progress原JSONL可逆gzip別名另記decoded SHA。CP、所有預測／評估／結果、原計畫／授權、完整009–012原碼與host QA，以及peer001–004、helper失敗與修正全文保存在來源補集；既有119函式機制來源gzip和後端來源gzip逐hash重用，不重抄全部歷史。詳見[保存manifest](../evidence/guild-boss1101-api-differential-preservation-20261101.json)與[實際安全摘要](../models/guild-boss1101-api-differential-observations-20261101.json)。

009的自審問題、010的request-only／碰值／raw-first缺口、011的D04來源鏈缺口與012修正分開保存；009–011未執行，不把host PASS改稱native PASS。附錄讀者曾把7028的Prototype tag誤假為−1，失敗log／script保留，改為原body從skill+8讀到的63後才完成附錄，沒有改raw或原source。

原候選封裝0新VM／ELF／ADB／UI／私檔／Git／正式寫入；實際來源批次的已授權原API運算另有收據。正常持有陣容CLI由另批驗收，本API差分不重算CLI完成度。7 matched不是九技或完整族全分支通過；B0／14、C10／125、A–H0／8、server合法性、gross與傷害→積分公式均不因此升格。
