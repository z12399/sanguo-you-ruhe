# 新保留關卡：人公將軍與地公將軍

2026-11-01。這批在兩個新Start之前發布規則、兩版完整期待、原UI循環、來源歸屬守門及獨立readiness；**尚未取得這兩關的新producer輸出，不增加逐關／群／G分子**。前一個Story2逐關接受1／972保持，Story1初始化原失敗／事後校準保留。

|固定selector|原XML主卡順序|BP機制|Special|
|---|---|---|---|
|Story3人公將軍／ordinal0|213、280，皆Lv1星1|level3／icon213／城牆1900／AI映射gate7|Dialog20003，無Extra／Victory|
|Story4地公將軍／ordinal0|283、121，皆Lv1星1|level3／icon121／城牆1900／AI映射gate7|Dialog20004，無Extra／Victory|

兩manifest分別固定；[完整期待](../models/story34-heldout-expectations-20261101-v1.json)含13欄、出生候選及原技能，phase0 literal仍null。[獨立來源規則](../src/sanguo/story34_rule.py)只接受這兩ID／兩profile／route0／ordinal0／opaque2，拒其他selector、非精確float32整數域及缺必要來源。缺省零與AI7仍是由訓練得來的待驗證假說，沒有稱為還原server程式。

敵Card／BP／兵法／Special全由XML及固定規則產生；玩家、匿名UID關係／0、opaque、Card3a、時間、commands及實際RNG帶明列外生。反事實改實收敵方機制不改組裝輸入。原native observe／execute與firstTrue循環沿前版原樣，初始化後只在isExtraCardStarted第一次true停，每pass128步是host預算，不為相等phase多走；每case180秒含冷配置、parser、main、整份CP及序列化。原loader100m／其他call2m不放寬；不fakeCocos、不自動重試或換關。

每關最多一main加一整configCP，兩關共4init、0完整native對局。raw先存再判，晚期／torn／缺overlay可保來源比較而初始化Unknown。準備包的16pure及[readiness](../evidence/native-story34-prestart-readiness-20261101.json)不冒實際VM驗收；正式檔是exact發布副本，沒有把原outputs執行時期改稱新formal重跑。完整程式與失敗時期在[sourcearchive](../evidence/native-story34-prestart-source-archive-20261101.json)。

根代理已只讀核Story3當頁3AP、10／10次，context為0／3／0／2；Replay機制仍是舊Story2，Battle非scene，沒有按Start。這再次證明切詳情頁不等新response。Story4的實際quote／剩餘次數／opaque尚未核，不由preid或Story3代填；XML ap3／chance10只是配置提示。

各關必須分別在本manifest完整發布及GitHub全文回讀後，另保存root proof、當頁成本與單次正常Start UTC；本次模型producer輸出未用來fit的聲明，與歷史UI／帳號戰鬥曝光分開，不宣稱全G從未見。source窗口還要敵機制真變、新context、兩個穩定fence及未變base的完整overlay，不能只比context／時間／commands／全hash。沒有rawpacket／原子／ABA或server認證聲稱。

兩新case即使都通，也最多使逐關3／972；472個同語法群尚有明示兵法、Victory、非零裝備及高level等分支，群仍不能自動升格。原Story0／1／2、其f3da／310645期待及舊V3 source保持，未以新結果調它們。沒有真金、金券、分解卡牌或改既有銘文。
