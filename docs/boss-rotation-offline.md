# 軍團董白與週六曹植：共用離線入口

2026-11-02新增[半上限扣血反制的來源模型](guild-boss1100-percent-cost-countermeasures.md)：已核同一持續有效禁法、phase或穩定空對位不能只停7025而保留7024；選定百分比直進BASE，不經普通／魔法專用防護。P340等自身保護與原韓當的外授路徑分開；賈詡2053讀補師攻擊，韓當偷攻不直接增加該治療。這批收斂下一個機制問題，沒有新反制對局，不宣稱所有反制皆不可能；完整C11／125、條件3／14、正式0／14及A–H0／8不升格。

2026-11-02已完成[賈詡支援的三卡固定對照](guild-boss1100-jiaxu-support.md)：原韓當／孫權加入持有賈詡，成本64、261exec／UI10、王本體已知扣血9341，main與完整coldCP整份gzip相同。入場增加1400生命上限與當前生命、首次實療636，讓韓當通過原1250致死窗口，首次實現王儲存攻擊1350→1511的複製；下一筆半上限3975仍使韓當離場，沒有第二次偷攻。九筆生命寫入已逐筆閉合，這是整卡／裝備／時序條件對照，尚非穩定循環或單技能收益。[P43人讀來源表](native-prototype43-powerup-source.md)覆蓋277列／9種參數形態、持有61實例；仍有未測分支，完整族接受維持C11／125。條件可模擬3／14、正式0／14及A–H0／8不變；85–93分僅無加成100傷1分假說，server積分未知。全程離線，沒有登入、ADB、Computer Use或新實戰。

2026-11-01已完成[韓當／孫權攻擊資源鏈的固定啟動實驗](guild-boss1100-attack-feedback.md)：成本43、194exec／UI9、王已知7520，main＋完整coldCP整份gzip相同。真正2971偷150成立，但反彈後韓當僅剩264HP，後續1250魔法分派使其離場，沒有王複攻或再偷攻；最外Strategy1只保來源支持歸因。卡內position與field容器index分開，未hook中間值不補猜。作者與審者曾混用分析目錄，已保原並撤回錯稱的獨審1336；隔離後fresh直接獨審1716項通過、非盲審且明示曝光，沒有重跑戰鬥。[機讀案例](../models/guild-boss1100-attack-feedback-mechanism-case-20261101-v1.json)保留D1／C1／D2與每個斷點。條件3／14、正式0／14、C11／125與A–H0／8不變，分數72–75僅無加成100假說，server未知。全程無登入／ADB／Computer Use／實戰／既有裝備或真金改動。

目前正常入口使用[boss-v8](../models/boss-rotation-cli-binding-v8.json)，保留本頁兩個輪替情境／原生效果，另接[14目標查詢](boss-target-query.md)與[11個新增原生基準](boss-target-native-results.md)；v5是本頁原執行時期、v6為先前C11整合、v7為新11場實際執行epoch。現行條件14／14，以下3／14及其他數字保留各批歷史時點。另有[法正六卡機制對照](guild-boss1100-fazheng-mechanism-chain.md)：成本121、380exec／UI13、王體已知46893，main與完整coldCP相同。C11／125、條件可模擬3／14、正式0／14；不改本頁歷史34347／8082兩份基準。

這條流程直接讀本機完整Card14、配置與明示情境，在AArch64 CPU模擬器內執行凍結客戶端原戰鬥函式。**不需要Computer Use、啟動Android模擬器、登入遊戲或使用挑戰次數。** 換卡、機制對照與逐回合曲線都走這個入口。最新實服覆寫、活動與分數校準另需連線取證，不是離線計算的前置。

來源為Google國際版0.43.3／102、保存的runtime配置候選與原庫31ee。新增兩個目標：GuildBossLevelInfo1100董白585，以及SpecialBossLevelInfo1015週六魔*曹植592＋郭嘉2＋曹操1；[完整情境1100](../models/boss-rotation-guild1100-scenario-20261101-v1.json)、[情境1015](../models/boss-rotation-saturday1015-scenario-20261101-v1.json)、[版本來源](../models/boss-rotation-cli-binding-v5.json)分別可查。既有1101張遼的原兩種情境保留。

```powershell
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/boss-rotation-guild1100-scenario-20261101-v1.json
python -m sanguo.guild_boss run --scenario models/boss-rotation-guild1100-scenario-20261101-v1.json --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild1100-NEW
python -m sanguo.guild_boss run --scenario models/boss-rotation-saturday1015-scenario-20261101-v1.json --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/saturday1015-NEW
```

需要Python3.12以上，並裝專案`native`選配中的unicorn2.1.4與pyelftools0.32。上面的`E:/.../libMyGame.so`是本機路徑示例，可換位置，但原庫必須符合凍結19307264B／SHA256 `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`，原庫保留本機。輸出目錄必須是尚未存在的`outputs/`子目錄。`check`只驗來源與完整輸入，不開ELF或建立VM；會載入原生工具的Python定義。`run`每次是一個固定輸入的main＋完整coldCP，不自動換參數重試。

兩例固定使用原338持有快照中的`card47 card260 card192 card194 card190 card214`，成本123，完整裝備照來源。這是入口驗證隊伍，不是配隊建議。可加`--lineup`指定其他持有alias，仍檢查實例重複、完整Card14與成本、整數零約束、情境的成本166／人數6等明示限制；人數6未升為實服規則。

原函式順序是C1→initPlayers→setMaxTurn→initPlayerInfos→Rand→start，沒有使用晚套BP的通用重播捷徑。新輸入只接受原setMaxTurn可消費的1至180，且實讀`+0x38`核對；兩例均明示80 native回合。初始化時完整核對卡牌、兵法、城牆、八個時間short、原Auto及王的HP覆寫。上限是80，不保證存活到UI40。

| 固定情境 | 原生main／coldCP | exec／pass | 終局UI回合 | 王本體已知settled候選／正回傳 | 無加成100傷1分假說投影 | 總耗時含初始化／CP |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 軍團1100 董白 | 1／1，完整觀測語義與gzip bytes相同 | 373 | 12 | 34347／34347 | 331–343 | 75.39秒 |
| 週六1015 曹植試打情境 | 1／1，完整觀測語義與gzip bytes相同 | 447 | 13 | 8082／8082 | 80–80 | 80.64秒 |

估分區間只比較「已知候選或正回傳作基底」及整場／逐BASE call取整這組明示假說；不是實服界限。新目標不沿用1101蜀／群3%或2116訓練分數。SpecialSex2、SpecialCard159／183及effectParam8保留原始配置，未確認的加成語義不套用；certified gross與server積分公式維持Unknown。各回合曲線、假說與原檔索引見[保存索引](../evidence/boss-rotation-preservation-20261101.json)。

曹植終局HP為999993318，從1B算淨差只有6682，不能把它當傷害。原step95／UI6記錄曹操1的Skill5／P301：`PassiveSkillAuraHpUp::exec`→`hpMaxChange`，使原王592的HP與上限實際增加1400；之後已知扣血8082，才得到淨減6682。原王以初始物件alias識別，不合併同ID召喚或複製物。

未驗欄位均在情境逐組歸因：1100使用三int `[0,500000000,500000000]`、敵方兵法1／60及80上限；1015使用原兩欄投影的 `[0,1000000000,1000000000]`、兵法1／60與舊試打Card14。1015的mode7是原UI試打標籤，正式挑戰mode6分開，沒有把mode當BattleLogic的新參數。兩例的RNG帶、時鐘、Auto和最終server輸入一致性均未實服校準。

本批只增加可執行情境及可讀機制覆蓋索引。14目標的正式輸入接受仍0／14，條件可模擬另列；完整C仍10／125，A–H仍0／8。下一批依[338持有／焦點族排序](boss-focus-prototype-coverage.md)及[機器compact模型](../models/boss-focus-prototype-coverage-20261101-v1.json)優先解釋兩個新王共用的P235，再選持有覆蓋較高的P43成長組件做機制對照；source規格不代替原生差分或全族接受。

新Begin依監工#9停在既有設計。使用者同意一次預固定校準時，最小動作才是保存該次完整輸入與事件關聯、先固定離線預測、打一場並對照首個偏差；本批沒有新增Begin、登入、ADB、Computer Use、實戰或帳號變更。完整raw與journal留本機，Git依[每批2MiB政策](research-evidence-storage.md)保存小結果、雜湊與重跑索引。
