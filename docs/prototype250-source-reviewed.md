> 目前採用邊界：完整選定來源算法已經獨立語義審核；已有原生觀測只精確重用原範圍。完整族仍未接受，C維持11／125，不把來源已決但未動態逐例觀察的分支叫未知算法，也不因此新增native矩陣。原稿及失敗版本完整保留。

> 本頁原稿末段的「待差分」清單是未觀測域，沒有授權新VM。FIFO先pop、閾值比較、滿血分母及正常Wound算法來源已決；共用cleanup每個object只移除首個同pointer節點。極值／特定生命週期與完整F驗收欠項仍保留。

# P250 吸血：完整選定來源規格候選

本稿只對兩份凍結 Android Google 0.43.3／102 資源與同一份已保存原生反組譯負責：原包 65 個選定定義、2026-10-31 runtime-cache 候選 66 個。來源日期與 manifest 的取得語義保留於 `inventory001.public.json`，快取不冒作目前實服。這是 2026-11-02 的來源規格，不是新 native 驗收；完整族接受仍為 false，C11／125、正式輸入 0／14、條件 14／14、A–H 0／8 不變。

已確認的結論是：P250 是攻擊者的 type4 被動。它把攻擊回呼提供的整數 D 放入技能物件自己的 FIFO，稍後依百分比為自己或目前在場友軍治療。D 不是攻擊力、扣血請求、server gross 或傷害總表的別名。已保存 899／3389 群療觀測只保其原接受範圍；本稿沒有重讀戰鬥 raw 或新增動態接受。

## 定義、持有與 14 目標

兩版共同 65 列的原 attributes／有序 children 完全相同；runtime 多出 2297 `[200,100,1]`。self 分支各 43 列，group 分支原包 22、runtime 23。每列恰有三個原 params；p1 的 17 種字面值為 40、50、60、65、70、80、85、90、95、100、110、120、130、150、180、200、300。p2 僅 50／100；p3 僅 0／1。2944–2948 使用 p2=50，其餘為 100。

所有選定列的 Condition、ConditionStar、Summon、Effect 皆為原空字串，沒有自行補 Count、回合數、cap、固定量或 AT 比例。`packaged-rows001`／`runtime_candidate-rows001` 各保存完整十欄 catalog row：原 attributes、順序 children、XML node_path、prototype、params、constructor binding、hidden_text_fields、uncompiled/null effect 狀態、priority。末尾兩份逐列人讀表沒有用技能名稱反推算法。

338 出生快照中，P250 涵蓋 29 個匿名 instance、17 CardID、16 SkillID、34 個有序槽。`owned338-P250001` 對每個 instance 保存完整原出生向量及 P250 槽位；不是當前 effective 技能、完整配裝或實服持有合法性的新驗收。原覆蓋表排名第 5；其完整來源 row 另精確保留，不把歷史 C10 計數當目前 C11。

`focus14-P250001` 逐版保存 14 個目標身份及來源 pointer。原包僅 SpecialBossLevelInfo／1014 的 NPC slot index1、Card12、star5 明列 2943／2948；runtime 的直接 NPC P250 候選為 0。原覆蓋圖另列 runtime 的 7 個召喚候選 CardID（4／30／65／70／118／125／213）、原包 1 個（4），兩版加分候選 Card155／164。召喚候選、特殊加分卡和直接敵 NPC 分域，actual enemy／spawn 數仍為 null。原 CardBase 的所有 Skills_n 字面引用也另存，沒有把超過 maxstar 的繼承群當有效星級。

## 原入口、物件與生命週期

`createSkill` 完整保存來源中，`a3ab04..a3ab14` 原申請 168 bytes，呼叫 `PassiveSkillAttackDrainHP` C1 `9fe504`。這是 malloc requested size；沒有把 host allocator 對齊 extent 冒成原申請量。factory 的 map node 與真正 SkillConfig 分開：共同尾段將 node+28 作 Config，複製原 params、Summon／ConditionStar 等欄位。選定域沒有 8000–8999 ID，該 factory 附帶旗標清除分支不影響本表。

C1 寫 Prototype250、trigger type4、owner pointer、空 Config／params／target list／整數 FIFO、cached D=0、enable+88=0、done+89=0；magic+14=false、+1c=-1、+20=1／+21=0 分別記錄。active 由有號 Prototype<200 判定，所以 P250 是 passive；不能把 +20 叫 active。C1 於 `9fe50c` 從 f15500 載入同一 8-byte 常量，寫到 +0c/+10。根先前 exact metadata receipt 的 `000000009f860100` 可解為 priority0／counter99999；本批只重用該 JSON 與同址來源，不讀 ELF。完整靜態 vtable relocation／runtime C1 逐欄 readback 本批未取得，不從三個 virtual call slot 推完整表。

`onTrigger 9feab0` 先清舊 target list，將 incoming pointer 寫 +60，並配置一個 target node，最後 enable=1。它不檢查 pointer 是否為 null、目標存活或性別，也不在此 append D。該 pointer/list 是觸發上下文，不是 P250 的實際補血對象。

`BattleCard::onAttackedCard 9dce68` 用攻擊者的原完整技能 vector，dynamic_cast 被動後篩 type4。攻擊者 NoPassive counter>0 會在迴圈之前返回，也略過後面的攻擊 aura 檢查。每個 type4 先 `triggerPassiveSkill`（同步 onTrigger，然後入技能 FIFO），返回後才寫 cached D 並把同一 W32 D append 至該技能 +70/+78/+80 整數 FIFO；最後 tail-call 攻擊 aura。沒有在此讀 AT、HPBase 或判 D>0。

原 `doAttackCard` 與 `PassiveSkillSplashAttack` 的 callback callsite 只有 beginReceiveNormalDamage 返回 ≥1 才呼叫 onAttackedCard。normal-damage 的 type2 攔截可令 begin 路由把 kind0/source/target/D 暫存並返回 -1；稍後 `execCardDamageTemp` kind0 分支才取 `receiveNormalDamage` 的返回值，無本地 ≥1 gate 地呼叫 onAttackedCard。kind0 對 target 有 null gate，對 callback source 沒有同等 null gate。不能用普通同步 caller 的正值條件概括全部排程路徑。

type4 的 `triggerPassiveSkill` 不像 type2 當場 exec，而是把技能 pointer 入 Logic 被動佇列。`execTurn` 先處理被動、再暫存傷害、再移動／召喚／回合階段；每次具體更新並不等於一個 UI 回合。`execPassiveSkillInList` 先處理被標記刪除的被動，再 exec 當前 front；done=true 會移除該排程 node。

## 逐步算法與 gating 順序

P250 `exec 9fe580` 的順序不可交換：

1. 立即 done=1。若 D FIFO 非空，先 pop front 到 cached+68，刪掉該 node；即使後面 gate 失敗，這筆 D 也已消耗。若 FIFO 空，保留舊 cached D，不自行清零。
2. 要求 enable、Config、owner 非空、owner.getState()==2、params 長度至少 3。這些 gate 在取 D 之後。
3. 呼叫 `checkSkillCondition`；失敗即返回。選定 65／66 列皆空條件，原空 list 路徑會成功、condition-star sum=0、counter=0；這不是將非空條件及 500／501／502 全域轉授接受。
4. 再呼叫原 `getRandomValue(100,1)`，以有號 `r > p2` 拒絕。原 wrapper 只尾呼 tape reader，忽略看似 100／1 的 bounds；非空 tape 讀 signed byte、遞增循環游標，空 tape 返回 0。p2=100 遇 r101–127 仍失敗，p2=50 遇 r51–127 失敗；負值也可能通過。這不是 server 機率分布或 100% 保證。正規非空 tape 的初始合法游標及 server 有效值域仍 Unknown。
5. 只有 p3==1 走 group；所有其他值走 self，但本選定域的其他值只有 0。沒有讀 ConditionStar 作量額乘法，也沒有依技能星級乘 p1。

Condition 在 RNG 前；D 在兩者前；self 滿 HP gate 又在 RNG 後。因為 P250 不檢查 counter>0，不能從 C1 的 99999 或 condition 成功寫 0 推出冷卻回合／只觸發一次。

## 目標、F32 與治療 writer

令 F32 表示各條原單精度指令的結果，D、p1 先作有號 W32→F32；不是使用 Python 無限精度比例。令 `R=F32(SCVTF(p1)/100.0f)`、`P=F32(R*SCVTF(D))`。

| 分支 | 原目標與量額 | 原 PC |
| --- | --- | --- |
| p3=0 self | 先 `isFullHp`（signed current≥max）即返回；否則 `q=FCVTZS_W32(P)`，owner.receiveHeal(q) | 9fe788–9fe878；數學 9fe850–9fe874 |
| p3=1 group | 在 exec 當下，從 owner.Player 的 field deque 依原順序收所有非 null、state2 的 card；N 為完整 list size。N=0 清理返回；`q=FCVTZS_W32(F32(P/SCVTF(W32(N))))`，依 list 次序對每個非 null card 呼叫相同 receiveHeal(q) | 9fe67c–9fe784；數學 9fe730–9fe75c |

group 沒有使用 chooseCards，沒有抽樣／最高值／對位規則，不排除 owner，也不先挑受傷者。滿 HP 者仍算入 N，自己的 writer 可拒絕；溢出量不重新分配。N 是收集當下的 list snapshot，並非 onTrigger 當下隊伍。傳給 SCVTF 的是 W8，即 size 的低 32 位有號解讀；不將畸形超大容器假定為真遊戲可達。

兩分支都建立原顯示事件：Config.Effect>0 才覆寫，否則 effect31，來源 owner；沒有從視覺物件反推 HP。所有選定 Effect 空，所以走31。P250 不調 `calcHealReduce`；它將 q 原樣傳給 `receiveHeal`。

`receiveHeal 9dd3a8` 另按順序處理：q<0 立即返回；current≥max 返回；若 Wound pointer 存在，讀其 counter，不先要求正數，做 W32(100−counter)；否則 factor100。再 `h=FCVTZS_W32(F32(F32(SCVTF(factor)/100.0f)*SCVTF(q)))`，以 BIC 把負 h 清0，做 W32(current+h)，按 signed compare 與 max 取較小者寫回 current。沒有改 HPBase／maxHP；不是獲得生命上限。該函數不提供可信的「實療返回值」；應直接以前後 current 量差驗證。

例如正常可表示來源預測：p40／D1000 的 self 請求400；p300／D123／N2 的每人請求184（184.5 向零）；滿血的一人仍入 N，另一人不因此取得368。這些是原指令的 host 計算示例，並非本批 native 差分。非負正常域下，HP 上限／Wound 可令實療小於 q；不可把 q×N 當王傷、net、gross 或積分。

## 重入、到期、移除與交互

每個攻擊回呼可為同一技能增加一個排程 node 和一個 D node，因此多筆先入先出；沒有去重成同一回合一筆。onTrigger 的 +60／target list 會被後一次觸發覆寫，D FIFO 卻保留早先 D，不能聲稱每筆 queued D 都攜有不可變 victim snapshot。P250 exec 不使用該 victim 作 recipient，group 又晚讀 Player／field；這個時間域差異必須保留。

enable 不在 exec 結束時清除，空 FIFO 也不清 cached D。刻意 detached 再 exec 在來源上可能使用 stale D，但正常排程每次 done=1 後消耗 node；不能把這推成自然無限補血。owner 離場 state!=2 時仍先 pop D，再返回；這不是復活技能。對象已 free 時，非空 pointer 無法保證安全，任意 free／重入／容器突變的安全性保持 Unknown。

P250 沒有自己特有的 temporary-stat 或 duration writer，也沒有本體中讀 +1c 的到期 gate。共用 `PrototypeSkill::reset` 只把 counter 改99999，沒有清 +68、D FIFO、enable／done。`resetAttribute` 會重設卡屬性、移除 affliction／strategy／once／extra aura，並逐原 skill 呼叫 reset；不能叫它清 P250 所有佇列。reset(true) 回復 current/stored AT 至 base，reset(false) 只將 maxHP 回 HPBase而不自動夾 current；另有 boss HP 限制。

base PassiveSkill destructor 會清 target 與 int FIFO、釋放 params；P250 deleting destructor 進共同 cleanup 後 delete。Logic pending-removal 先除技能排程 pointer 再做 D0，`removeOnceSkills` 會對被動走 removeTriggeredPassiveSkill。這些來源可以界定正常清理路徑，不能證明任意持有 pointer 的外部 callback 或已 free 物件安全。receiveHeal 只寫 HP，沒有將已死亡／已移除 state 改回在場的指令；P250 ownerstate gate、目標 field 收集與最後實際 writer 應分別驗證，負 HP 的瞬時 state2 過渡不補猜。

普通攻擊、濺射及暫存 normal 傷害回傳可受無敵、護盾／牆、type1／2／3／9 被動、保命、致死與 NoPassive 影響。receiveDamage 在通常存活時返回 D，致死時通常返回當時可用 HP，保命等會改返回；raw HP 可先寫負值。P250 應記為 callback-return-derived D，不以「本次傷害」文字把原扣血請求、overkill、available HP、server gross 合併。魔法／直扣 BASE 的 callback 是否由某個其他機制另行補發，須具體 caller 證據；本稿沒有主張所有傷害都會吸血，也沒有主張除此三個直接 callsite 外所有間接呼叫不可能。

## 數值與來源邊界

選定 p1 都是正值，但 D 為有號整數、queued kind0 本地不加正值 gate，零／負值不能從完整模型域刪除；正常同步 caller 的 D≥1 只限制該 caller。q<0 會由 receiveHeal 拒絕。極大 D 乘 p300 可能超出 signed32 FCVTZS 可表示範圍，不能因 p1≤300 就宣稱安全；對這類輸入的轉換結果、FPCR／FPSR與實際可達性，本批保持 Unknown，不憑 Python int 或飽和值補 native。

receiveHeal 的 W32(100−Wound)、F32 轉換與 current+h 的 W32 wrap、signed min 仍須按原序。不能把它改成無限精度 `min(maxHP,current+max(0,heal))` 後宣稱等價。有限示例只覆蓋正常可表示域，不證 NaN／Inf、超界轉換、任意畸形容器或 server 自訂技能值。與 C43／P61／P97 重用的只是同一 hash 函式或地址常量的精確來源條款，不轉移那些族的全部接受。

## 十二項接受狀態與最小缺口

本稿可逐列追來源、寫出完整選定算法，但沒有新的 factory、API 或完整 battle／coldCP。下表的「來源已讀」不等於通過完整族：

| 項 | 已有來源 | 仍待差分／接受 |
| --- | --- | --- |
| 1 定義閉包 | 兩版65／66完整十欄、raw XML一對一、原引用與338／14候選分域 | 兩版factory/readback未新測；名稱不作效果 |
| 2 ABI／旗標 | 原168申請、C1各寫入、priority/counter同址根常量、class/type4 | 完整vtable／C1 readback未閉合 |
| 3 原caller | 普通／濺射 ≥1 gate、queued kind0返回回呼、NoPassive | 真caller＋原D對每個對象的動態資料流未整族驗 |
| 4 目標 | self／全部state2 field；group包含owner／滿HP，無抽樣 | 0／1／多對象、離場／同ID召喚的原API差分未齊 |
| 5 順序 | D先pop、Condition→RNG→分支、self滿HP在RNG後 | 同一物件多筆D與失敗後消耗／游標需觀測 |
| 6 條件 | 全選定Condition/Star空、空list通過不乘星 | 非空grammar非本表selected域；不轉授500／501／502 |
| 7 機率／觸發 | p2=50／100 raw signed比較、空tape0／循環 | 正規tape游標及server分布Unknown；沒有猜百分率 |
| 8 量額／取整 | 逐步SCVTF/F32/FCVTZS，group先除N再轉整 | 可表示邊界、零負、大值與超S32/FP環境待驗 |
| 9 writer | receiveHeal原請求／Wound／cap／W32 ADD | 實療與q、溢出／禁療及負HP過渡狀態差分未齊 |
| 10 排程／快照 | 每hit D FIFO、victim覆寫、晚讀field、done消耗 | 多hit／nested／移除與field變動的原連續case待驗 |
| 11 抗性／致死 | NoPassive上游與normal各防護、ownerstate gate | 保命／死亡／召喚身份及再回呼沒有全域動態接受 |
| 12 lifecycle | reset不清D、共用刪除路徑、無自身duration/temp | 重入／reset/free與完整自然fixture main＋wholeCP待驗 |

必要的下一步若由根另行決定，應限於來源尚不能判定的原 API／資料流：同一原物件兩筆 D 含中途失敗；p2=50／100 的門檻游標；group滿HP／離場分母；Wound與上限；零負／真大值的原轉換與writer；正常caller到終局及完整coldCP。這只是缺口清單，沒有建立新執行epoch、VM授權、替換技能或 noop。完整技能向量／原 caller／身分與所有副作用仍是門檻，不能以多個 source hash 或單一觀測湊 C12。

## 保存與操作

全部產物限本 ignored 目錄。新保存 22 個完整函式 body；P250 專屬主體與主要回呼全文已讀，較外層 execCardDamageTemp／Splash 僅採明示 callsite 切片，前者另有先前已讀同 hash 全文可重用。另以 exact hash 重用已讀共用來源，每項的讀取範圍在 `source-contract002.public.json`。原始 saved ASM、兩 manifest／XML、完整 birth／candidate圖與舊群療條款都以三鍵 SourceRef 綁定。本批 ELF／VM／native／live／Git／正式修改皆0。

inventory reader 的首稿多一個右括號、第二稿把 params dictionary 當 list，兩份原 script 與失敗收據均保存；第三稿只修讀 schema，原 row 十欄不改。308／0 是新的純來源／raw投影檢核，不是 native 測數，也不重標舊觀測。其餘 source／公式例檢核另列，未使用 monkeypatch 或 mock hash gate。


## packaged 全部選定列

下列空條件／空Summon／空Star／空Effect適用每列；原Description與完整十欄在對應rows JSON保留。

| SkillID | 原名稱（只作標籤） | p1 | p2 | p3／分支 | XML node_path |
| --- | --- | --- | --- | --- | --- |
| 46 | 吸血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[46]` |
| 47 | 吸血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[47]` |
| 48 | 吸血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[48]` |
| 49 | 吸血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[49]` |
| 50 | 吸血5 | 85 | 100 | 0／self | `/SkillRoot[1]/Skill[50]` |
| 895 | 血月1 | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[895]` |
| 896 | 血月2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[896]` |
| 897 | 血月3 | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[897]` |
| 898 | 血月4 | 130 | 100 | 1／group | `/SkillRoot[1]/Skill[898]` |
| 899 | 血月5 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[899]` |
| 1081 | 吸血 | 200 | 100 | 0／self | `/SkillRoot[1]/Skill[1081]` |
| 1151 | 血月 | 200 | 100 | 1／group | `/SkillRoot[1]/Skill[1151]` |
| 1408 | 血月 | 300 | 100 | 1／group | `/SkillRoot[1]/Skill[1408]` |
| 1655 |  | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[1655]` |
| 1656 |  | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[1656]` |
| 1657 |  | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[1657]` |
| 1658 |  | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[1658]` |
| 1659 |  | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[1659]` |
| 1822 | 狂骨1 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[1822]` |
| 1823 | 狂骨2 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[1823]` |
| 1824 | 狂骨3 | 90 | 100 | 0／self | `/SkillRoot[1]/Skill[1824]` |
| 1825 | 狂骨4 | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[1825]` |
| 1826 | 狂骨5 | 110 | 100 | 0／self | `/SkillRoot[1]/Skill[1826]` |
| 1827 |  | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[1827]` |
| 1828 |  | 80 | 100 | 1／group | `/SkillRoot[1]/Skill[1828]` |
| 1829 |  | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[1829]` |
| 1830 |  | 100 | 100 | 1／group | `/SkillRoot[1]/Skill[1830]` |
| 1831 |  | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[1831]` |
| 2165 | 吸血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[2740]` |
| 2166 | 吸血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2741]` |
| 2167 | 吸血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2742]` |
| 2168 | 吸血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2743]` |
| 2169 | 吸血5 | 85 | 100 | 0／self | `/SkillRoot[1]/Skill[2744]` |
| 2403 | 傲世1 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2470]` |
| 2404 | 傲世2 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2471]` |
| 2405 | 傲世3 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2472]` |
| 2406 | 傲世4 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2473]` |
| 2407 | 傲世5 | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[2474]` |
| 2921 | 剑圣1 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2310]` |
| 2922 | 剑圣2 | 65 | 100 | 0／self | `/SkillRoot[1]/Skill[2311]` |
| 2923 | 剑圣3 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2312]` |
| 2924 | 剑圣4 | 95 | 100 | 0／self | `/SkillRoot[1]/Skill[2313]` |
| 2925 | 剑圣5 | 110 | 100 | 0／self | `/SkillRoot[1]/Skill[2314]` |
| 2933 |  | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2322]` |
| 2939 | 嗜血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[2328]` |
| 2940 | 嗜血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2329]` |
| 2941 | 嗜血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2330]` |
| 2942 | 嗜血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2331]` |
| 2943 | 嗜血5 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2332]` |
| 2944 |  | 40 | 50 | 0／self | `/SkillRoot[1]/Skill[2333]` |
| 2945 |  | 50 | 50 | 0／self | `/SkillRoot[1]/Skill[2334]` |
| 2946 |  | 60 | 50 | 0／self | `/SkillRoot[1]/Skill[2335]` |
| 2947 |  | 70 | 50 | 0／self | `/SkillRoot[1]/Skill[2336]` |
| 2948 |  | 80 | 50 | 0／self | `/SkillRoot[1]/Skill[2337]` |
| 3389 | 血轮1 | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[3254]` |
| 3390 | 血轮2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[3255]` |
| 3391 | 血轮3 | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[3256]` |
| 3392 | 血轮4 | 130 | 100 | 1／group | `/SkillRoot[1]/Skill[3257]` |
| 3393 | 血轮5 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[3258]` |
| 3587 | 东洋1 | 60 | 100 | 1／group | `/SkillRoot[1]/Skill[3452]` |
| 3588 | 东洋2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[3453]` |
| 3589 | 东洋3 | 120 | 100 | 1／group | `/SkillRoot[1]/Skill[3454]` |
| 3590 | 东洋4 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[3455]` |
| 3591 | 东洋5 | 180 | 100 | 1／group | `/SkillRoot[1]/Skill[3456]` |
| 6039 |  | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[4130]` |

## runtime_candidate 全部選定列

下列空條件／空Summon／空Star／空Effect適用每列；原Description與完整十欄在對應rows JSON保留。

| SkillID | 原名稱（只作標籤） | p1 | p2 | p3／分支 | XML node_path |
| --- | --- | --- | --- | --- | --- |
| 46 | 吸血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[46]` |
| 47 | 吸血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[47]` |
| 48 | 吸血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[48]` |
| 49 | 吸血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[49]` |
| 50 | 吸血5 | 85 | 100 | 0／self | `/SkillRoot[1]/Skill[50]` |
| 895 | 血月1 | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[895]` |
| 896 | 血月2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[896]` |
| 897 | 血月3 | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[897]` |
| 898 | 血月4 | 130 | 100 | 1／group | `/SkillRoot[1]/Skill[898]` |
| 899 | 血月5 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[899]` |
| 1081 | 吸血 | 200 | 100 | 0／self | `/SkillRoot[1]/Skill[1081]` |
| 1151 | 血月 | 200 | 100 | 1／group | `/SkillRoot[1]/Skill[1151]` |
| 1408 | 血月 | 300 | 100 | 1／group | `/SkillRoot[1]/Skill[1408]` |
| 1655 |  | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[1655]` |
| 1656 |  | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[1656]` |
| 1657 |  | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[1657]` |
| 1658 |  | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[1658]` |
| 1659 |  | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[1659]` |
| 1822 | 狂骨1 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[1822]` |
| 1823 | 狂骨2 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[1823]` |
| 1824 | 狂骨3 | 90 | 100 | 0／self | `/SkillRoot[1]/Skill[1824]` |
| 1825 | 狂骨4 | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[1825]` |
| 1826 | 狂骨5 | 110 | 100 | 0／self | `/SkillRoot[1]/Skill[1826]` |
| 1827 |  | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[1827]` |
| 1828 |  | 80 | 100 | 1／group | `/SkillRoot[1]/Skill[1828]` |
| 1829 |  | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[1829]` |
| 1830 |  | 100 | 100 | 1／group | `/SkillRoot[1]/Skill[1830]` |
| 1831 |  | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[1831]` |
| 2165 | 吸血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[2740]` |
| 2166 | 吸血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2741]` |
| 2167 | 吸血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2742]` |
| 2168 | 吸血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2743]` |
| 2169 | 吸血5 | 85 | 100 | 0／self | `/SkillRoot[1]/Skill[2744]` |
| 2297 | 血月* | 200 | 100 | 1／group | `/SkillRoot[1]/Skill[2876]` |
| 2403 | 傲世1 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2470]` |
| 2404 | 傲世2 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2471]` |
| 2405 | 傲世3 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2472]` |
| 2406 | 傲世4 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2473]` |
| 2407 | 傲世5 | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[2474]` |
| 2921 | 剑圣1 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2310]` |
| 2922 | 剑圣2 | 65 | 100 | 0／self | `/SkillRoot[1]/Skill[2311]` |
| 2923 | 剑圣3 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2312]` |
| 2924 | 剑圣4 | 95 | 100 | 0／self | `/SkillRoot[1]/Skill[2313]` |
| 2925 | 剑圣5 | 110 | 100 | 0／self | `/SkillRoot[1]/Skill[2314]` |
| 2933 |  | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2322]` |
| 2939 | 嗜血1 | 40 | 100 | 0／self | `/SkillRoot[1]/Skill[2328]` |
| 2940 | 嗜血2 | 50 | 100 | 0／self | `/SkillRoot[1]/Skill[2329]` |
| 2941 | 嗜血3 | 60 | 100 | 0／self | `/SkillRoot[1]/Skill[2330]` |
| 2942 | 嗜血4 | 70 | 100 | 0／self | `/SkillRoot[1]/Skill[2331]` |
| 2943 | 嗜血5 | 80 | 100 | 0／self | `/SkillRoot[1]/Skill[2332]` |
| 2944 |  | 40 | 50 | 0／self | `/SkillRoot[1]/Skill[2333]` |
| 2945 |  | 50 | 50 | 0／self | `/SkillRoot[1]/Skill[2334]` |
| 2946 |  | 60 | 50 | 0／self | `/SkillRoot[1]/Skill[2335]` |
| 2947 |  | 70 | 50 | 0／self | `/SkillRoot[1]/Skill[2336]` |
| 2948 |  | 80 | 50 | 0／self | `/SkillRoot[1]/Skill[2337]` |
| 3389 | 血轮1 | 70 | 100 | 1／group | `/SkillRoot[1]/Skill[3260]` |
| 3390 | 血轮2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[3261]` |
| 3391 | 血轮3 | 110 | 100 | 1／group | `/SkillRoot[1]/Skill[3262]` |
| 3392 | 血轮4 | 130 | 100 | 1／group | `/SkillRoot[1]/Skill[3263]` |
| 3393 | 血轮5 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[3264]` |
| 3587 | 东洋1 | 60 | 100 | 1／group | `/SkillRoot[1]/Skill[3458]` |
| 3588 | 东洋2 | 90 | 100 | 1／group | `/SkillRoot[1]/Skill[3459]` |
| 3589 | 东洋3 | 120 | 100 | 1／group | `/SkillRoot[1]/Skill[3460]` |
| 3590 | 东洋4 | 150 | 100 | 1／group | `/SkillRoot[1]/Skill[3461]` |
| 3591 | 东洋5 | 180 | 100 | 1／group | `/SkillRoot[1]/Skill[3462]` |
| 6039 |  | 100 | 100 | 0／self | `/SkillRoot[1]/Skill[4161]` |

## 來源閉包與標籤更正（002）

`derivation-closure001.public.json` 補齊原 catalog 程式、其三份既有 evidence 及兩版各52表的實際依賴／精確 hash；這是來源閉包，不是新效果驗證。001 的 source-contract 曾在濺射 callsite 的 scope 標籤誤寫一個未證的 Prototype 數字，002 刪去該數字，只稱 SplashAttack family；原 body、PC、算法、65／66定義及所有數字不改。001原件與兩個reader失敗均保留。


[現行來源接受與索引](../models/health-source-semantics-adoption-20261102-v1.json)記錄完整資料、來源及審核；這不取代[完整族接受查詢](accepted-readable-query.md)的C11門檻。
