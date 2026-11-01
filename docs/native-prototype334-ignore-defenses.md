> 來源提升說明：本頁只對原包／cache精確四列的完整審核作可讀呈現；不表示重新執行native或新實服觀測。[獨立審核](../evidence/native-prototype334-full-selected-review-20261101.json)對原pending010作出的結論，與接受metadata011分期保存。[來源文字archive](../evidence/native-prototype334-sourcearchive-20261101.json)可還原原候選全文、錯type10敘述及兩個oracle／prereg時期。所有JSON內`outputs/...`來源locator均為歷史本機位置／同hash映射，不保證新clone具有凍結ELF或完整native大trace；缺原資產時不能據此聲稱已重新驗原碼或重跑對局。

# Prototype334：物理忽略旗標的完整選定族接受版

日期：2026-11-01。這是 **accepted_full_scope／完整選定族接受版**，依另一位agent的c58ece3b完整12項語義審核接受指定兩版各4列。作者僅反映該獨立結論，沒有自行補判，也沒有重跑VM、帳號、ADB或Git。原候選010與原native／失敗／posthoc時期均保留；本頁僅為接受後的可攜說明，指定當批immutable-v8為8／125，其餘117族及全遊戲C／A–H仍未完成。完整矩陣見[saved-case-matrix010](../evidence/native-prototype334-saved-case-matrix-20261101.json)，失敗與先驗時期見[source-run-epochs010](../evidence/native-prototype334-source-epochs-20261101.json)。

## 版本、原始四列與縮約

只適用Google 0.43.3的原包manifest `dabf62ab…`、當次cache `ab00122a…`，以及凍結ELF `31ee9c66…`。每版精確選定ID為 **725、757、2826、2929**。兩版四列全部原attributes及有序children保留於[原始來源](../evidence/native-prototype334-selected-source-20261101.json)，參數、Condition、ConditionStar、Summon均空；不補零參數、不藉空名稱／描述推noop。

原Card有型別引用每版22筆。2929確由Card558、559、560、561各自Skills_1至Skills_5引用，共4張卡的20個星級群組；human001稱無directref是錯句，metadata002已單獨更正，原件仍在。757所在Card514的分身文字不能將同卡755／65、756／64的功能灌入334。Card65的2826與無劍2894–2898／40也分責任：334不加AT。

四ID都走同一factory334分支及建構器。這個建構器在factory晚綁config之前寫owner，沒有讀SkillID、參數或條件的分支，因此四列是同一有源效果類，無需把四個空參數ID各跑所有交互來作等值縮約。新保存對局直接觀察到725及2826的config-bound factory／constructor；757、2929由這個精確來源等值縮約涵蓋，**不是聲稱各自又跑過一場**。不繼承第三版或其他Prototype。

## 效果何時成立、寫到誰

原factory `0xa3acb4`選中 `PassiveSkillAttackIgnoreShield`；原建構器 `0xa03068/128B` 對有效owner做：

```text
owner.byte[0x21] = 1
owner.byte[0x22] = 1
```

`0xa030dc`的0x0101、`0xa030e0`的little-endian半字寫入是兩個uint8的1，沒有f32、傷害取整或機率。這在config／參數／ConditionStar綁定前，也在出場／普通行動前成立。技能本身priority0、counter99999、magic=false、trigger_type0；counter不是效果強度或消耗。繼承的 `PassiveSkill::exec 0x9f94e4/12B`仍把skill+89設1，不是字面空體，也不是能力開始的地方。共同onTrigger可作一般簿記，不能把「不靠exec生效」改寫為所有callback永不存在。

唯一寫入目標是constructor傳入owner，沒有選卡、敵我抽樣、額外傷害或新傷害queue。Proto95也會寫同兩個byte，因此flags1本身不能唯一歸因334；本批以精確factoryID／技能instance／owner鏈追蹤。Card+21與Skill+21的ConditionStar是不同型別物件，不能混讀。

## 四個真正接收端與順序

| 原接收端 | 讀哪個attacker byte | 非零時的作用 |
| --- | --- | --- |
| 203 onTrigger `0x9f9f24` | +21 | enable88清0，跳過此次203的chance／Condition成功分支 |
| 200 onTrigger `0x9f998c` | +22 | 不啟用比例物理減量 |
| 206 onTrigger `0x9faec4` | +22 | 不啟用固定物理減量 |
| 207 onTrigger `0x9fb284` | +22 | 不啟用物理單次傷害上限 |

它們可能已進入onTrigger並完成前置簿記；enable=false才使後續calc不執行，並非整個函式未被呼叫。+21／22的拒絕在這幾條chance與Condition之前，會改變其局部RNG耗用；不能宣稱全場後續tape位置不變。200的同型早退由完整來源縮約，206／207已有舊真正caller差分，不為湊數重跑整個200族。

本批203控制與忽略各在兩版完整跑到終局。首個指定down220→up220／Skill51 onTrigger：無334時flags00、局部讀1byte、enable=true；只換synthetic Rune725後flags11、局部讀0byte、enable=false。原所有技能保留、同tape1長256；這是裝備slot人工fixture，**不代表玩家可合法裝備725**。

`duringReceiveNormalDamage 0x9dd454`先處理receiver的+a8盾量，該段不讀忽略byte，再進type2防禦。真2664／80由原入場LR `0x9d7500`施放，原setShield LR `0x9f36e0`寫1500：原Card4攻擊1493先令盾1500→7，回傳0，沒有type2／normal receiver／一般受擊傷害callback；第二擊1493先扣剩盾7，再讓206onTrigger出現但enable=false且無calc，原receiver及callback均為1486。兩版同數值與原caller。盾早退仍可有特殊type3的204／208等流程，不能說所有callback都消失。

故本族的「忽略」限定上述物理閃避／減量分支，**不是穿透所有盾、法術免疫、護衛、反傷、控制或保證正傷**。334不改AT／HP，也不把普通傷害另造為真傷。舊物理批原Rune725對206／207的332→332，控制227／200，仍是舊8個case/profile觀測，未加入本批新增終局計數。

## 持續、到期、控制、死亡與重建

334沒有duration、次數、強度或chance參數。再次constructor只是重寫1，不作加算／倍乘。已列完整resetAttribute、phase2暫時AT清理、共同PassiveSkill D2及本class D0沒有反寫owner+21／22；本族沒有自行撤回trait的到期路徑。這是明列來源路徑結論，不是對任意第三方記憶體寫入或所有未選producer的全域不變量。

舊C40真Card65有30個40入口直接讀flags11；NoPassive8正值gate兩次仍11；四個reset返回仍11，**四次都是初始化／step=None，不是新死亡重入場實驗**。死亡／復活／移除狀態是否撤回則由本族不回寫及所列共同原函式作有源縮約，沒有把未hook的334 D0稱為動態執行成功。NoPassive可擋owner自己的40等普通被動，不等同清掉已寫byte；NoAttack／Stun仍可阻止整次普通攻擊。

65的真正magic selector排除magic=false的334，不捏65複製正例。100是新模板／新owner／新技能，不複製舊Card的rawflags；本次實際100 `[100,1,1]` **缺p4**的分支保Ins、清Rune、保Skin，其他p4路徑不外推，也不宣稱完整Card14繼承。

兩版保存100正反：以原65為donor，新65有fresh2826／新owner／flags11；以只有Rune725來源334的原Card4為donor，新4的Rune0、無334也無95、flags00。新child與donor及caster三個Card identity不同，技能identity亦不沿用；數值保持原native結果，沒有手寫HP／旗標或補上2886初始技能。

## 真100來源、原失敗及004錯句

原Card64★1初始群組確含2868／100／Summon1及2869／346 `[100,2886]`，2886不是初始成員。此次preplaced extra沒有觀察到期待的2868施放；真正保存到的100是 **原2869建立2886**，owner state3、counter19999、LR `0xa05698`。不是星級映射錯誤，也不是marker漏掉。

正確原碼鏈為346 ctor寫trigger9；`receiveDamage`在原HP正、扣後致死且NoPassive8未正時觸發type9；非type2被動先排queue，原dieCard使owner state3；後續queue dispatcher施放346，346取原param2建立2886並用原虛擬exec呼叫100。該完整鏈見[lethal9原函式來源](../evidence/native-prototype334-lethal9-source-20261101.json)。保存raw直接hook的是100 LR／state3／counter及child334，不冒稱原raw逐PC觀察了整條queue。

原execution003的packaged第四格已完整到native end且先存raw，但oracle硬篩2868而StopIteration；原failure、錯prereg、錯oracle保留。這份完整raw後來只能作**posthoc來源／出生驗證**，不改成原先驗成功，不重跑求乾淨結果。作者diagnosis004又曾將346寫為onDied type10，這也不正確：原onDied自己的10分支不是346的9；004原件保留，005／007才以完整lethal9→queue來源更正。

後繼先驗在新native執行前以固定manifest有效初始群組找到2869，再沿typed param2取得2886；要求保留2868／2869且2886不在初始向量，實際入口核LR／state／counter。沒有直接exec或人工塞2886。原case內historical actual100_skill=2868留作錯宣告，由明示route metadata取代；未假稱該舊欄本來正確。

## 本批12個終局如何計數

| 時期 | 原生終局 | 接受方式 |
| --- | --- | --- |
| 原execution003 | packaged前三main＋其203ignore CP＝4 | 原先驗成功 |
| 原execution003第四main | packaged正例＝1 | 原oracle失敗，完整raw另posthoc源／出生通過；不回標 |
| continuation007 Root實跑 | packaged原第五main＋cache五main＋cache CP＝7 | 更正來源的新先驗成功 |
| 合計 | **10個main＋2個完整配置CP＝12** | **9 main先驗成功、1 main原失敗／posthoc、2 CP** |

兩個CP在配置checkpoint還原後完整result逐值全等，包含initialization、trace、events、terminal及registered oracle；不是只比winner或最後HP。原已通packaged三格／CP與完整failed positive均未重跑。所有inputs／卡位／tape／策略／原技能保持凍結；最多3000步／50000events，case/pair在cold config之後、prepare之前起absolute180秒，含初始化、序列化、oracle和CP。內層native呼叫不是可被時計即時搶占；原八表loader100m、其他default2m上限未更改。

17項continuation介面／source pure測試有獨立readiness審，這些不加成17場native。準備期舊filename locator錯、flags import漏失、metadata relative_to錯與QA note錯都留原source／log；不歸為遊戲機制故障。本候選僅再核保存result與schema／hash，未啟新VM或讀實機。

## 12項完整審核的候選責任與界線

機器[spec011](../models/prototype334-readable-spec-0433-v1.json)逐列保留版本全集、建構、觸發、條件、目標、參數／數值、生命週期、bypass、RNG、分支差分和完整對局／CP；12項均綁定c58ece3b的獨立原assessment／remaining空陣列。**full_spec_accepted=true、此族增量+1**，限定原包／cache各4列，不等於全遊戲C／A–H或其他族已通。9個main先驗成功、1個原失敗的posthoc及2 CP分類完全不改。

具體未宣稱：第三版／未選params或條件；所有其他傷害機制；334 D0動態施放；任意第三方raw-memory變更；100所有p4或完整Card14複製；原2868在preplaced場景曾觸發；真玩家裝備合法性、實服／server／Cocos／全遊戲A–H。這些不是以空效果填掉的規格缺口。若獨立審者找到精確選定族仍有源未閉合的必要分支，應列出具體缺口；不以全遊戲交互笛卡兒積作臨時新增驗收條件。
