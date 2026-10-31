# C207單次物理傷害上限：完整selected48規格候選

這份規格以固定Google國際客戶端ELF及兩個配置快照為範圍，接續原局部207資料，補完宣告的48個selected SkillID、21種cap與6種機率門檻。新23個case/profile及3次完整保存結果CP均到原生終局；原18＋1CP只引用，沒有重跑。**本族已通過真正獨立12criteria完整選定域審核，接受派生底帳為3／125；正式底帳與查詢pin由根代理一起提升，整體C與A–H仍未過。** 來源模型見[spec](prototype207-completion-spec005.public.json)、[結果矩陣](prototype207-completion-matrix004.public.json)、[完整來源補索引](prototype207-completion-static002.public.json)及[預註冊](prototype207-completion-prereg001.public.json)。

這裡的「原卡原技能正常抽牌／入場」仍是人工對局輸入，沒有實服、持有或合法裝備認定。所有原Skills_N保留；沒有手改技能、優先序、active、狀態值、AT／HP或等待時間。

## 48列與參數如何構成範圍

兩份配置的48列attributes及ordered children逐列相同；Condition、ConditionStar、Summon均空。21種cap為1、200、250、300、350、400、450、500、600、800、1000、1200、1250、1300、1400、1500、1600、1750、2000、2500、3000。機率門檻為30、40、50、60、80、100：91–95的cap均350，門檻依次30／40／50／60／80；其餘為100。

全部由`PassiveSkillReduceNormalDamageLimit`同一原生類建構。完整onTrigger及calc沒有按SkillID分支：onTrigger只用param2作比較，calc只用param1作signed min，兩者沒有交叉條件。因此以21種cap的原helper邊界加6種門檻的真caller見證，連同完整來源，逐列建立參數等價鏈；**沒有聲稱48個ID都各自打過一場**，也不把一段複合技能描述中的法術吸收／復活等其他Prototype歸給207。

## 可照做的觸發與演算法

建構時Prototype207、priority0、triggerType2、magic `+14=false`、enable `+20=true`，active `+88=false`。enable20不是isActiveSkill分類，active88才是本次減傷是否生效。

普通攻擊到`duringReceiveNormalDamage`後，先算原32位攻擊和。只有正盾分支會扣盾並在餘量≤0時跳過type2迴圈；沒有正盾時，`0x9dd4c0→0x9dd4d8`直接帶入傷害，本段沒有統一的incoming>0門檻。正值NoPassive在type2被動迴圈之前阻擋。迴圈按原有技能向量順序處理207：

```text
onTrigger(attacker):
    target_list = [目前owner]
    source = attacker
    active88 = false
    if attacker.ignore_reducer_byte22: return
    if params不足2個: return       # selected48均有2參數，此支不補虛構測例
    roll = 原Replay tape的下一個signed8值
    if roll > param2: return
    if not 原checkSkillCondition(): return
    active88 = true

caller立即呼exec（即使active=false也可能進exec）
if active88:
    incoming = signed32_min(incoming, param1)
    交給下一個reducer
```

`calcDamage`是比較及CSEL，沒有float、減法溢位或負數clamp；helper接到INT_MIN仍可回INT_MIN，並不表示普通負傷會照此扣血。本批真caller均為正值；無正盾時的零／負incoming真caller沒有動態執行，也不能由上述正盾分支宣告不可達。負值／零helper僅驗calc數值，不外推整條接收與HP更新。

原`BattleLogic.getRandomValue(int,int)`只是8B尾呼，直接取Replay signed8 tape；傳入100／1沒有再做夾限。因此這裡寫**signed roll≤param2**，不把配置描述的百分比外推成已驗server均勻分布。測試提供的原tape在1–100：即使param2=100也實讀一個byte。範圍外任意byte的行為仍由相同比較決定，沒有主機修正亂數。

只要有一個reducer生效，就排入type0 CardDamageTemp、during回-1，稍後經`0x9d789c`呼normal receiver；即使傷害低於cap而數值不變也是遞延。未生效走同步`0x9dd588`。同步返回小於1時，原doAttackCard不發受擊callback；減傷後的請求、raw HP欄更新、receiver回傳值與callback參數必須分開；raw事件名`actual`是回傳觀測，不是一條通用HP前後差公式。

## 真caller與反例

|來源／條件|真正結果|驗的範圍|
|---|---|---|
|原30／31兩格|30生效422→350；31失敗且不calc、422同步|引用舊局部批，不重跑|
|新40／41、50／51、60／61、80／81|門檻相等生效，門檻＋1不生效；成功才呼Condition|8個cache真caller格|
|新param2=100、roll100、cap200|422→200|實讀RNG，非略過機率|
|同priority `[91,4185]`|422→350→1|兩個不同skill實例，依原序各讀RNG|
|反序 `[4185,91]`|422→1→1|最終值相同，仍核中間輸入／身份／先後|
|原王異7 Lv70★5正常抽牌|95的422→350|原四技能保留，沒有只掛一個測試技能|
|原趙雲13 Lv70★1正常抽牌|1671的422→422仍遞延|生效不等於必然減數值|
|原王平79 Lv70★5正常抽牌|3275的422→400|其餘65／84原技能未刪改|
|原2664真正出場→setShield1500|1493首擊盾剩7，無207／normal receiver／callback；次擊1493−7→1486→207 cap200|真正entry LR9d7500、setter LR9f36e0，未直接寫盾值|

同priority排序的這些實例使用原生小向量路徑；既有sort來源與兩個反序真caller支持宣告範圍，不聲稱任意大向量／任意擴充技能都有同一穩定排序。舊207→206的422→350→245、真334在RNG前跳過、API正值NoPassive阻擋、magic／divine不走207而後續物理走207，全部仍屬舊epoch來源。NoPassive零值／remove與NoMagic的共同前置判讀沿已審206完整caller來源，沒有冒稱本批新增了完整狀態producer或80整族規格。

## 再入場與真正100複製

趙雲13第一個真命中後，在step57顯式呼原dieCard／reviveCard回手，並非自然致死。原Card與207 `skill-6`保留；step90的完整快照已見同一原生實例回到field且state2，step102／122再由實際普通命中觸發同一skill。raw事件的`reentry_pending=true`是當時移到手牌階段的記錄，後續入場及觸發已另核，並非規格仍待驗。

原左慈64的原生100在step31建出新的Card7：來源`down-0／skill-1`與新`card-4／skill-15／up`分開。新207的owner為新卡、enable20真／Summon15假／active88假；step54真正收到物理422，cap到350。step55接收請求350，raw HP由1寫成−349（欄位差−350）；receiver回傳1，`onAttackedCard`的damage參數也為1。**回傳／回呼的1不等於raw HP欄位差**，原始事件均保持原樣。兩版本均見同一關係；不能把CardID同為7當同一實例。

65的兩個真正magic selector要求magic=true，207 ctor明確清magic14，因此selected207無法進這條65複製路徑；以來源不可達證明閉合，不捏造copy65見證。207本身不配置持續buff，onTrigger每次先清active；無需虛構207專屬驅散或把其他類的狀態效期全算進此族。

## 執行、重播與未接受範圍

新23個case/profile＋3次CP為26個新接受終局；舊18＋1CP引用後共45個已保存終局來源，不是45次本批新跑。CP比較完整保存的snapshots、events、birth、lifecycle、skill、damage、strategy及shield結果，不稱整個VM每byte或每PC全狀態相等。新147次原helper涵蓋21種cap的INT_MIN、-1、0、cap−1、cap、cap＋1、INT_MAX；其中7個`(SkillID91,argument)`數值對與舊8helper重疊，只有140個新增數值對，未重標成147個淨新增或147次攻擊。兩批的profile及完整初始化上下文不同，原批不回跑、不回改。

本輪native輸入／oracle一次通過；只有純後處理builder002誤以獨立card_snapshot含native_instance而KeyError，原檔與失敗留存。builder003改從同次完整初始battle_snapshot的up.deck slot0取原生實例再追field，沒有改raw／native／oracle或重VM。一次scratch查詢只按CardID7打印到原down卡，也在scope註記；正式oracle與矩陣都用新birth alias，沒有混同身份。

預算為每loop90秒、2000microsteps、2萬觀測events，整批900秒；loop期限從準備後起算，原生每次呼叫指令上限未放寬。Core前後hash相同。所有失敗與原來源保留，沒有UI／ADB／帳號／Git操作；本批未建立實服勝率、server RNG分布、合法持有或完整A–H門檻。完整selected48已由獨立peer逐條接受；這個族分子不是全遊戲C、實服或所有跨族組合的驗收。

004只更正上述兩項來源／標籤界線，原003包、兩份raw copy事件及所有native結果不改。歷史`prior_partial_epoch_claims`逐結構保留，沒有文字編碼修補；004的pending候選永久保留；005僅記錄獨立完整接受，不重跑任何native。

接受來源：[獨立final005](../prototype207-peer-20261101/independent-complete-selected-final005.public.json)；[接受底帳派生](prototype207-completion-ledger005.public.json)。其他124族（含55／206）與正式schema bindings保持原樣。
