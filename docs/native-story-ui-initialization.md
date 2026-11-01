# 一般劇情：額外卡入場前置循環與原固定一步失敗

日期：2026-11-01。適用Google 0.43.3原ELF與已凍結runtime配置。Story1「黃巾作亂」已正常單次Start；Story2「桃園結義」尚未Start。這批推進B的來源及初始化流程子域，**完整逐關／群規則／G與A–H通過分子不增加**。

## 實收來源預測與失敗分開

原f3da規則及310645完整literal期待均在Start前推送並經GitHub全文回讀。Story1實收primary283／Lv1／星1、13欄、enemyBP level2／icon257／HP1700／gate7、四兵法機制欄、Dialog20001、有序Extra257L5S1／283L1S1／283L1S1及空Victory，**25項比較全等**。Extra六欄不帶AT／HP，不冒稱這些是response直接提供的出生值。

[來源獨立peer](../evidence/story1-ui-initialization-20261101/independent-source-review.json)核同場動作關聯、兩個穩定fence與10卡48技能overlay；context在preStart已是1，但舊Replay仍是0的combat，所以只改context／time／commands／RNG／UID／全hash不足以辨認新response。敵方機制確由原規則產生；反事實改實收敵方Card／BP／兵法／Special不改組裝輸入。玩家／身分／tape／時間等仍為明示外生來源，沒有驗證server產生器或網路封包真實性。

原v2固定init＋恰1step的兩個view卻都是(0,0,0)，extra_started=false，未達預註冊(1,0,1)。[原失敗](../evidence/story1-ui-initialization-20261101/original-fixed-step-failure.json)在第二pass之前拒絕，只有1main init／1step、沒有CP，沒有多走步數、換tape或改期待。完整早存model journal留本機；[公開狀態衍生](../evidence/story1-ui-initialization-20261101/original-failed-public-views.json)保兩個完整已解state／metadata，排除private診斷／指標／私有hash。原失敗仍是失敗，不能回標成功。

## 真正caller的初始化邊界

普通onWebBattleStart在原start後、showDialog前呼叫`processStartExtraCard`。它反覆呼叫原execTurn，直到原`isExtraCardStarted`第一次true；原execTurn可先處理Extra／passive／damage／moving等queue並在DrawPhase前返回。因此「恰一步」不是有Extra時普遍成立的初始化邊界。原epoch沒記錄PC／queue，第一步具體走哪條早退／SkillID仍Unknown，不由相同可見state推定沒有工作。

新的[源碼與預註冊archive](../evidence/native-story-original-UI-loop-source-20261101.json)保存原函式完整bytes、typed calls與有界adapter。它只鏡射原BattleLogic內圈，省略Sprite刷新與Dialog UI，不建假Cocos物件。**唯一loop停止條件是原getter firstTrue**；每步raw view／metadata及旗標先存，再檢查。firstTrue一成立立即停，之後才檢tuple與完整場面，不能為了匹配再多走一步或搜尋phase。每pass最多128原execTurn只是host安全預算；每case180秒含冷配置、parser、main、whole-configCP、各步journal及最後序列化。原call指令預算、unknown import、raw-first與來源守門不放寬。

## Story1只作事後校準

同一份saved輸入的新v3 main與完整configCP各在第2次原execTurn firstTrue；flags依序false／false／true，停點為(1,0,1)。[完整結果](../evidence/story1-ui-initialization-20261101/posthoc-original-UI-loop-result.json)的全部已解state、10卡48有序技能槽／null與rawcurrentcountry均等實機，兩整run objects、925B衍生body及完整readbacks一致。[獨立結果peer](../evidence/story1-ui-initialization-20261101/independent-posthoc-result-review.json)另核，不用readiness代替實際結果。

v3硬標`posthoc_calibration_after_fixed_step_failure`、v3未先於Story1 Start、B/G增量0。原25項raw來源是事前預測吻合，初始化流程則已因這個實收案例修訂，兩者不混為完整保留成功。原f3da／310645與Story2光環後phase0 null不改；條件算法在取得外生player／tape後執行，不冒事前全部數值預報。

Story2只有在本v3程式／預註冊／獨立peer正式推送、GitHub完整bytes回讀後才能新Start；其proof必須綁此exactmanifest、40hex commit及publicationUTC<StartUTC。缺證、晚期／torn／非初始視圖仍保raw而初始化Unknown，不填值或搜索便利場面。

## 帳號與成本觀測

Story1剩餘次數10→9，報價仍3AP；UI體力108→108與XP209339→209681分別是淨值和觀測，不等於AP0或獎勵公式。前UI計時0可能是舊cache，長對話窗也允許恢復，實際扣費Unknown。初始採集之後才在UI3按Auto結束現有戰鬥，見[回圖窗口](../evidence/story1-ui-initialization-20261101/return-cost-window.json)；沒有完整terminal／explicit勝利面板驗收，不升G。未分解卡牌、未改既有銘文、未真金購買。

公開archive的原local locator與pending文字維持來源時期；外部ELF、大trace／checkpoint、私有journal和識別媒體仍留本機，不能冒稱新clone自帶。另見[整合收據](../evidence/full-model-Story1-UI-initialization-integration-20261101.json)。

## 後繼時期：Story2事前算法逐關接受（2026-11-01）

前段尚未Start／完整分子0是該時期狀態；最新[桃園結義接受](native-story2-source-acceptance.md)已完成發布、單Start、採集及獨立完整審核，黑箱逐關現為1／972、0／20；接受群0／25及群推廣0。Story1原一步失敗／事後校準不改，原result provisional false／0由新接受底帳另立判定。模型條件性初始投影與完整G／server來源分開；C7／125、A–H0／8、9原生子條款及29正式Unknown不變。
