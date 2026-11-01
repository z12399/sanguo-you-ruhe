# 軍團邪神1101離線指令

後續[schema2入口](guild-boss1101-T-parameters.md)已另接受兩個明示T的參數傳遞與原生重播，允許在保留位置／third與其他輸入的情況下獨立歸因共享HP。本頁下方v1固定tuple與原始兩profile證據保持其歷史範圍；schema1及recorded行為仍保留。

正式入口已完成兩種profile的原生移植回歸：條件隊伍各324exec、記錄重播各778exec，兩者main／CP與各自已保存完整raw逐byte相同。來源84、實際350＋49及正常套件11項測試通過。輸入持有快照匿名alias與完整情境，沿原生GuildAPI到終局並做一次冷配置重播；今日範圍固定1101張遼586及四張587，尚無338種陣容全場或實服驗收。

```powershell
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1101-scenario-example-v1.json --lineup card1 card2
python -m sanguo.guild_boss run --scenario models/guild-boss1101-scenario-example-v1.json --lineup card1 card2 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild-runs/run001
```

`card1 card2`是格式範例，不是策略建議。`--lineup`以空格分開；不填時採用情境JSON明寫的lineup。程式由338持有來源取完整Card14與裝備，逐實例接回成本；拒絕未知alias、同實例重複、未支援欄位、來源覆寫及未代表的非零欄位。額外取得或培養卡牌不在此指令內。

`check`驗證來源與組裝，不開ELF、不匯入原生引擎、不產生授權或戰果。`run`需明示`--library`，或先設定`SANGUO_NATIVE_LIBRARY`；整個19307264B原庫必須符合凍結SHA256。原生依賴使用專案`native`選配：unicorn2.1.4及pyelftools0.32；沒有舊ignored依賴路徑注入。

輸出必須是儲存庫`outputs/`下的新目錄，包含有效情境、完整request、plan、事前期待與授權。授權依據是使用者明示執行這條離線`run`命令，使用者不需手寫授權JSON；它不操作帳號或新增遊戲挑戰。輸入和raw先落盤，失敗保留原資料，不自動重試。

兩種情境：

- `guild-boss1101-scenario-example-v1.json`：338持有alias的條件Auto-from-start。完整敵Card14、BP、tuple、tape、時間、限制與計分假設均須明寫並附attribution。v1保留凍源tuple `[0,131274920,500000000]`的範圍限制，不把它稱為今天新收到的server tuple；沒有默認假HP或seed。
- `guild-boss1101-recorded-scenario-v1.json`：舊訓練的手動5／2／3停點與來源Auto。只使用完整匿名保存輸入，拒絕`--lineup`，不把其中UID映射成現持有alias。

`check`與`run`共用上限：600秒、20000 microsteps、200000 events、恰一次CP，最多main1＋CP1兩個終局；條件範例明訂180秒。該deadline涵蓋cold、配置、main、CP及接受檢查。沒有終局、CP不等、超限或來源改變就失敗保raw；不換牌、seed、HP或技能修復。

成功後輸出：

- `native/`：完整原生raw、四原觀測器、新事件／曲線、main與CP、journal及結果。
- `curve.json`／`curve.csv`：原王每UI回合的已知settled候選小計、已知正回傳下界、最後保存HP；缺失部分保持未知。這些是觀測候選，沒有把最後snapshot稱成已驗round-end。
- `summary.json`／`assumptions.json`：逐實例／角色已知量、interval net、各來源路徑、條件分數估計與明示假設。

Certified gross及server積分公式保持null。Signed HP net、原request、native return、保命校正與settled候選各分欄；gross未閉合時相關估分為null。原王以初始guest物件識別，複製的同CardID不合併。既有共享HP差144051與個人2116分不作新陣容成功oracle。蜀／群3%計分producer另行研究，此指令沒有從舊分數反推公式。

固定來源由正常module與小型模型檔提供，附原正式sourcearchive與原始hash映射；舊ignored的worker、請求和index不參與執行讀取。候選位置測試使用明示import overlay，正式提升後上方`python -m`命令使用正常相對匯入。原始來源／失敗完整保留，正式兩profile煙測及原始輸出由下方保存索引記錄。

接受範圍與完整來源見[CLI接受](../models/guild-boss1101-cli-acceptance-20261101-v1.json)及[兩profile保存索引](../evidence/guild-boss1101-cli-run-preservation-20261101.json)。正式範例曲線可直接讀[條件隊伍CSV](../evidence/guild-boss1101-cli-runs-20261101/conditional-curve.csv)／[記錄重播CSV](../evidence/guild-boss1101-cli-runs-20261101/recorded-curve.csv)；它們是移植回歸，非新策略排名。
