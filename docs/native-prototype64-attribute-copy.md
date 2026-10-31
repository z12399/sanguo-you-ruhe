# C64屬性覆寫：完整選定52／54域接受版007

這次接續原52個包內／54個快取候選定義，不重跑原40個API格、40次API checkpoint及6個自然終局。新來源有5個完整case/profile、2次完整保存結果CP。它已通過真正獨立12條完整選定域審核，本族可增加一個族分子；不是實服Verified，也不把所有獨立技能的交互笛卡兒積當成本族範圍。

## 演算法

原magic64技能依正常主動或Summon降臨路徑入exec。先檢配置／owner／參數，再做p1：50／100耗一次原tape（100也耗）；101–105檢counter嚴格大於p1−100且不做本地機率讀取。成功機率後才按p4找目標：0原生position對位，1敵方篩選最高，2隊友篩選最高並排自身，3敵方最高再判可改值。p2=0以AT選，p2=1／2以HP選；最大值同分保留field deque先遇者。沒有目標或兩項均不可改就返回，不重設counter。至少一項可改後才檢原Condition；通過才設counter0並先改AT再改HP。

AT寫入`min(target.currentAT, int32(own.AttackBase×p3))`，原setter最小0；它只覆寫永久AT，自己暫時AT另加且保留。HP寫入`min(target.currentHP, int32(own.HPBase×p3))`，setter最小1；只在新值較高時升MaxHP，降低currentHP不降MaxHP。Base不變。這裡不是receiveHeal，原Wound37差分曾得到HP屬性寫3200而相同heal請求只有2252；不是所有治療的免疫結論。p3含99999的原signed32溢位案例保留，不把非法高level fixture當合法養成。

所有selected參數由完整本地分支使用，沒有SkillID數值分支。ConditionStar全空；Condition空／a12／a253／d2–d5，對已核通用評估器作同型literal縮約。舊a12、a253、d3真假格與完整原函數支持其他同型值，不宣告106列都各自自然跑過。舊p2=2選最高HP的CSINV錯手算原稿／raw永久保留，不改成原預測成功。

## 真正65的新64物件

原王元姬104★4的480從原張郃4★5＋明示銘文2282，真正複製出64；兩owner鏡像均保留所有原技能。新物件的owner是施術者104，counter先19999，magic／enabled真、Summon假，從原virtual call的LR9efc68進C64，結束後原deleting destructor刪除，未加入原技能向量。它用施術者Base165／640及隊友王越65的current值，成功會寫AT825／HP3200，並非拿張郃Base251／970當自己基底。

下方鏡像step42時王越尚未入場，第一個新64無目標，所以counter19999不變且不寫值；67／97的新generation才有隊友目標，寫值並counter0。這個早期反例使原helper「每個新物件都成功」失敗。原raw／失敗summary保留；沒有改隊伍、等待、tape或技能來迎合期望。後來尚未執行的上方鏡像先登記正確的分支oracle與CP再執行。暫時物件identity用generation加alias，不把刪除後重用位址的同alias當同一生存物件。

65普通magic selector排除Summon／非空Condition，Condition selector及原owner資料流另保留完整來源；本地64執行仍用當下owner評估Condition。100新模板重建引用既有共同producer，不冒稱這次另跑100-C64；64本身既不建卡、不抄技能，也不建立到期物件。

## 死亡、復活與再入場

原Card220＋2282先在state2以原addAttackBonusOneTurn(100)及原C64 API準備：base125／640，永久AT625、暫時100、currentHP／MaxHP3200。原dieCard移墓保留這些屬性；原reviveCard呼resetAttribute(true)，同Card／同規則技能回手，永久AT125、temp0、currentHP／MaxHP640、counter99999，Base不變。之後只用原step，真正再入場後同2282從9dbf90執行。兩版本都有此格。

另一格保留王元姬原202，先以原傷害API把準備後HP降0；之後只用原step走真正onDied→202→revive／reset→再入場。這是明示傷害API前置，不冒稱自然普通攻擊致死。reset的即時值與後續C64的counter、owner、同skill逐層核對，沒有直接寫state／wait／counter／技能flag。

原額外卡初始化會先呼reset並讓observer先分配later_instance alias，首個packaged格因此未通過硬編down/field[0]的host標籤斷言；實際129步完整終局、同技能於26／45／71／97步再觸發。只把saved結果綁回原明示API entry的owner／side／skill alias純重核，該格不重跑、不回標原斷言已通。

## 共同門檻及範圍

正常magic路徑的Stun5、NoMagic4／15、stealth等取完整原phase source與已審共同contract；原phase對64沒有特例，64本地exec也不另分一套狀態expiry。Summon entry的直接queue路徑不重複正常active門檻，仍由真正原callsite綁定。共同55／206控制測試保留原epoch，沒有改稱本輪新增64狀態試驗，也不憑直接API成功說能穿越外層禁止施法。

合計舊6＋新7＝13個完整終局來源，舊40API／40CP另列。新2個CP比較完整保存trace／events／producer／lifecycle／effects／damage／strategy／preparation結果，不稱整VM每byte相同。新前兩個原worker最終斷言曾失敗，source一致的事後helper更正明列；剩3個case與2CP在新固定oracle下通過。凍結core不改。所有raw、初稿、失敗及預註冊保留，沒有UI／ADB／帳號／Git操作。

機器入口：[正式規格](../models/prototype64-readable-spec-0433-v1.json)及[完整接受審核](../evidence/native-prototype64-full-selected-review-20261101.json)。新結果矩陣、來源補集及共同caller／filter原稿保存在本機`outputs/prototype64-completion-20261101/`，各檔bytes／hash見規格source refs；沒有把ignored原始trace／CP冒稱已附Git。原接受007由作者保留未改中央的歷史狀態；此正式提升已同步底帳與每manifest查詢，見[整合收據](../evidence/full-model-prototype64-query4-integration-20261101.json)。

006只修共同source anchor的錯標位置，整函數與原生輸入／結果／數值oracle不變；005原檔仍保留。

007只記錄[獨立完整接受](../evidence/native-prototype64-full-selected-review-20261101.json)及manifest索引投影。runtime54／原包52維持原始定義；6623、7063只適用快取候選，不跨版補列或刪列。006 pending候選及所有原始執行均永久保留。
