# Prototype55：修復城牆的完整選定規格

2026-11-01正式提升。凍結ELF及兩份指定配置的18個選定SkillID已完成12項獨立語義審核，本族納入完整可讀規格 **1／125**；全遊戲C門檻及A–H仍為0／8。這是原生指定範圍的接受，不是實服Verified。

累計為80個接受的case／profile紀錄，加5次CP精確重播，共85次原生終局；6項shared helper API另計。下文保留分批研究與反證的脈絡，每批數字不另加成新的覆蓋。未選定p2=1、其他族的完整分支、合法養成及實服仍在範圍外。

正式入口為[機器規格](../models/prototype55-readable-spec-0433-v1.json)、[125族底帳](../models/prototype-readable-acceptance-20261101.json)、[完整選定範圍獨立判定](../evidence/native-prototype55-full-selected-review-20261101.json)及[本次整合收據](../evidence/full-model-prototype55-acceptance-20261101.json)。原始來源、失敗trace、CP與測試runner保留在本機ignored路徑；原ELF不提交。新clone可讀完整語義，不能宣稱已附帶原始VM重播所需的本機證據包。正式spec中的outputs路徑是歷史來源定位，不冒稱Git檔案。

## 重現最小算法與觸發

輸入固定manifest、原ELF、明示Card六欄／牆HP／maxTurn12與各批原預註冊tape：數值002及自然／共同004–007使用300B（[1..100]×3），copy010／012使用128B（[100]×128）。原API將我方牆預傷，不寫CardHP、等待、priority或effect body。所有抽牌、等待、入場、技能、攻擊與判勝均走原core。正常主動55的LR為0x9dbf90；入場55在原execTurn內聯queue呼叫，LR0x9d7500。Observer只讀記錄param、owner、caller、HP前後及共同gate。

到55exec時，先檢config／owner／參數存在，再看當前所屬玩家牆HP≥maxHP就早退，早於condition與名稱效果；否則checkSkillCondition後，這18列p1直接作signed32請求交playerReceiveHeal。負請求不寫；非負先signed32加法再min_signed(maxHP)，無lower clamp。這是牆HP，非CardHP與Card治療reducer。

正常啟動還受外層條件：正值Stun5會跳過卡的主動phase；內層+a4正值只放行77，魔法55另被正值NoMagic4／15擋下。value0物件不擋。NoMagic／Stun在本測試的1000不是1000回合：它們的8-byte exec回true，自己的行動結束階段銷毀物件並將slot歸零，之後55又能正常觸發。

Summon55被安排到原入場佇列後，不會重新走正常active的NoMagic／Stun gate。本次在placement完成而queue未執行的穩定微步，經原receiveAffliction成功加正值4／15／5，再讓原queue繼續，55仍由真正entrycaller治牆。這是明示原API介入的queued-caller測試，不宣稱敵方自然施加時機或實服結果。

## 自然模板，未附加技能

|配置Card|星域／版本|原55|一次請求|來源界線|
|---|---|---|---:|---|
|150 魔*王越|1–5，各原包／快取|3419|99999|raw type3，與玩家普通卡分開；未據此聲稱持有或合法養成|
|169 凌操|1–5，各原包／快取|3743|50000|完整保留各星原技能與death wrappers|
|173 張溫|1–5，各原包／快取|3886–3890|2500／4000／6000／9000／15000|完整保留各星原技能|

每格自然Card為Lv1、兩裝備及skin0；原生初始化後的技能multiset逐項對回該星XML，沒有刪鄰近技能。所有30格在原入場caller各執行一次55，牆從50000依p1增加；原生完整trace到終局。兩版本各自回查，不把外部位址不同的trace說成跨版本逐byte同一物。

## 共同互動的可手算結果

- 4／15正值先阻擋正常55；Stun5在外層先跳過active phase。value0對照通過；原removeAffliction後後續正常55恢復。原NoEffectTick刪除正值物件後也恢復，兩種原因分開記。
- Wound6=100存在時，牆55仍完整請求1040並加1040；NoPassive8正值也不抑制這個主動55。這不是所有治療、抗性或狀態的泛化。
- 2063→2064、缺2000：1040先補，1400只再補960到上限；2064→2063、僅缺50：先補50，後續滿牆早退。原native技能物件順序與每次helper回寫皆保存。
- 自然173★5首次entry治15000後，明示原dieCard移墓／reviveCard回手，再由原等待及入場走第二次15000；原55是同一skill instance。這不是自然致死或所有復活途徑。

## 隱匿與入場同priority的順序反例

+a4已由isStealth及原77定位：2185把param2=180寫入，之後獲得指定當回合攻擊加值並清0；不是猜的回合counter。a4正時普通55可先被跳過，即使77在同一行動稍後解除隱匿，已跳過的55也不會自動補跑，下一次行動才正常治療。

55與77實際都priority0。輸入3743在2185前，entry55於step22先治牆、a4=0，下一微步才由77設180；互換原輸入順序後，77先設180，entry55於step23在a4=180下仍治牆。這是兩個明示新輸入的穩定順序對照，沒有手改priority或效果。

## 保留失敗與更正因果

run004的30自然格與1CP已逐格通過，但第一個NoMagic格反證「1000可持續整場」的錯oracle而使整批fail；其完整raw及failed summary保留。run005同17個剩餘native輸入只改有源expiry檢查並補只讀tick hook；30自然格未重跑。run006最後一格又反證「77先於55」假設，原raw保留；run007重新預註冊雙來源順序，兩格均通。

特別更正：較早對before-draw4／15／5口頭推測「入場清空」不正確。raw立即readback就是{}，原receiveAffliction除type7外要求state2；state0根本未裝上。舊classification一直只說未保留正值、沒有把它計成bypass。成功的positive-entry證據是另立的after-placement API格。

## 實際copy producer的正反邊界（v13）

65的p3=0篩選magic、可複製旗標、空Condition、非65/77、非Summon且active。18個55中11個普通技能可符合技能種類條件，7個入場55被排除；p3=1反而要求非空Condition，所以此分支對這18列全部不可達。這不表示每個55都已有可取得的載體。

真正Card104★4原480對Card4★5＋真銘文2063，兩owner方向皆在原普通caller成功；它新建55並綁施放者、activeTrue/SummonFalse，counter設19999後直接exec（LR9efc68），1040治新owner牆，隨即呼叫原deleting destructor。原持久技能向量未加入新55且指標不變。各次配置分配generation，避免allocator重用位址被誤算成同一實例。

100第一次自然173例反證了「複製新模板會跑降臨」：Card64原2868確實建立新173及新3886，但conjureCard經onNewConjureCard，下一微步execTurn呼叫的是onGotoFieldWithoutSummonSkill。它只處理passive/type8與trigger16，沒有正常onGotoField的activeSummon迴圈。保留的3886是activeTrue/SummonTrue，但沒有被呼叫。舊失敗oracle與完整raw保留，不改成成功。

另以同一真Card64複製Card4＋2063，在原包／快取兩版本都觀察到新owner的普通55（LR9dbf90）於後續行動治牆；不必偽造entry旗標或手動呼叫exec。既有獨立copy回歸仍負責fresh模板的裝備／狀態重置與conjure死亡子域，沒有為此重跑舊矩陣。

本copy增補共7個有逐格斷言的case/profile紀錄，另2次完整CP，共9次接受的原生終局；其中2個65格來自整批failed的run010，僅逐格接受，不把原整批改為通過。run012的5格與2CP整批通過。run011僅為保留的Python語法失敗，未啟VM。新原生自然／共同53格完全未重跑。

## 完整selected範圍及獨立判定

依固定125ledger的selected18定義，本稿已列精確算法、初始化、實際caller、全部選定param數值、sourceowner、共享gate／expiry／reentry、copy正反與重播。候選範圍不等於全遊戲交互笛卡兒積；其他族的抽樣分布、未選p2=1、未來版本及合法養成不假納為已驗，也不以它們虛增本族selected分母。

技術上的最後copy缺口已改成有源正反規格。v13–v15保持候選及0／125，獨立審查隨後對既定selected18域的12項條件全部判Accepted_full_scope，這個新v16才據該判定記為1／125。所有前版、失敗與corebytes保留；沒有ADB／UI／帳號／Git操作或正式data改動。

## v15摘要名詞澄清（未新增VM）

機器規格舊摘要現同步已存在的證據：真正完整loop入場LR是9d7500，9d83dc僅獨立helper靜態入口；173同skill重入場已由原API生命週期例確認；共享狀態名稱已另綁來源。copy snapshot的active原鍵表示+20 enable位，並非isActiveSkill的Prototype<200分類；本族55兩者皆真，但快照所列其他passive技不能因enable真就改稱主動。原raw鍵值、演算法、輸入、case、數值與CP全部未變。

## v16接受依據與界線

獨立收據為`outputs/prototype55-independent-peer-20261101/independent-full-selected015.public.json`（SHA0ae0a9af401da0b912817c6b6e57c7c06c4d3bc1e4359437d8c30bd962cab427）。審核既定18定義、算法及必要共享路由；未以18／18數字代替完整語義審查，也未要求全遊戲無限交互。以真13個新增原函數、7份copy case raw及2CP補證，並沿已獨立審過的自然／共同批。這次接受只涵蓋凍結ELF與兩份指定配置selected18定義；p2=1、其他copy族全分支、合法持有／養成與實服仍不升格。80個接受case/profile＋5次CP共85次原生終局，6項shared helper API另計，所有失敗及pending版本保留；這次記錄接受未新增VM、ADB、UI、帳號或Git操作。
