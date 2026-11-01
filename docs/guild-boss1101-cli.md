# 軍團邪神1101離線指令

同一正常入口已擴至[軍團1100及週六1015](boss-rotation-offline.md)，各有完整原生終局／coldCP；新目標不沿用1101的國別加成或2116校準。本頁以下保留1101的來源與規格範圍。

2026-11-01已修正`--lineup`換三張以上卡的全零向量長度問題，並新增可比較的條件估分區間。原來源、非零欄位拒絕及完整Card14／裝備均保留；[多卡與估分說明](guild-boss1101-lineup-and-score.md)分開列輸入驗證、原生終局與未校準假說。這條流程直接讀本機資料並執行離線原程式，不需要Computer Use或登入遊戲。

後續[schema2入口](guild-boss1101-T-parameters.md)已另接受兩個明示T的參數傳遞與原生重播，允許在保留位置／third與其他輸入的情況下獨立歸因共享HP。本頁下方v1固定tuple與原始兩profile證據保持其歷史範圍；schema1及recorded行為仍保留。

正式入口已完成兩種profile的原生移植回歸：條件隊伍各324exec、記錄重播各778exec，兩者main／CP與各自已保存完整raw逐byte相同。來源84、實際350＋49及正常套件11項測試通過。輸入持有快照匿名alias與完整情境，沿原生GuildAPI到終局並做一次冷配置重播；今日範圍固定1101張遼586及四張587，尚無338種陣容全場或實服驗收。

```powershell
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1101-scenario-example-v1.json --lineup card1 card2
python -m sanguo.guild_boss run --scenario models/guild-boss1101-scenario-example-v1.json --lineup card1 card2 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild-runs/run001
```

`card1 card2`是格式範例，不是策略建議。`--lineup`以空格分開，可換三張或更多；仍受情境明寫的成本／人數限制。不填時採用情境JSON明寫的lineup。先驗原down向量是與原陣容等長的嚴格整數全零宣告，再驗所選持有來源也為整數零，才按新陣容長度派生並保存有效scenario與歸因；不抹掉非零、bool、浮點或缺失欄。程式由338持有來源取完整Card14與裝備，逐實例接回成本；拒絕未知alias、同實例重複、未支援欄位及來源覆寫。額外取得或培養卡牌不在此指令內。範例size6是明示假設；八個已解鎖的保存牌組槽，不證明一場最多八人。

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
- `conditional-score.json`：按原王、所有敵卡、含敵牆分開的有限估分假說族；保留每項basis、取整、加成時點、有效國別計數與數字範圍。

Certified gross、server公式及舊gross假說輸出保持null。新區間另假設「這份已知小計作計分基底」，分列settled候選與正回傳下界，對整場／逐BASE call取整、3%加成前後與F32／十進位係數作有限投影；不是實服上下界或信賴區間，未知餘量也沒有被補零。Signed HP net、原request、native return、保命校正與settled候選各分欄。原王以初始guest物件識別，複製的同CardID不合併。2116只對完整原recorded輸入及原metrics fingerprint完全吻合時列診斷殘差，新陣容不沿用舊分數；沒有反推倍率。

固定來源由正常module與小型模型檔提供，附原正式sourcearchive與原始hash映射；舊ignored的worker、請求和index不參與執行讀取。候選位置測試使用明示import overlay，正式提升後上方`python -m`命令使用正常相對匯入。原始來源／失敗完整保留，正式兩profile煙測及原始輸出由下方保存索引記錄。

接受範圍與完整來源見[CLI接受](../models/guild-boss1101-cli-acceptance-20261101-v1.json)及[兩profile保存索引](../evidence/guild-boss1101-cli-run-preservation-20261101.json)。正式範例曲線可直接讀[條件隊伍CSV](../evidence/guild-boss1101-cli-runs-20261101/conditional-curve.csv)／[記錄重播CSV](../evidence/guild-boss1101-cli-runs-20261101/recorded-curve.csv)；它們是移植回歸，非新策略排名。
