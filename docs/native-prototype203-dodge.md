# Prototype203：物理閃避完整規格

本次正式接受兩個固定manifest的28／27列，C主指標9／125；原包281／快取283個接受SkillID、聯集284。完整來源、12項語義獨立審核及原始失敗見[接受規格](../models/prototype203-readable-spec-0433-v1.json)、[來源圖](../evidence/native-prototype203-portable-source-graph-20261101.json)及[整合收據](../evidence/full-model-prototype203-query9-integration-20261101.json)。

實際14個原生終點分成11個先驗main通過、1個原1500護盾oracle失敗後用同份raw事後釐清，以及2個整配置CP；不是全部14個先驗成功。來源減支不等於每ID重跑，人工裝備與API介入不當玩家合法性。正式Query9的80項測試、兩版fresh共12問及10答3拒CLI另有獨立保存結果審核；不重跑原生矩陣。

下列正文保留原規格的生成時點與機制口徑。原候選／pending文字、009／011／013派生、首輪1500失敗、後續posthoc及008執行均按原bytes留在[sourcearchive](../evidence/native-prototype203-sourcearchive-20261101.json)。本頁開頭是root正式存放狀態更新，不改寫其歷史事實；未覆蓋的95、93或實服不借本族提升。

---

# Prototype203：物理攻擊閃避的完整 selected 候選

日期：2026-11-01。原009候選已由另一代理完成真正12criteria完整selected族審核，**full=true、僅批准203這一族+1**。本011是接受metadata派生；原009、其pending欄位與原失敗從未回改。凍結原包28列、快取27列，適用Google0.43.3/102與ELF SHA31ee9c…a1e4a。兩版本各自保完整attrs、原有序children及Card／Skin／裝備typed引用，不能因中文名字同為閃避就繼承其它ID／版本。

本族在每次 incoming normal damage 的同步 onTrigger 中決定是否擋下，原exec稍後另在被動queue執行並設skill+89。12-byte exec不是無效果：本次閃避已在前面的+88決策生效。它不計算減傷、浮點倍率或傷害上限。

## 選定資料與參數縮約

每列恰一個param1，Condition／ConditionStar／Summon全部原文空字串。14個值為1、10、15、20、25、30、40、50、60、70、80、90、95、100。完整[原始rows與引用](../evidence/native-prototype203-selected-source-20261101.json)沒有因query或本表改寫。

| SkillID（不是PrototypeID） | p1 | 適用manifest |
| --- | --- | --- |
| 51 | 20 | 原包／快取 |
| 52 | 25 | 原包／快取 |
| 53 | 30 | 原包／快取 |
| 54 | 40 | 原包／快取 |
| 55 | 50 | 原包／快取 |
| 650 | 1 | 原包／快取 |
| 651 | 1 | 原包／快取 |
| 652 | 1 | 原包／快取 |
| 1177 | 95 | 原包／快取 |
| 2689 | 10 | 原包／快取 |
| 2690 | 15 | 原包／快取 |
| 2691 | 20 | 原包／快取 |
| 2692 | 25 | 原包／快取 |
| 2693 | 30 | 原包／快取 |
| 2934 | 100 | 原包／快取 |
| 2451 | 100 | 原包／快取 |
| 2065 | 20 | 原包／快取 |
| 2066 | 25 | 原包／快取 |
| 2067 | 30 | 原包／快取 |
| 2068 | 40 | 原包／快取 |
| 2069 | 50 | 原包／快取 |
| 2261 | 90 | 原包／快取 |
| 3916 | 50 | 原包／快取 |
| 3917 | 60 | 原包／快取 |
| 3918 | 70 | 原包／快取 |
| 3919 | 80 | 原包／快取 |
| 3920 | 100 | 原包／快取 |
| 6300 | 100 | 僅原包；快取為Proto93 |

6300原包的Proto203/p100，快取已改Proto93與七參數；快取不能接受6300為本族。其餘27列的精確定義逐值綁定，而非按Prototype對未選ID推廣。原包39個Card技能引用、1個Skin引用，快取39個Card引用、0個Skin引用；登記裝備只證table membership，不代表玩家持有／合法裝備。本批合成Ins650／2934或Rune51即便能初始化，也沒有提升玩家合法性。

縮約依據是同一factory class、同一無ID分支的onTrigger、每列只有p1進入同一signed比較。不是28次constructor成功或查到handler便算完整。實際新差分選p1=1、20、25、100的等於／大於／聚合分支，其餘常數由完整來源縮約；沒有聲稱28個ID逐個重跑。

## 建構、入口及傷害順序

原PassiveSkillDodge C1 `0x9f9df4` 設priority=-100、counter99999、magic=false、type1，初始enable+88=false、exec+89=false。原execTurn可以自然增加counter，所以首次入參觀察到100000不代表ctor改值。vtable有D2／D0／exec／onTrigger，沒有獨立getRange dispatch，不捏造range參數域。

1. 原 `beginReceiveNormalDamage(0x9dcd08)` 先讀防禦卡raw+a4。其正值分支直接回dodge，不進203；此分支以完整來源界定，沒有把本批稱為新的a4 native案例。
2. 原NoPassive type8的value>0跳過全部type1。原NoMagic type4不在這條精確incoming分流讀取；這是來源層範圍，不是假稱本批另跑NoMagic格。
3. 否則按native技能vector順序遍歷全部type1，並呼真正triggerPassiveSkill。相同priority不允許任意重排；本批實讀52後51，第一個成功也繼續檢下一個，聚合any-enable而不被最後一次失敗覆蓋。
4. 203原onTrigger `0x9f9e7c` 先看**攻擊者**Card+21。非零先清enable88且不消耗本次RNG。95與334均可寫同一Card欄；native334-source001（歷史本機來源 `outputs/prototype334-readable-spec-20261101/native-source001.public.json`；exact text若已收錄見sourcearchive，完整raw需本機留存）已明列兩writer，並非把334的設定獨占化。
5. 否則讀原BattleRandInfo的signed byte r，用signed `r <= p1`。不做+1、除100、f32或四捨五入；p1=100仍消耗一個byte。成功再呼原checkSkillCondition；本selected全部空條件，helper成功將counter置0、enable88=true。比較失敗清enable88。未選的非空條件／helper失敗殘flag不借本族接受。
6. 聚合成功時原begin回W0=-1及dodge_bool=true；本次沒有duringNormalDamage、HP接收／callback，護盾也尚未消耗。成功被動另排queue；不能把queued exec當本次閃避才開始發生。
7. 未閃避／NoPassive路徑由 `0x9dce64 B` 尾呼真正duringNormalDamage。observer006保留begin stack至**匹配同target／attacker／originalLR的during原RET**才記logical begin_return，沒有在tail marker提前假回傳。普通 `doAttackCard` 是新實際caller；原270 splash另一直接caller只作完整來源等價，不稱本批另跑了270。

這個203只在normal入口攔截；magic／divine不是它的incoming類型。傷害量、fixed/cap、防禦與callback的後續公式沿既有206／207／damage來源分層，不由閃避機率推出其它傷害免疫。

## 已保存的六種新差分（兩manifest各一）

| 格 | 第一個真正ordinary incoming窗口 | 來源與人工邊界 |
| --- | --- | --- |
| natural51_roll21_above | 原Card4自帶51/p20，r21失敗；HP3760→3428，原332傷害、dodge=false | 原技能完整保留；真正普通caller |
| minimum650_roll1_equal | 650/p1，r1成功；HP1360不變，-1/true | 明示合成Ins650，非玩家裝備合法性 |
| maximum2934_dodge_before_real_shield | 2934/p100，r100成功；盾302→302、HP5700不變 | 原2664先設1500；較早原技能消耗，原pack先驗1500期待仍FAIL |
| NoPassive8_before_first_incoming | 原receiveAffliction(8,1)在state2後實裝；0次203／0個本地byte，HP1360→1028 | 原API人工status準備，不是自然施加producer |
| same_priority52_success51_failure | native52/p25先r21成功，再51/p20用r25失敗；仍-1/true | 合成Ins52/Rune51；兩byte均實讀；每版一整結果configCP |
| same_instance_die_revive2934 | 原dieCard／reviveCard後同Card及同2934 skill alias，state2→3→1、counter99999；自主重入場後再次r100成功 | 原API介入，不是自然致死／自然復活或新物件 |

新C203實際有**12main＋2整結果CP=14終局**，但其中只有**11main符合各自原預註冊oracle**。原包盾格已完整native end／83trace／35events先保存，隨後1500斷言失敗；從未重跑成乾淨成功。其同份raw只可按007／008更正後source-informed predicate作posthoc。cache同fixture的正盾且前後不變規則則在新run之前凍結。continuation僅執行原未做9main＋2CP，沒有重跑原三格。

原005 observer漏B尾呼、006修補及各pure／readiness時期都保留。continuation另一次host啟動缺SANGUO_NATIVE_LIBRARY在targetmkdir／VM前失敗，Root保存host-preflight010；更正環境沒有改輸入或native效果。原Source004的pending文字、18ends提案、兩次執行的source／worker／prereg均不回標。

## 原1500失敗的精確範圍

step31真正setShield(1500)，step35上109普通1402打下220，使下220HP3400→1998。step43→44，下220原Skill950／Proto15先以1998與p2=50計FCVTZS=999，自己原divine掉999；再p1=120的f32乘法得到1198.800048828125、FCVTZS=1198，低於6000cap。原begin/duringMagic盾優先路徑能解釋上109盾1500→302、HP5700不變。**1198入參沒有本次直接hook**；它是完整原碼、事件順序和差值相符的歸因，不是新觀測值。step44才是第一個2934窗口，盾302前後不變，r100一次，counter置0，回-1/true且無normal receive/callback。

診斷007（歷史本機來源 `outputs/prototype203-readable-spec-20261101/diagnosis007/posthoc-shield-invariant007.public.json`；exact text若已收錄見sourcearchive，完整raw需本機留存）及獨立診斷peer（歷史本機來源 `outputs/prototype203-readiness-peer-20261101/independent-shield-diagnosis007-003.public.json`；exact text若已收錄見sourcearchive，完整raw需本機留存）保原FAIL。後續oracle008（歷史本機來源 `outputs/prototype203-readable-spec-20261101/continuation008/oracle203_008.py`；exact text若已收錄見sourcearchive，完整raw需本機留存）只要求同owner原1500setter先發生，以及focal正盾前後不變，不硬寫302。沒有補跑盾格或修改敵我技能／HP來維持原期待。

## 重用334、生命週期與copy範圍

另重讀既有C334兩版的51 control／334-ignore共4main及2CP：同一incoming control消耗1byte並enable，攻擊者+21非零時0byte且enablefalse。這6個舊終局不算新C20314。原C334 genuine2869/346→2886/100缺p4重建Card4，使新的203/Skill55 owner、skill identity、counter99999、enablefalse皆有保存；只證新出生，沒有宣稱它後來又觸發203，沒有說完整Card14繼承。原source／原失敗及posthoc歸屬沿原批時期保留。

203 magic=false，所以65的magic selector不可選它，沒有安排假copy65。100真正template重建與新owner分別有來源及保存見證；本次counter／enable的運算不依來源skill instance地址。新2934死復格則真的維持同instance，後續自主incoming成功。reset原函數只counter99999，**不保證清enable88**，也沒有本族duration；每次incoming再決定enable。removeOnce／removeAura／removeStrategy／D0/base destructor完整來源用於生命週期界線，沒有冒稱新的動態D0 hook或任意global重入皆驗。

## 完整範圍判定的待審項

[完整matrix](../evidence/native-prototype203-saved-case-matrix-20261101.json)保每格input、原source epoch、terminal、第一incoming的完整events及各結果／raw ref；兩版same-priority的first／second／main整結果逐值相等，含trace、events、interventions、readback和oracle。原32wholefn、盾診斷6wholefn、95／334／共享source合併去重51wholefn，在[source-closure](../evidence/native-prototype203-source-closure-20261101.json)只核已保存hex的長度與SHA；本作者整理沒有重讀ELF，交另一代理核真ELF／dynsym與完整12criteria。

候選要求的是精確28／27列的有源行為閉合，不是全遊戲交互Cartesian。外部server機率分布、任意負／空tape、未選nonemptyconditions／Summon、其它版本／ID、全被動族、帳號持有／模式／裝備合法性、initial非空extra_skill_ids與完整B/G都不由此接受。獨立審核已接受此精確selected族，只有203獲准+1；這份outputs-only接受派生沒有修改其它124族、正式data／query／ledger。

預算沿原prereg：每cold8XML loader100m、一般原call default2m、3000microsteps／50000events、180秒在coldconfig之後開始，包含prepare／原普通step／raw-before-oracle／serialization與整CP，CP不重置外部deadline。這不是OS強制搶占或整case含coldload的180秒承諾。沒有為本候選新開VM／ADB／UI／Git／正式修改。
