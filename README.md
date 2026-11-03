# 三國又如何：戰鬥與卡牌模型

以可追溯資料、離線原生戰鬥與獨立審核建立可理解的遊戲模型。目前主線為魔王與軍團邪神，目標是比較完整隊的王本體累積傷害、成長與生存條件；全遊戲建模尚未完成。更新：2026-11-03（Asia/Taipei）。

## 現況

| 項目 | 現行狀態 |
| --- | --- |
| 完整門檻 | A–H整體0／8；[逐項儀表](docs/full-game-model.md)列出已完成子域與缺口 |
| 焦點敵方 | 正式輸入接受0／14；條件可模擬14／14：14個焦點目標各有一個有界情境 |
| 技能理解 | 11／125個選定Prototype完整可讀規格已接受；兩凍結配置307／310個精確定義、聯集311，其他族不自動繼承 |
| 玩家來源 | 338持有實例固定profile出生／成本有界核對；完整配裝及實服合法性仍有缺口 |
| 運算 | 243圖鑑卡各有一次人工條件原生終局；可執行不表示全部技能分支或server等價已驗 |
| 分數 | 有明示假設的條件估分；server gross與積分公式仍Unknown |

已新增[target查詢](docs/boss-target-query.md)，可連查14目標狀態、情境、D(t)與假設。另11個SpecialBoss已完成正常CLI main＋完整coldCP與獨立審核；[逐王結果](docs/boss-target-native-results.md)列出曲線、條件估分與未驗範圍。

離線流程直接讀本機配置與已保存原卡，命令列執行凍結原生戰鬥核心，輸出逐回合傷害、技能紀錄及假設。不需要Computer Use、登入遊戲或使用挑戰次數。

## 目前工作

2026-11-03 依[接續工作台帳](docs/research-session-20261103.md)推進魔王與邪神。[宋朝吞噬停止原因](docs/prototype96-devour-source-20261103.md)已由原生來源與三組完整事件追蹤閉合：全隊零攻擊並列時反覆選到左慈，其隱藏豪氣拒絕吞噬，並非三／四次或第 12 回合上限。另 32 條新種子確認改序平均 102.5 萬，仍低於張飛換裝的 116.7 萬，不優先發展週二宋朝。[董白紅魔粽現有八卡隊](docs/guild-boss1100-result-20261103.md)經 30 條新種子複驗平均 157.5 萬，較甄姬隊增加 8.73%，30／30 到 UI40；正常 main／完整 cold CP 已核。法正五星假設再增加約 1.87%，只列次要養成。[獨立假設驗證入口](handoff/gpt-20261103/tools/hyp-verify-usage.md)保留觀測前值與改後值，已以控制組及升星組完整重播；實戰校準另列。

依最新審查#11，[14個既有基準的終局瓶頸](docs/boss-baseline-bottlenecks.md)已完成只讀原raw與獨審：11牆歸零、1全空、2到上限；[14目標實戰缺口](docs/boss-target-live-gaps.md)分開列資料下限及事前預測，沒有新增對局。[P61治療](docs/prototype61-source-reviewed.md)與[P250攻擊吸血](docs/prototype250-source-reviewed.md)完整選定來源算法已獨審，數值／生命週期的完整驗收欠項分列；C11不升。P346外層協定已審，19組selected child條款正補齊與交叉審核。[P43雙版有界結果](docs/native-prototype43-bounded-results.md)已完成008自然終局及009條件補充的main／完整coldCP與獨審；大值轉整數及完整族聯審保留缺口，C仍11／125，本批不再開C43 native epoch。11個SpecialBoss已完成原生驗收並接回統一target查詢，條件分子14／14。[1005加攻／借攻整隊對照](docs/saturday1005-growth-export.md)已完成兩個新增main＋完整coldCP：A866、B1為3266，均低於歷史基準8653；加攻晚於最後一次借攻，這條固定組合結案為負結果。接續依技能覆蓋與來源圖研究可傳遞的成長、生存及爆發條件，不以盲目排列找高分。一般Story／legacy與地牢新工作依使用者指示暫緩。

韓當／孫權偷攻複製線已按停損指示結案為已測範圍負結果：第二次偷攻未出現；「完整六卡且王已知傷害高於46893」的新增條件未達，未測部分保留未知。下一條機制由持有卡／敵方覆蓋表選擇，採完整隊對照，先固定成功條件。

## 週六新比較

[早晚場分開的32條新種子複驗](docs/saturday-result-20261103.md)支持：1005 用宋朝／鮑三娘／于吉／廖化／太史慈／曹操／李儒／甄姬，平均44.3萬；1015保留李儒第二位、末位加甄姬，平均154.0萬、標準中位115.5萬。全部現有配裝，三條選定正常main／完整coldCP通過。兩場仍未穩定撐滿40回合，最低例與最高例的曹操來源、治療時序及破牆原因已分別追蹤。

## 週五與左慈複製路線

[三隊篩選與完整低高例](docs/friday-result-20261103.md)確認左慈能複製孫堅、補起1HP複製體並使用英魂／俱滅，但提前左慈的整隊方案沒有改善。最低例複製體仍有1.5億HP，卻因前排空位讓原王直接打破城牆；下一輪改驗站位與護牆，不能把單次複製成功當隊伍已解。早場華佗替太史慈只列待新種子複驗候選。

## 最新成果：持有卡陣容搜尋

[陣容搜尋](docs/lineup-search.md)用多條隨機帶比較三個目標：1101張遼最佳隊平均約259萬、1100董白約144萬、週六1015曹植約65萬，三隊首名皆通過正常main＋CP。這是條件比較，絕對值待實戰校準。[今日邪神白話機制](docs/guild-boss1101-plain-guide.md)整理張遼與虎豹騎技能、節奏與積分未知項。

## 使用入口

- [完整模型現況與A–H／14目標儀表](docs/full-game-model.md)。
- [魔王CLI、1100與週六1015情境](docs/boss-rotation-offline.md)、[軍團1101入口](docs/guild-boss1101-cli.md)。
- [卡牌／技能／規則／敵方證據查詢](docs/evidence-query.md)、[完整選定技能規格](docs/accepted-readable-query.md)。
- [14目標查詢與11個批次情境](docs/boss-target-query.md)。
- [玩家來源](docs/player-current-input-model.md)、[取得分級](docs/user-card-access.md)、[V6四卡來源機制](docs/vip6-four-card-mechanisms.md)。
- [來源](docs/sources.md)、[規則與未知](docs/rules.md)、[完整驗收契約](docs/full-model-contract.md)。
- [README歷史全文與逐批紀錄](docs/changelog/README-through-20261102.md)、[完整模型歷史全文](docs/changelog/full-game-model-through-20261102.md)。原內容全部搬移保留，歷史數字不作現況覆蓋。

新Begin維持設計；實戰需先固定預測並取得使用者同意。禁止分解／熔煉卡牌、改動／熔煉既有銘文及真金購買。憑證、帳號識別與原始識別媒體不入Git；完整raw及失敗版本保留本機。
