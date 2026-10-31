# C206格擋：selected11完整原生可讀規格，已通獨立審核

獨立peer已接受固定selected11與12criteria；以正式C55底帳作base另建接受版，兩族合計2／125，未將全遊戲C或A–H門檻升格。固定兩manifest、同一ELF的11個206定義，6組param1／param2；Condition、ConditionStar、Summon全空，param2全部100。兩版字面節點全等。11列不是11個各自不同算法：2080–84與514–518逐對同參數、同factory類且方法無SkillID分支，獨立完整審查已據此接受參數等價，不能假說每ID都新跑過。

## 可重現的算法與觸發

206是非魔法被動、priority200、triggerType2。普通命中進duringReceiveNormalDamage，先處理盾，再看正值NoPassive8；源前方Dodge等命中規則另有來源，不用名稱代替。206重建目前owner目標、保存攻擊者，先清active88；攻擊者+22 ignore在RNG之前返回。選定兩參數存在，原roll≤100後呼空Condition，才把active設true。即使p2=100也讀原tape。Type2的exec即時執行，inactive也可以進exec；caller隨後讀active成立才算減傷。

真正calc為`x=int32_wrap(incoming-param1); result=x>=0?x:0`。SUB W後用符號位BIC清負，不是任意精度相減；INT_MIN減105會wrap為2147483543，不能把它寫成總是減小傷害。這是原helper有界極值，未稱合法負攻擊。每個active reducer輸出交下一個；206同priority用穩定原輸入序，207priority0先於206。

至少一個reducer active，就加入type0 CardDamageTemp並返回-1，稍後normal receiver／callback才執行，包含減到0。沒有active時走同步；同步return<1的doAttackCard不呼callback。原接收器的回傳／回呼傷害可能因致死、假死等與請求不同；raw HP欄位變化另記，三者不能互代。206只決定這一步減傷請求。

## 新舊證據與數字分開

新22格＋2CP全通，另1個真盾格＋1CP全通，共23個case/profile＋3CP＝26次接受的新終局；另2個已完成但oracle失敗的重複輸入副本保留、不加此接受數，實際執行到終局共28次。42次原calc helper另列。8個既有206／334／207→206整局只重讀引用，沒有新跑。四個新缺值以真Card4 Lv70 AT1493打出：減210→1283、315→1178、490→1003、1000→493；既有332−105＝227、332−700→0。自然109／136以maxstar4、701以maxstar3保留原技能、正常抽牌／入場；701 raw type3與玩家可用性分開。

NoPassive8正值擋206；值0或原remove後可用，NoMagic4不擋此非魔法接收被動。兩206原輸入序給332→227→0與332→0→0；先前207／206則422→350→245。自然109透過明示原dieCard／reviveCard回手再自主入場，206仍同一skill alias；不是自然致死測試。真Card64原100複製701後，新owner up的206由實際普通命中觸發，初生enable20真、Summon15假、active88假；65兩selector要求magic，對非magic206不可達，未捏造copy65例。

## 真盾分流反例

原2664 entry LR9d7500呼setShield（LR9f36e0）寫1500；不是直接寫+a8。真Card4★5兩擊1493：首擊盾1500→7，during回0，沒有206、normal receiver或受擊callback；次擊先1493−7＝1486，再206減105＝1381，遞延receiver與callback都是1381。盾set方法採當前量／turn比較，清除在原action-end、currentTurn>stored時；本批不宣告80整族、盾相加或永久保留。

## 失敗與界線

run002第一格已原生終局，但oracle從calcReturn讀不存在的caller_va而KeyError；欄實在paired calcEntry，新003只改配對斷言，輸入／observer不變。盾run004則把完全吸收零傷的同步路徑也假設有callback0，錯把兩擊合併；source doAttackCard明確只在return≥1同步callback，005改事件邊界。兩份原failed/raw/prereg全保留，盾新舊實際trace逐結構全等，不回改成成功。早期純SyntaxError與None.get預檢修訂亦另存。

機器spec有12項selected11 closure理由與所有param／來源；runtime_mechanics已獨立接受完整宣告範圍。數值、source、owner、重播都不能由exec次數替代；也不任意加全遊戲交互笛卡兒積。未改核心、技能、priority、等待或raw狀態，沒有UI／ADB／帳號／Git操作。養成、持有、實服與其他族完整性仍不升格。

本接受版只改審核／來源metadata，沒有新VM：新增Magic selector補證以支持65不可達；保留原候選006／handoff007、兩種oracle失敗、原input／trace／CP。正式底帳的其他124entries（含C55正式bindings）與schema逐結構不變。實服、持有、養成與其他族不在此接受範圍。
