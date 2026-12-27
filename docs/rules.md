# 遊戲規則與待確認事項

**使用者確認的闖天關規則（2026-12-27）。** 每場只能帶一種兵法。評估養成時，每個候選方案單獨計算升級成本與效果，並列出同一隊換掉原兵法會失去的效果。[兵法比較](smash-strategy-20261227.md)

**使用者提供的主線模擬偏好（2026-12-19）。** 難過或拿星率不足時先規劃現卡隊，再試少量五階以下（含五階）銘文更換。優先一次改一項，以同隊同種子列原裝、假設裝與效益，另比較現成替代卡。保留六階。洗練、養新卡先討論，試算不代表實際操作。

**使用者提供的魔王與邪神養成規則（2026-11-03）。** 銘文以配置的 `rare` 判階。五階以下（含五階）的取得成本預設為 0，列出配隊需要的佩戴者和總數。六階才考慮下位替代，替代品的實際收益須用相同隊伍對照。裝備適格與隊伍統率照原生配置計算。[規劃模型](../models/user-inscription-planning-20261103-v1.json) · [使用者原話與凍結配置](../evidence/user-inscription-planning-report-20261103.json)

最新[完整選定規格查詢](accepted-readable-query.md)已為11族／125（新增235），兩版307／310個精確定義、聯集311；下方七族與舊binding是歷史提升紀錄。正式29項Unknown／null與9項native_confirmed各自保留，沒有升為實服Verified。

更新日期：2026-10-31（Asia/Taipei）。機器可讀規則位於 `data/rules/core.json`。

使用者提供的目標是為《三國又如何》建立 AI 攻略、數值與機制模型。官方商店支撐出場速度、牌序、連攜、兵法施放回合及多模式目標的存在，參見 [來源](sources.md)；這些概述不等同於可執行的結算規格。

目前 **18 項核心規則均為 Unknown**，另新增11項地牢專屬待確認規格（`data/rules/dungeon-20261030.json`，詳見 [地牢研究](dungeon.md)），沒有已通過實戰驗證的正式規則。規則問題中列出的防禦、資源、槽位等概念是調查範圍，不表示已證實遊戲一定存在該屬性。

這張正式規則表的Unknown不代表沒有包內機制依據。目前已接通原生戰鬥核心及全部243個圖鑑列名ID的人工對局；新成果保存於`evidence/`與`models/`，尚未使29項正式規則升為實服Verified。主要模型、適用版本與未完工作見[全遊戲模型](full-game-model.md)。

2026-11-01新增獨立[原生證據子條款與統一查詢](evidence-query.md)：9項有界子條款可由`python -m sanguo.query rule rule:victory`等入口取得，與原記錄的Unknown／null並存。每條都有版本、原函數及來源雜湊、已測範圍與未驗域；`native_confirmed`不是Verified別名，也不把其中一條已證子規則當成整項大問題完成。原始`data/rules`、四種正式status、readiness及simulate門檻維持原樣。

再接[完整可讀規格查詢](accepted-readable-query.md)：40／55／62／64／206／207／240七族依精確manifest回accepted_readable，原包249／快取252個ID、其他118族不繼承。40每版71、62的45／46、64的52／54與240每版4分開；readable binding-v6固定immutable-v7，最外玩家輸入v2保持成本來源，同一typed registry追加40且保留六族37551B前綴及完整ref守門。原包6303仍是60，40的101為counter條件；9原生子條款／29正式Unknown、server／實服與全模式合法性不升。

後續[FirstBattle真XML producer](native-firstbattle-source.md)及[軍團副本六個接收端](native-guild-instance.md)增加有源輸入轉換；前者保留原false返回與條件性初始化，後者分開request／callback-time ID並要求完整server response。它們沒有提供一般關卡或所有模式的server生成規則，29項Unknown不因此升格。

[升階來源codec](native-card-evolve.md)另證明client只發原Card UID，收到Card決定evolve／MaxLevel；不同UID可被原codec保留，不能自加相等檢查或evolve+1。4組人工exchange／CP與20拒絕並非實際玩家升階；server持有／價格／耗材、動態cap及完整裝備合法性仍未知，未改本頁規則狀態。

接續加入[原生關卡生成](native-encounters.md)、[魔王response覆寫](native-boss-initialization.md)及[玩家養成／裝備約束](native-loadout-legality.md)。972關的descriptor已可執行，但最終producer、部分rune及實際response仍有缺口。魔王第三值覆寫currentHP與HPBase，並非maxHP；玩家evolve來源、滿星與兩類裝備門檻分開建模。這些指定版本的原生／配置證據沒有自動驗證實服、持有卡或配隊合法性。

最新[完整Card／Replay](native-replay.md)及[327張持有實例](owned-roster.md)補上帳號實卡來源；[兩場試打](live-boss-calibration.md)包含首場初期完整解碼state對照，以及第二場先固定預測再恢復Auto的保留條件驗證。所列可見約束吻合，仍未通過全分支、逐事件與跨模式整體驗收；以下29項正式Unknown狀態不自動升格，伺服端damage→pts也保持未知。

| 規則 ID | 待確認問題 | 狀態 |
| --- | --- | --- |
| `rule:initial_state` | 初始生命、城池、待命區、資源及先手如何初始化？ | Unknown |
| `rule:formation` | 上陣總數、場上容量、位置與重複卡限制是什麼？ | Unknown |
| `rule:entry_timing` | 出場速度如何轉換為回合或時間？受哪些效果改變？ | Unknown |
| `rule:simultaneous_entry` | 同時出場以牌序、位置、先手或其他因素如何排序？ | Unknown |
| `rule:round_boundaries` | 回合開始與結束的邊界事件，以及待命時間何時更新？ | Unknown |
| `rule:attack_timing` | 新出場、召喚或復活武將何時可攻擊，每回合行動幾次？ | Unknown |
| `rule:target_selection` | 普通攻擊與各種技能如何選取合法目標，空位如何處理？ | Unknown |
| `rule:damage_formula` | 攻擊、防禦、生命、技能倍率如何換算傷害與生命變化？ | Unknown |
| `rule:skill_trigger` | 各技能的觸發條件、次數、冷卻、消耗與中止條件是什麼？ | Unknown |
| `rule:simultaneous_skills` | 多個觸發、連鎖反應及打斷如何排序與結算？ | Unknown |
| `rule:status_resolution` | 增益、減益、控制、持續傷害、護盾與治療何時結算與到期？ | Unknown |
| `rule:death_revive_summon` | 死亡、離場、復活與召喚的狀態繼承及結算點是什麼？ | Unknown |
| `rule:victory` | 各模式的勝負、同歸於盡與平局如何判定？ | Unknown |
| `rule:randomness` | 哪些效果隨機？目標抽樣、獨立性、機率與保底如何運作？ | Unknown |
| `rule:round_limit` | 回合、時間、觸發次數或連鎖上限及超限結果是什麼？ | Unknown |
| `rule:rounding` | 各公式在哪一步取整，採無條件捨去、四捨五入或其他規則？ | Unknown |
| `rule:modifier_stacking` | 加算、乘算、覆蓋、上限、來源分組與快照如何處理？ | Unknown |
| `rule:mode_overrides` | 模式專屬初始條件、敵方規則、資源與計分如何覆寫通用規則？ | Unknown |

每個規則保留 value、來源、平台／版本／伺服器／模式、驗證方法、原始觀測與衝突。Unknown 必須是 null；多個假設分開建 Inferred 紀錄。不可用0、空效果、固定先手等值補掉未知規則。

正式模擬須滿足必要規則完整、範圍一致、無未解衝突及通過保留實戰案例；目前舊 CLI `simulate` 明確阻擋的是這項 Verified 適配器啟用。軟體人工算例不會把這張表升為 Verified。

## 原生模型已可執行，正式規則狀態不變

目前主要後端為`native_oracle`／`native_battle`，`native-run`將明示scenario交給凍結Google國際客戶端0.43.3／102的原始AArch64戰鬥函數。卡牌、技能、狀態、死亡、召喚、兵法及判勝由原生執行；八表依賴與輸入先逐項回查，未知import與未達終局會阻擋，不把未翻譯效果替換為空效果。詳見[引擎入口](engine.md)、[依賴審核](native-dependencies.md)及[原生機制](native-mechanics-complete.md)。

[全圖鑑檢查](../evidence/native-guide-runtime-check-20261031.json)已完成243／243不同CardID的指定人工對局，0執行失敗，觀測到103種exec入口；另有7組整合案例及checkpoint精確重播。這些是離線軟體證據，每卡一種輸入不代表全搭配、所有分支、養成合法性或實服校準已完成。兩種後端均保留`domain=hypothesis`，正式資料129個來源、226項欄位斷言、29項Unknown規則、6項戰鬥觀測計數不變。

指定原包已能確認的基礎勝負與回合規格，包括：

- 牌庫、手牌、場上全空可觸發敗北，墓地不參與；城牆生命不必先歸零。僅檢查城牆的早期Python判勝不足以表示原生核心。
- end phase依序判超時、牌空及HP，後面的判定可覆寫勝方；`downWin`、`conditionSuccess`及`timeOver`分開保存，不能擅自把超時當平手。
- 實際UI更新函數支持`ceil(nativeTurn/2)`。原生預設80內部turn對應UI40回合，180為setter上限；魔王等三條開戰路徑將配置limitTurn乘二。

函數位址、雜湊、完整離線案例與狹義probe見[勝負／回合](native-victory.md)及[證據](../evidence/native-victory-0433-20261031.json)。這些是`packaged_not_live`的程式依據，沒有把上表中跨版本、跨模式且需實戰校準的大類規則直接改成Verified。

目前配置採用[Google52表基底](../evidence/client-resources/game-google-0.43.3/manifest.json)及另一份[快取候選](../evidence/client-resources/runtime-cache-google-20261031/manifest.json)：後者由28份快取覆蓋與24份原包引用組成，477筆Card、4333個原始Skill節點／4332個唯一SkillID、243個圖鑑列名。快取實際搜尋優先順序及伺服器等價仍未知，不能混稱現行完整規則。

關卡仍有獨立輸入缺口：1012筆encounter中，972個legacy關卡的CardLevelInfo到runtime Card／server payload，以及20個boss／mode關卡的覆寫tuple尚未閉合；原生能判449條特殊勝利條件，不代表這些關卡已全部能按真實輸入初始化。詳見[關卡覆蓋](../models/encounter-coverage-runtime-20261031.json)。

## 歷史Python案例與排序

早期`roster_model`／`battle_model`以15個模板、65列技能建立曹植局部候選，`model-run/search/compare`繼續保留供局部研究，已非目前主要後端。[歷史搜尋收據](../evidence/executable-model-run-20261031.json)保存720種六卡牌序、相同3個seed與2種設定的4,320次模擬及實戰約束差異；結果未校準，不作目前配隊推薦。

[原生排序補充證據](../evidence/native-skill-order-0433-20261031.json)支持包內非null且N≤30技能向量的同priority保序；因此反轉設定 `skill_tie_reverse` 已重分類為 **adversarial ordering stress**，不是另一套同等可能原生規則。`declared-model` 尚未完整綁定實卡skin、祝福及glyph／extra輸入技能向量，仍為候選。剩餘缺口是實卡輸入與現行版本的對應，不能僅由壓力測試改變排名推成原生排序有兩套等可能機制。

徐庶八門技能的10%→100%更正來自重讀044原圖，見[轉錄修正收據](../evidence/model-transcription-correction-20261031.json)；這修正Reported文字及模型輸入，沒有把實際觸發機率或任何正式規則升為Verified。

## 實戰觀測沿革

2026-10-31已取得教學對等待回合數、正對目標、空位攻城牆與勝利條件的Reported說明，及兩份普通劇情重打的[可見事件觀測](../data/observations/campaign-baselines-20261031.json)。這些縮小調查範圍，但不足以涵蓋同回合排序、所有模式或隱藏效果，因此上表及地牢11項仍全部Unknown；同幀首次可見事件不強加先後。

同日[魔王採集](boss.md)補入六類魔王的包內配置及技能原文，以及現行UI的每輪10次、100傷害得1分、特殊卡額外加分與獎表。116區Lv10研究角色的開戰門檻提示停在字面「%d」，不能把包內boss=30升格為實測門檻；後續28區Lv76既有角色已可開戰。

28區批次另存當輪敵方、六張持有卡與兵法、戰鬥中虎豹騎／典韋／青州兵的詳情面板，以及彼此獨立的試打與正式挑戰觀測。技能文字與面板保持Reported；錄影中的當下值不替代基底值，也不由同幀動畫強加事件順序。[案例模型](boss-model.md)保留召喚、複製、復活、光環、傷害轉積分、加成疊加與取整缺口。上述資料未使29項正式規則升為Verified，實戰適配器仍須以受控及保留案例校準。

2026-11-01事實更正：[地牢2063賦予](live-rog-inscription-choice.md)已發生，原「尚未賦予」保留為候選時點；主帳327卡及110筆銘文0變動只限該兩窗，含raw0另分類，不證server永久隔離。後續抽取新增獎勵另計。[B閉合定義](native-encounter-producer-closure.md)採真正最終producer與來源差分，0／972、0／20和6／20給定response client context分開，不為分子增加而降低標準。正式29Unknown及全模型驗收不變。

2026-11-01新增[玩家UI限制來源](player-ui-limits.md)：普通牌組cost166、slotsraw8及min8、Common繼續升階UI閾值7只屬當次穩定快取與原生consumer。Rolelevel、場上同時單位數、既有卡合法性與這三值分開；initialized guard不證Login／CommonLoad／manifest／server接受，player_legal仍null。11項新formal可攜純測與源／promotion獨立peer不改29正式Unknown或B主分子。

## 2026-11-01：當次玩家輸入子域

[338卡與成本模型](player-current-input-model.md)已將同窗來源、原327相同14欄輸入沿用、11新原生出生／CP及338成本原API／CP接回版本化資料。成本查詢逐instance匹配必要配置；166／8／7分屬成本／布陣UI槽／繼續升階閾值，111是非零ID銘文記錄而非可裝技能數。新的player_constraints與observed_current_cost是有界來源層，並不把29正式Unknown升Verified；全配置fresh、養成／裝備／模式／server合法性及B主producer仍未通過。舊327未記的ATBase／HPBase保持缺口，原六族與9子條款不改。


2026-11-01補[B黑箱驗收口徑](native-encounter-blackbox.md)：原正式B要求正確實例／覆寫及未知拒絕，沒有要求server原始碼。逐關事前來源預測與群規則推廣另計，server內部0／972、0／20及給定response接收端6／20保留。RNG／UID等外生來源不得計預測成功；training吻合不回標heldout，Story1／2舊UI／leveling暴露不冒完整G未見。這是驗收契約修訂，29項正式Unknown與9個有界native_confirmed子條款不變，沒有新對局／規則Verified。

[Story訓練規則](native-story-pilot-rule.md)新增來源預測與外生欄位的可反駁切分，訓練0已對原初始化恰一步及CP的已解state／7卡39技能。NPC缺省0與AI→gate仍是學得假說，未冒server規則或正式Verified；Story1／2凍結期待尚待新response驗收，29項Unknown不變。

[原UI入場循環](native-story-ui-initialization.md)證明有Extra時init＋1step不是通用起始邊界：Story1 raw25項預測全同而原一步仍失敗；原caller到Extra旗標firstTrue的v3兩步只作事後校準。這推進B/D指定子域，沒有把29正式Unknown或G／完整B升格。

[Story2逐關來源驗收](native-story2-source-acceptance.md)接受預先發布算法對實收初始投影：12raw項、13卡61槽、5次exec第一個ExtraStarted及整CP。B逐關1／972不代表整群／G／server通過；正式29項Unknown及9原生子條款不升格。原失敗與provisional結果保留，接受狀態在獨立版本化底帳。

[334完整可讀規格](native-prototype334-ignore-defenses.md)釐清ignore旗標與普通傷害各層，該C8時期完整族8／125；兩版4選定列不推廣至95或所有傷害。正式查詢18＋23、fresh／CLI驗收與原錯oracle失敗分開保存，既有29規則仍Unknown、9原生子條款不升。B逐關1／972及整體0／8保持。

[203閃避完整規格](native-prototype203-dodge.md)接受28原包／27快取列，C9／125；incoming同步決策、signed RNG與後queue exec分開。原1500護盾期待失敗留存，13CLI末尾host失敗也不重標；語義及保存raw有各自獨立審核。6300分版為203／93，Unknown物件保留，29正式Unknown與9原生子條款不升。B1／972、0／20與A–H0／8保持。

[Story3／4來源接受](native-story34-source-acceptance.md)使B黑箱逐關為3／972，僅指定runtime初始投影；固定38raw／8卡42技能／整CP的來源及外生白名單按原算法，NPC unknown缺省假說不推全server。無新native執行、query或C提升，原G／群規則／20boss與正式29Unknown保持。
