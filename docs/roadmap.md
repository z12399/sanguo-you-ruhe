# 開發順序與完成標準

更新：2026-10-31（Asia/Taipei）。目標是完整遊戲模型，驗收後才進入組合建議。最新可執行入口、統計及來源見[全遊戲模型](full-game-model.md)，完整門檻見[驗收契約](full-model-contract.md)。

## 已完成的運算基礎

目前主後端為 `native_battle`：在隔離CPU模擬器中執行凍結原始AArch64戰鬥函數。八份必要表逐列回查、六欄人工輸入及完整Card14／Replay、明示亂數帶、完整trace及checkpoint重播已接通。243張圖鑑卡的人工單例均到達原生終局；327張持有實例與全477模板／2134星域的建立另有完整來源，建立不當完整對戰。

兩場實場條件對照已完成，第二場先固定預測再恢復Auto，回合、城牆、兵法及所列卡值吻合；完整逐事件、跨模式及整體驗收仍未完成。最新[能力／保留對局收據](../evidence/full-model-coverage-holdout-20261031.json)保留原資料、signed32更正與未解入口。

[Def Replay](native-def-replay.md)與[Expedition Replay](native-expedition-replay.md)已有獨立、具來源的false／true路由；後者核到birth、start及首次draw，不重做response前處理。[神速](native-haste.md)及[傷害／吸血／治療](native-damage-heal.md)再補指定時序與數值差分，其它參數域及整體E／F仍待完成。

新增[法術／免疫／反彈](native-magic-damage.md)的4項測試、12次完整原生終點及6次分層API差分：免疫與零傷callback分開，400→180反彈有真caller與遞延鏈回查。divine配置只驗實裝230／232，233僅靜態路徑；230非空清單、其它抗性／吸收、致死與反彈迴圈、機率與取整邊界仍待補。來源、首輪失敗、comment-only版本界線與兩次peer澄清見[整合收據](../evidence/full-model-magic-integration-20261031.json)，沒有降低E／F、實服或完整模型的門檻。

[復活／複製](native-revive-copy.md)已補原實例／新實例、鎮魂閘、滿手牌目的地與所測繼承欄位；[地牢狀態適配器](native-rog-state.md)已接六種成功response及原生編隊查詢，尚未形成完整探索或server轉移模型。下一步補實際模式狀態、Common依賴、單場context及跨層對照，不以普通帳號統率或任意HP補值。Replay時間解碼更正保留八個原生short，舊六欄採集及預測均不回填。

接續[地牢實服來源](live-rog-calibration.md)已補七卡保存編隊：原v1遇合法空槽0時拒絕且保留失敗，獨立v2實讀八格原值／七卡／無兵法；真來源前戰bridge的原生成本119對上UI119/124。這批不含地牢戰鬥、scene診斷或posthoc，完整模式尚未完成。新[原生context](native-rog-context.md)的50／18800／124仍是綁v1來源的條件運算，不自動接v2，完整Load、live RoleExp與server等價限制及舊null不變。下一個驗收切口仍是完整初始化、預先固定的對局及跨層對照，不能從保存成功推成整體模式合法性或自行生成下一層。

另完成[裸wire](native-wire-replay.md)來源表達：人工ordinary兩場／CP綁舊source，v2匿名helper另跑pure；稍後真Replay990B只作codec，未初始化、未run、不改舊預測。Card64B live尾部、非零source RNG的resume及boss tuple仍不是裸body可代補的資訊。

全表分為Google APK基底及本機更新快取候選，不混用版本。Python IR有獨立的逐SkillID／參數域支援矩陣，不能以handler存在推成整族已還原。正式資料的29項Unknown仍未升為實服Verified。

舊15模板／65技能及720牌序結果屬[歷史局部實驗](executable-model.md)，舊判勝不完整，排名不能作目前推薦。後續優先完成整體模型，不擴大舊排名。

## 下一階段：閉合場景及帳號輸入

1. 接通972個legacy關卡的CardLevelInfo到runtime Card／server producer，重現獨立 `std::rand` 初始化流程。212個RandomCard卡位及271個隨機銘文卡位不可當空卡或擅自固定結果。
2. 接通20個boss／mode關卡覆寫tuple、雙方HP及附加技能／限制。將敵方獨有卡、特殊技能與數值保存在encounter／slot，不能回寫玩家通用模板。
3. 對已接通的40個direct-producer關卡保持原生六欄校驗；目前其中20關可在補齊顯式玩家／tape／回合後運行，另20關仍blocked。575預置卡及449勝利條件的解析，不自動使全部關卡可運行。
4. 以已取得的327張持有實例、完整Card14、skin、銘文／符文及兵法模型繼續閉合各模式合法性；非空初始extra技能保持明確Blocked，圖鑑列名及人工測試等級不當持有或合法養成。
5. Card／Skill已載入選定欄位全量吻合後，繼續核其它必要表與版本；全部52表搜尋路徑及伺服器等價性仍未知。

**完成標準：** 目標模式可從有來源的場景／帳號資料完整生成初始化；沒有猜測的預設值、被略過的特殊卡或效果。初始化亂數與戰鬥byte帶分開保存、可重播，未知輸入必須阻擋。

**接續進展：** 三條魔王response tuple已可經[原生adapter](native-boss-initialization.md)套用及回查，8個人工對局可重播；兩場真魔王另有具來源的tuple，20筆XML配置仍不自動升為可執行。玩家約束已建[LoadoutModel](../src/sanguo/loadout_model.py)，持有由[327張實例](owned-roster.md)實際觀測；所有模式的實服接受仍待驗。不能用測試fixture補成帳號資料。

972個legacy關卡已通過[原生生成helper](native-encounters.md)的7137個descriptor回查，4類明示實驗bridge對局可重播；client/server最終Card producer仍待接通。隨機候選內未被讀取的rune已納入新wrapper的阻擋，不能因已選出CardID就預設其它欄為0。

## 之後：效果解釋、分支及實戰校準

[第一場地牢事後校準](live-rog-stage001-posthoc.md)已對齊UI13、敗北、0／7584及六張場上卡值／位置；預註冊手動流程及scene快照未成立，完整G仍待驗。接續需在可行的實場控制／採集流程下先固定條件預測，並補結算路由與跨層來源，不能將事後吻合改稱holdout。

對全部可用卡、各培養狀態及裝備保存完整引用閉包。豪氣、神速、控制、附身／複製等名稱須對應實際Prototype及參數，補齊有數值、有行為、有來源的效果模型；原生執行、Python可解釋IR及已驗分支分開計數。

針對尚未覆蓋的條件、抗性、選目標、召喚／復活／墓地、狀態到期與特殊勝負建立邊界及交互案例。優先用原生離線對照及可手算案例；再安排最少必要的受控實戰，對齊UI回合及第一個可見偏差。既有正式D與部分試打維持原始分類，不把不同實例／時間片拼成戰報。

**完成標準：** 同版本確定性結果逐事件一致；隨機結果通過預先指定的分布與保留案例驗證；回報分支範圍、所有未解項及誤差。軟體測試通過不等於實戰驗收。魔王積分另做傷害、加成與取整校準。

## 最終審核及策略階段

完成整體輸入、效果與校準後，由獨立審核檢查缺漏、假成功、版本混用及結論外推，修正後重驗。只有這時才在明確持有卡、養成、敵方分布、模式與預算下比較組合、順序及資源增量收益。每項推薦附來源、假設、計算預算、保留樣本與重跑指令。

## 持續工作方式

依使用者最新指示，半小時heartbeat已刪除，改為本對話的持續執行目標。每次接續先讀最新main、AGENTS、README、rules、sources及full-game-model；若已有代理執行則避免重疊。持續選擇可驗證缺口完成實作與審核，集中提交、推送並回讀GitHub，提交單批成果後繼續工作。完整模型及最終審核完成前不把任務標為結束。

本機採集優先使用圖鑑、只讀config及受限唯讀來源，帳號操作遵守[授權界線](account-research-scope.md)：可用元寶／次數，但不得分解／熔煉卡牌、改動既有銘文或真金購買。最新累計兩次0元寶試打，試打20→18，元寶8075及正式挑戰10不變；研究模擬器保持運行。
