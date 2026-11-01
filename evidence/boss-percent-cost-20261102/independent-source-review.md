# 1100半生命成本：獨立來源窄審

**PASS_SOURCE_ONLY_BOUNDED。** 原作者metadata後繼review002與本審的有界來源判定一致，沒有未解來源矛盾。這只接受選定凍結來源的資料流與限制，不是新native結果、完整族或實服驗收，也沒有證明所有反制皆不可能。

| 問題 | 本審直接讀完整函式後的判定 |
| --- | --- |
| 7024／7025共同gate | P64、P12 constructor都寫magic=1；active判式是Prototype<200。`execBattlePhaseSkill`（9dbe8c）對magic查type4/+128與type15/+180持續值；相同有效gate會一起跳過。NoPassive只在非magic路徑擋active，不能直接只擋P12。+a4與整個phase跳過也不是選定兩技的分離器。 |
| Condition／對面 | 原兩技Condition／ConditionStar／Summon均空；各100原RNG gate仍消耗。P12 params[50,0,1,1,0,0,100]用mode0/count1，原表f16430的首byte0落到正對單卡，空則返回空list、沒有random fallback。P64 params[100,0,99999,0]直接findOpposite，還要求對面總AT較高才複攻。**在相同、穩定對位與持續有效gate下**，移走同一韓當同時丟掉這個C1來源；這不證未建立producer的兩技能間時點干預不可能。 |
| P12到BASE | 9e7c0c–68的原p4=1、p5=0選receiveDamagePercent(50)，不是另一個receiveDivineDamage分支。P12與P64在此皆不呼recipient.checkCanBeMagic。percent（9dd1b8）計F32比例／轉整數，再尾呼BASE9dd05c；沒有走normal／magic的checkCanBeMagic、dodge、+a8 shield與專用減傷／吸收層。 |
| 仍可能走的防護 | percent仍掃type20 calcDamage，BASE仍先查**受擊者本人**+a4，並保留共用致死／本人假死分支。已查P238在percent傳NULL時onTrigger清enabled，正p1的calc只增傷，不能冒稱百分比防護。不能把「略過普通／魔法專用防護」改成「無任何防護」。 |
| 1003／P340 | initSkills（9dac54–74）將owner首參數寫+1c。1003原參數7000；percent在+1c>0時跳過maxHP讀取，直接以該值為基數，沒有min(maxHP,+1c)。7000×50%=3500是限定來源算式，未新量當場+1c。正+1c還令beginReceiveAffliction的0x138精確mask擋3／4／5／8；普通NoMagic4、NoPassive8真producer已讀，不能將這個mask泛化成所有控制。type15真持有producer未閉合。 |
| P61／2053 | 完整exec9ee2ec在選取前先作100% RNG gate，選同邊state2、HP<max的目標後才檢condition。flat分支在每recipient迴圈重新讀**補師自身**getAttack（stored+temporary），算600+8%該值，最後轉整數；不讀韓當AT／AttackBase，也不把p5=10000用作這個flat分支cap。receiveHeal（9dd3a8）另有wound與maxHP限制，沒有實療數量return。選中、及時及實際HP增加不能由來源公式保證。 |
| 自保與外授 | 下游獨立子審直接核21完整ASM及29選定XML：P340／P77潛行／P338假死／P202復活在所查路徑都是owner作用，原card76八個birth槽沒有這四族。復活回hand／deck且reset，不保證直接field D2或保留偷攻。**本批未建立外授原韓當的producer**；不是所有授技、wrapper或裝備外授已被排除。 |

本審驗過114個source-package manifest pin、47個完整保存函式與112MB凍結ASM原行段，以及7024／7025／1003／7013／2053原XML欄位。205項初核有203通過、兩項是本審reader predicate錯誤：漏允許後繼metadata欄、將Card585的Skill引用誤當Card節點且誤讀Skills_N層級；原失敗保留，checks002另以正確欄位／child-vector判式2項通過，其餘203不重跑。子審另有61項、0失敗，未冒成既有source包的156／182／125核數，也未將重疊數相加成涵蓋率。

原review001／README／freeze source嚴格UTF-8、U+FFFD均0，先前損壞警報已撤回。原作者review002只把邊界更名為formal0／14、conditional3／14並加後繼metadata，其他既有解碼值與QA保原。本審也保留自身reader失敗及委派文字曾誤稱P208的筆誤；完整constructor確認潛行為P77，原source包本來正確。

未知仍包括：原韓當外授來源／合法裝備、type15真producer、新隊伍目標與時序、所有中間+1c／+a4／wound／a17／selector動態值、假死完整保護時限、server結果與持續回饋。既存三卡636實療／C1／無D2只作既有觀測背景，不是本審新量。沒有新隊伍或傷害建議，也沒有native授權。C11／125、正式0／14、條件3／14及A–H0／8不升。

只寫本審輸出與downstream子目錄，0 VM／ELF／native／live／帳號／網路／ADB／CU／正式檔／Git操作。有效檢查是checks001＋checks002，原始audit001／002及失敗全保留。
