# 諸葛果155：本持有實例的物理／法術吸收量化規則

2026-11-01；國際Google0.43.3／102、凍結原庫31ee、原更新快取及既存三方案。這是3399／P330、3404／P331精確參數`[20,60,0,0]`的來源與既有對局說明，未驗收完整Prototype族。本吸收分析未新增原生試驗，298項來源與既存trace核對通過。

## 可照寫的選定規則

**60是raw roll≤60的門檻，成功擋整筆來襲，並非減傷60%。** 原RNG直接從非空tape取下一個signed byte，前移一格並循環；在本批明示1–100 tape上比較，含60。沒有驗證server隨機分布，不能把這個門檻另當本場必有60%成功。incoming≤0時不抽這一格；正incoming即先抽，之後才檢性別，故女性或NULL來源也可能已消耗RNG才失敗。

1. **讀的是來襲者性別。** `Card::isFemale`從CardID配置取得Female；若攻擊者rune對應的SkillConfig是P504，改用其第一參數非零與否。原6800參數0、6801參數1。BattleCard建構時將結果快取在B2；觸發時讀這個byte，不重新查owner諸葛果的性別。原586／587的XML `Female=""`保留原字串，沒有手填0；本批實際成功端點與男性predicate為false的來源路徑一致，沒有直接讀性別byte的獨立hook。
2. **P330物理incoming是減免前的攻擊總值。** `beginReceiveNormalDamage`先以W32加總攻擊者storedAT與temporaryAT，寫入該3399物件的+68，再同步`onTrigger`。目標正stealth更早拒絕；目標NoPassive8正值會略過這批type1抗性。抽到≤60且來源非女性時active88=1；P330的source=NULL分支會跳過性別檢查而保留成功，但正常物攻入口本來先解參考攻擊者，不能把NULL當正常可達實戰輸入。
3. **P331法術incoming是呼叫者傳入的有號值。** 非負`checkCanBeMagic`把W2寫入+68，handler將source寫入+60；只要這次P331成功active1，原query立即false，`beginReceiveMagicDamage`回−1並跳過實際法傷。這一支排除P240；不能搬用緩步的負incoming「230／240逐項覆寫」規則。P331遇NULL來源會清active0，與P330不同；queued exec還會重檢來源性別。
4. **增攻在稍後的queue執行。** type1／11都先同步handler決定active，再queue同一個skill pointer；queue沒有複製source60／incoming68／active88。exec設executed89=1，active／config／owner合格才執行；原p3=0走增攻，數值為`FCVTZS_W32(F32(F32(F32(20)/F32(100)) * F32(incoming68)))`。本批有限正值範圍內是朝0取整，1000→200、1900→380。再呼原`attackChange`，對storedAT作W32相加、負結果夾0，ATBase與temporary不變。這裡沒有讀實扣HP，也不是「先扣血再回20%」。
5. **門檻與後置事件分開。** NoMagic4／15是施法者普通magic phase門檻，接收端query與兩個非magic passive handler沒有同一門檻；直接queue也不等於普通phase。正NoPassive8若已存在會在接收入口略過吸收，3509／P241的免封印施加判定是另一路，本批不冒稱測過正NoPassive分支。P330擋下傷害後不設miss／stealth bool，所以`doAttackCard`仍可能派發攻擊者type5後置handler；不能稱整段攻擊所有事件都取消。
6. **共享槽與持續性。** 後續同物件query可以覆寫60／68／88；queued exec讀執行當下的槽，不能把每次成功query當成不可變獎勵快照。本批每筆AT都連到相同skill instance的最近onTrigger及其真正exec／AT API框，無中間同instance onTrigger。兩exec本身沒有回合倒數或AT到期，這是storedAT成長；不能因此承諾跨其他改攻／重置／重新初始化永遠保留。原`PrototypeSkill.reset()`本身只重置counter99999，不清這些決策槽。

## 真正見證與7220／7360從何而來

| 方案／技能 | 真正鏈 | incoming→結果→AT |
|---|---|---|
| 成長3399 | onTrigger404→405、exec406、AT407→408，同一原155及skill pointer；來源為原王586 | 原來源函式將攻擊1000＋temporary900寫+68，鄰接同source快照均1900；active1，來源支持整筆擋下；queued +380，2102→2482，HP保持8120 |
| 替換版3399 | onTrigger451→452、exec453、AT454→455，相同原實例鏈 | 同樣source-derived1900→active1→+380，2102→2482，HP保持9120 |
| 兩版3404 | 原護衛587的945／P4真parent；gate117、onTrigger118→119、gate返回120、exec122、AT123→124 | **raw W2=1000→active1→native gate=false→+200，1702→1902**；HP始終7720 |

945原配置是「1000法傷＋昏迷」，不是純狀態dummy1000。原handler在扣血前拒絕整筆1000，亦跳過該目標後續昏迷，所以實扣HP為0仍能轉200攻。物攻沒有直接hook初始normal gate或+68：1900是按真source pointer、前後穩定AT及精確原寫槽路徑重建，明確屬來源推導；不能標成raw slot讀值。法術incoming與allowed則有完整API原配對。active88為直接觀測，source60／value68未直接讀；原001混合boolean誤標已以002分欄修正，原稿保留。

| 既存方案 | 3399實際增攻分布 | 3404實際增攻 | 合計／終局AT |
|---|---:|---:|---:|
| 成長 | 17×200＋9×380＝6820 | 2×200＝400 | 7220／8922 |
| 生存／輸出替換 | 12×200＋12×380＝6960 | 2×200＝400 | 7360／9062 |

兩版各35次3399 onTrigger，分別26／24次active1；較少次成功也可能因來襲值較大而增攻更多。全部AT增量都從配對原API重算，沒有按同額找因。RNG未直接hook：選定物攻whole-step tape分別唯一21／56，法術step消耗81、43且成功來源規則只容43，這些是來源＋step約束推導，非直接RNG回傳觀測。

前期爆發方案沒有155，原raw亦無3399／3404，故明列不適用，不造第三路觸發。這份解釋不是14446總傷差的單技能隔離因果分解，也沒有新認證gross、server積分、最佳配隊、全338或完整C族。完整來源見`source001.public.json`，以`trace-witnesses002.public.json`為最新見證；各原raw雜湊、001原稿與metadata修正一併保留。


## 正式查核範圍

[機讀規格](../models/guild-boss1101-card155-absorb-20261101-v1.json)與[完整來源／配對見證](../evidence/guild-boss1101-mechanism-followup-preservation-20261101.json)分列。另一代理再做176項窄查，披露其先前算過AT總量，本次審的是新control/data-flow規格；沒有把舊總量當新獨立發現。這是當前3399／3404參數與選定真caller的有界解釋，完整330／331族及server分布未因此驗收。
