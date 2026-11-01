# Story0訓練規則與Story1、2凍結期待

本入口是有源、可反駁的有限規則候選。源自一個Story0 training observation；對兩份固定配置各產生Story1、2期待，沒有因此得到四次實服案例。**sourceprediction／cohort／G仍0**，server生成0／972、0／20不變。

```python
from sanguo.story_pilot_rule import StoryPilotRule
candidate = StoryPilotRule("runtime_cache_20261031")
prediction = candidate.predict(story_id=1, difficulty_index=0, opaque_u16=2)
```

只接受Story0、1、2／Difficulty零基ordinal0／route0與外生opaque2，分原包與cache兩固定manifest。module是原rule001的11014B exactcopy；[完整heldout期待](../models/story-pilot-heldout-expectations-20261101-v1.json)維持原222927B bytes、數值及生成時間。原JSON的ignored source_rule是歷史生成locator，新[binding](../models/story-pilot-rule-0433-v1.json)僅以同bytes／hash明示映射到正式module；predictor不會開啟outputs或執行archive腳本。

XML的direct Card次序、level／star、Difficulty的HP／level／icon、Dialog與有序ExtraCard分域；Extra不扁平化為primary。Card14除UID的13個預測欄位中，exp／bless／lucky／evolve／inscription／rune／skin／locked缺省0、缺兵法四欄0與AI→gate仍是training學得假說，並非已恢復server程式。玩家BP／Card14／兵法、UID關係與0、實際tape／position、DateTime八short、BP60／Card3a均是外生來源，不能拿實收敵方機制欄回填predictor。

Story0另完成root授權原生初始化差分：原bareReplay writer/parser、普通false路徑、tuple(-1,-1,-1)、max80，一個主初始化＋恰1step，再完整configCP重播一次，共2init／各1step。init view0=(0,0,0)不匹配實機；唯一view1=(1,0,1)的全部已解state、7卡39個有序SkillID／Prototype／priority／null槽及raw currentcountry全等。[原結果](../evidence/story-pilot-20261101/native-training-initialization003.json)與[獨立結果peer](../evidence/story-pilot-20261101/independent-native-training-result003-review.json)分開保存；沒有終局或heldout。raw currentcountry是+64，不是完整isSameCountry／Proto500 predicate；技能物件身分、counter、參數、狀態、queue與完整VMstate未驗。legacy blessing1／2的語義是inscription／rune，不混Card14.bless／lucky。

[002真失敗](../evidence/story-pilot-20261101/native-attribution-failure002.json)仍保留：來源漏傳原API要求的identifiers_anonymized=True，在原writer前fail closed。003只補此API歸屬metadata與locator，不改synthetic、不調資料／期待或預算；原始source／prereg／readiness及舊pending文字依[epoch archive](../evidence/story-pilot-20261101/program-sources-original-epochs.json)保留，不回標。Archive是歷史文字，不是portable CLI；機器碼仍由原固定ELF執行，未知import與超預算不產生可用結果。

原wire不保存position、原初始化reset0；本案真實position0才適用，不是resume。Card+3a／BP60／Dialog／八short保留，live64尾端+3c..3f不重建；Dialog UI未由離線模型執行。Story2額外卡光環後phase0仍null，進場前候選不能當有效狀態。原Story1、2有先前UI／升級曝光，不算full G未見域。必須在新heldout Start前發布本rule與完整期待；本文件不授權Start／消費。

Root回圖另報10/10→9/10、AP110→108、XP209117→209339。這些是root提供的UI回報，沒有另做像素或server驗證；AP窗含被動恢復，淨-2不能當扣2，報價3AP與實際debit分開，實扣仍Unknown。未見explicit victory panel或完整terminal錄影，不能補G或勝負驗收。[匿名實收projection archive](../evidence/story-pilot-20261101/observed-initial-inputs.json)只收原公共decoder視圖，不含rawUID、identified媒體、privatefilehash或process地址。

## 保留開戰前的條件初始化算法補充

另以[事前凍結程式與規範](../evidence/native-story-heldout-prestart-algorithm-20261101.json)保存嚴格Story1／2 composer、raw比較器、來源白名單、原init＋1step及整份CP算法；[獨立readiness](../evidence/native-story-heldout-prestart-readiness-20261101.json)先於新Start。原f3da規則／310645 literal期待及Story2有效phase0 null全不動；取得實際玩家／tape等外生後才執行條件算法，不冒事前全部數值預報。

採集前基線已證詳情頁能把context改為1，但Replay敵方combat仍是舊0；因此改time、commands、RNG、UID或整hash都不能當新response，必須另有敵方combat變更及root同場動作關聯。raw不符即保失敗、0native；晚期、torn或缺overlay保raw分域，初始化Unknown，不搜尋便利phase。Replay初始position只接受0／原reset0；Battle當前position可由原init耗到N再全值比，不餵回位置或假設當前0。每實源1main＋1configCP、各恰1step，兩關最多4init，0fullfight；本補充沒有實際Start或增加B／G。

## 後繼實收與原一步算法失敗（2026-11-01）

Story1已正常單次開戰，25項原raw預測全等；但舊init＋1step未達實機初始邊界，原failure不改。依真正普通UIcaller，v3改為原getterfirstTrue循環，第2次exec的10卡48技能與全state／wholeCP相等；只作Story1事後校準。Story2尚未Start，其新v3出版proof必須先於Start。完整來源、兩個時期的native結果與未知見[UI初始化](native-story-ui-initialization.md)；不是改f3da／310645數字或為phase0 null填base。

## 後繼時期：Story2事前算法逐關接受（2026-11-01）

前段尚未Start／完整分子0是該時期狀態；最新[桃園結義接受](native-story2-source-acceptance.md)已完成發布、單Start、採集及獨立完整審核，黑箱逐關現為1／972、0／20；接受群0／25及群推廣0。Story1原一步失敗／事後校準不改，原result provisional false／0由新接受底帳另立判定。模型條件性初始投影與完整G／server來源分開；C7／125、A–H0／8、9原生子條款及29正式Unknown不變。
