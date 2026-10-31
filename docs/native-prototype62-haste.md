# 神速62：完整選定族規格

2026-11-01。原包45／快取46個選定SkillID的完整12項語義與接受metadata均通過獨立審核；[正式規格](../models/prototype62-readable-spec-0433-v1.json)、[完整審核](../evidence/native-prototype62-full-selected-review-20261101.json)及[接受delta](../evidence/native-prototype62-accepted-delta-review-20261101.json)分開保存。

下方完整保留作者接受003文件及其更早候選文字的時期；其中outputs路徑是本機凍結證據索引。未以「附身」猜另一技能，也不將原生API與實服等價混用。

<details>
<summary>接受003原文（完整bytes保留）</summary>

# 神速／加速62族：完整選定45／46列已獨立接受

本次只根據獨立[full-selected peer](../../prototype62-peer-20261101/independent-full-selected002.public.json)將62接受metadata由候選轉為完整選定域接受；使用root明示不可變v5（cf4f9a3b…1c4f）為基底，其他124族／schema／scope原樣。這份ignored接受候選為6／125，沒有修改正式current／查詢／中央文件或新增原生執行。

原包45列、快取46列的完整參數與來源均保留；6303只有快取是62，原包仍為60。完整接受只限兩固定manifest／ELF及原選定定義，不外推第三版本、玩家養成／裝備合法性、server、有效Skin向量或全C／A–H；「附身」仍Unknown。

獨立peer實核24主案例＋2整結果CP、132個62窗口、34等待回寫／98早退、96原始技能向量及真caller／D0；6項saved純測試另通。原16API／16CP／4終局與本批來源、失敗、prereg時期不變。721再入場hand已空不算第二次正值加速，70／75／85及4／5／9的來源縮約沒有改成逐字面新執行。

100只接受來源模板經原生重建、產生新owner與新skill及普通／Summon分流；不是整Card14欄逐值繼承。下方候選002衍生全文只收窄這一句100措辭，其餘文字完整保留；pending／full=false等只屬當時候選截點。002原件與所有native raw完整保留，不回標舊時期。

<details>
<summary>候選002歷史全文（僅100句收窄，不是原bytes複本）</summary>

# 神速／加速62族：原包45列、快取46列完整選定域候選

本版接續source-first001，新增兩版24個完整原生主案例與2次config-CP；所有原始輸入、起跑前worker／prereg、保存結果及失敗檢查器分開保留。**尚待獨立12條完整語義接受，full=false，不改正式族分子。** 本批沒有ADB／UI／帳號／Git操作或共用核心改動。

## 身分、原始列與版本

神速是Skill2201／Prototype62／`ActiveSkillCdReduce`，原`[100,3,1]`、Summon1；不是整族的唯一名字。兩個固定manifest各有45／46列，索引聯集46；raw attrs、字串ID／Prototype、有序children及來源節點原樣保留。6302由原包`[100,3,1]`改成快取`[100,2,0]`；6303原包是60，快取才是62的`[100,2,1]`。沒有裁成交集或外推原包含6303。

全部Condition／ConditionStar空，每版16列Summon1；p1={50,55,70,75,85,100,101,202}，p2={0,1,2,3,4,5,9,20}，p3={0,1}。原Card各星、Skin、Inscription／Rune引用有typed底帳；721無已知直接Card／Skin來源不等於unused。本次原slot承載721明示為機制人工輸入，不推玩家可裝／持有。

## 完整算法

原constructor設Prototype62、priority0、counter99999、magic=true；原factory再綁配置與Summon旗標。沒有用host建假Skill或手填current iterator。

exec先要求config、owner及三參數。p1≤100先取一byte原RNG，`r<=p1`才繼續；100或空hand仍會耗byte。101–199要求counter嚴格`>p1-100`，不擲RNG。200–299在counter>99998時先只減一次99998並回寫，再要求嚴格`>p1-200`。因此202的初值99999先變1，不是首入口必成功，也不是202%命中率。

選到非null hand對象後，**成功的空Condition helper**才將counter清0；無對象先返回。p1=101在counter1不做事、counter2可做事；202在正規化後2不做事、3可做事。原完整行動結束會在`0x9dbd2c`內聯ADDW增加counter；不能錯要求每次都呼獨立`execSkillCD`方法，也不直接把counter數翻成固定UI回合。

p3=0用目前hand順序選第一個嚴格最小wait；p3=1選第一個嚴格最大wait。fastest初值99999、slowest初值-1，保留這個哨兵邊界，不簡化成對任意畸形值皆通用的min／max。選卡本身不擲RNG。原碼另有其他p3的random路徑及p1≥300 sticky路徑，但45／46列均不可達，不為本族捏這些參數。

成功後讀原p2，NEG W1產生`-p2`，原`changePrepareTurns`做signed32 ADDW再把負結果清0，沒有f32計算。wait≤0即呼`specialSummonCard`；field deque size已5時不放置，wait不回滾。p2=0仍有原helper／條件／RNG流程；若當時wait0照樣會嘗試入場，不把這種列當整族noop。

這是立即扣等待與可能移動同一張hand卡，不是安裝有獨立期限的加速buff。普通主動caller的LR為0x9dbf90，略過Summon；正常入場把Summon62排queue，完整loop在LR0x9d7500執行。原standalone helper LR0x9d83dc僅是另一路，不冒作本批實測入口。

## 新的具體數值與呼叫見證

全部26次原生終局使用固定原配置、完整原技能向量與明示native tape；沒有直接呼62.exec來替代真正配置caller。18個主案例初始化後不介入；另外6個只在宣告窗口用原NoMagic或die／revive API。原slot／extra-card與Lv70都是人工機制條件，沒有據此驗收真實玩家養成／裝備合法性。

| 案例（每版各一） | native microsteps（兩版同值） | 有源結果 |
| --- | ---: | --- |
| 普通39／1252，tape55 | 207 | 邊界成功，fastest扣1 |
| 同條件tape56 | 194 | 機率失敗，不改等待 |
| 入場154／3359，tape50 | 190 | 邊界成功，slowest扣1 |
| 同條件tape51 | 185 | 機率失敗，不改等待 |
| 721／101與同實例死復 | 257 | 99999→0；counter1跳過、2成功；原死復重設99999後自然再入場 |
| NPC667／1330／202 | 191 | 初99999→1跳過；2跳過；3成功，wait2加-20→0並特殊入場 |
| 廖化55／2629 | 197 | 真降臨caller以delta0呼helper，wait3維持3、counter清0，仍耗p100一byte |
| 普通39正值NoMagic4 | 251 | 真magic gate看到正值而略62；原tick清除後恢復施放 |
| 154 placement後NoMagic4 | 219 | state2／queue前裝原狀態；LR0x9d7500在正值仍執行62 |
| 真65新增temp2284 | 411 | owner=施放104，counter19999；有hand時扣2並清0，隨後原D0刪除 |
| 真100重建4＋2284 | 155 | 新up owner／新62，後續普通caller對自己的hand加速 |
| 真100重建154／3359 | 78 | 保留Summon1但走WithoutSummon路由；此新skill沒有62.exec |

721首個slowest目標Card2 wait4→3；counter1時hand `[2,3]`不變；counter2時選wait2的Card58，2→1。原dieCard／reviveCard在已完成action後介入，仍是同Card／Skill alias；其後再入場的hand已空，原62仍走普通caller但**沒有等待回寫，counter保持99999**。不能把這筆說成第二次有目標加速；重入場身份／reset及空hand早退各有實測，後續有對象的數值流程由同一完整handler與先前非空case結合判讀。

202首三次counter為99999、2、3：第一筆在原方法內正規化成1，第三筆對Card2 wait2做delta-20→0。這些預期在起跑前以獨立具體數字表登錄，沒有從結果反填成首發必成功。

## 共有閘、到期、複製與持續身分

普通magic62受共有正值NoMagic4／15及外層Stun5、stealth等caller閘；entry queue不重做該普通caller過濾。62自己沒有詢問friendly hand對象的豪氣240或其他受擊閘；它不是傷害／異常落地API。C55已接受的相同共有函式／控制窗口可重用，不為每個magic族重建全部笛卡兒積。

新NoMagic普通格在microstep3用原API裝type4/value1，step4真62 magic gate見正值而略過；step18原狀態已清，1255實際wait3→2。新entry格在step22 source已state2、62 pending時裝狀態；step23 source仍NoMagic4=1而3359把wait3→2。value1不是保證持續一回合；原tick自有刪除流程，不把「正值存在那一窗被擋」誤改成整場0exec。

65普通magic selector可以選本族非Summon、空Condition列；Condition-only selector無法選本族全空Condition，Summon62亦不在普通selector候選。真104★4／480對原4＋2284新建temp62，原持久向量沒有加入62；每版16個temp generation皆由原deleting destructor刪除。前三個temp有hand，counter19999→0；後13個hand已空，counter保19999但仍照原路刪除。這不是永久追加技能。

100依來源模板走原生重建，產生新owner與新skill。普通2284在新up owner後續LR0x9dbf90改自己的hand；Summon3359的新實例走`onGotoFieldWithoutSummonSkill`，不補發入場62，普通caller也略Summon。不能把新模板重建當成原技能物件搬移或一律重觸降臨。

## 來源縮約與尚未自我升格

45／46列沒有SkillID值分支，全部走同一完整exec；p1三個selected控制域（≤100、101、202）、p3兩selector、p2整數減量與clamp皆已逐源說明。舊100／55fail、2／3成功、平手、空hand、滿場與ready batch繼續使用原16API＋16CP、2自動＋2CP，不重跑。新50／55端點、101／202、0／1／20、真正caller與life/copy補閉合。70／75／85是同一`r<=p1`比較的原字面，4／5／9是同一NEG W／ADDW／clamp的字面，保留來源等價縮約理由；未另宣稱這些每個字面都新增一場原生戰鬥。

6302／6303的原始版差、全引用與本版所有param仍保留。新Skin runtime輸入向量、第三manifest、合法取得／養成／持有、server及全遊戲C／A–H不是本族接受的自動結果。完整12條仍交獨立peer裁定，不能只因46列或24case計數自升full。

## 保存失敗與時期

source-first001與其manifest永久維持當時0VM／無worker狀態；execution001另有真正起跑前worker與ready prereg。原100設計目標39／254於起跑前分別改4＋2284／154，理由與完整來源已在新prereg明示，沒有實跑舊設計再改成成功。

第一個freezer猜錯不存在的`native_sources.py`，未寫prereg也未啟VM；改固定實際三個executor／catalog檔。第一個saved checker001有語法誤用未讀raw；002通過22格，但錯把後續emptyhand的65temp也全部要求counter0，與既有空hand早退規格矛盾。003只修這個blanket oracle，24格全通；原001／002與失敗receipt保存，worker、prereg、native raw和兩CP都未改、未重跑。

兩CP位於八表載入後／初始化前，以65案例各重播一次，完整保存result／trace／events逐結構相等；不是mid-queue CP、全VM每byte或實服一致。

「附身」仍是Unknown：104份原XML／去色碼搜尋與舊原符號查詢沒有精確alias；7005「附命」、100化身、65技能複製、64屬性複製、10離間都不自行替代。此未知不阻止62建模，也不假稱整個遊戲沒有該機制。正式9個native_confirmed子條款、29Unknown及其查詢來源均未改。

</details>

</details>
