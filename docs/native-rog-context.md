# 有源Common值到地牢原生context的條件投影

日期：2026-10-31。這個獨立切口只接收已保存的公開[LiveRog cache快照](live-rog-snapshot.md)，不操作帳號、不讀真process，也不更改凍結核心。來源是觀測到的Common數值與指定manifest的ExpConfig；不是完整`CommonConfig.Load`，亦不是實服DerivedVerified。

## 實作前固定的設計

1. 輸入必須完整提供有來源的progress原值、Common `RogPlayerLevel`、`RogPlayerLevelUp`。它們須有signed32型別；缺值、未知／未構造Common或非正間隔立即阻擋，不套50、5或0。來源快照的公開state雜湊先核對。
2. 新隔離VM以原Common constructor及既有單thread C++guard契約建立本地ABI物件，只投影上述兩個觀測值到`+0x268/+0x280`。不填其他Common欄、不重試／假裝完整Load成功；先前`pthread_mutex_lock`失敗及null輸出保留歷史原狀。
3. `ConfigManager::loadRoleExp(0xa36f3c)`真正讀取manifest內`ExpConfig.xml`。原生向量每列20B，依原節點順序儲存exp／ap／cost／slot／hp；逐列對照全部五欄。`lv`文字是原XML屬性，不自行把它重解為原生查詢key。
4. 只呼叫原`getRogPlayerLevel(0xa1fd34)`、`getRogPlayerHP(0xa1fe40)`與`getRogPlayerCost(0xa1fee4)`。原level取Common起始值加signed除法後的int32結果，最後上限90；HP／cost再透過原`getRoleExp(0xa3cde4)`取`+0x10/+0x8`。實際數值由原生執行，不用Python公式代回。
5. 唯讀Unicorn hook覆蓋整個Common物件；三getter執行時若讀到投影兩欄以外的Common bytes，立即失敗。不以未初始化值或ctor預設填額外依賴。RoleExp完整原生載入與查詢向量另外核對，ConfigManager guard遵循既有核心契約。
6. 回傳原三getter結果、來源Common／進度、RoleExp節點／snapshot、實際Common讀域及條件限制。UI或server是否採同RoleExp仍未知；進度0保留constructor/cache可能，不能憑運算成功宣稱已收到server探索資料。RoleExp的slot只是源表欄位，不自動變成地牢部署上限。

API與通過的回歸、原函數hash及運行收據將與新增模組一同固定。驗證包括原生RoleExp全表、level-up邊界／90上限／int32邊界、錯來源／缺值阻擋、Common未投影欄的真原生負例、checkpoint精確重播，以及根代理已保存的兩份公開cache輸入；所有帳號操作仍由根代理另行管理。

## 實際接口與結果

[新增模組](../src/sanguo/native_rog_context.py)的接口為：先在全新隔離VM呼叫`load_role_exp()`，再呼叫`project_context(public_snapshot, input_source=source)`。不接受私有診斷混入的capture，先核decoder／layout／library指紋及公開state的SHA，再驗明示輸入。API輸出與原函數／逐檔SHA見[收據](../evidence/native-rog-context-0433-20261031.json)，[5項測試](../tests/test_native_rog_context.py)保留人工格及公開cache來源。

兩配置各90列RoleExp、每列5個數值全部與真正loader／lookup相符。原生position-index查詢會將負index取首列、超出末列者取末列；沒有把XML `lv="89-90"`誤解為另一個map key。三getter每次實際讀取Common只有`+0x268/+0x280`與`+0x2a0`的C++guard byte；任何其他Common讀取在產生可用context前阻擋。

24組人工查詢包含進度4／5、199／200、初始level1／50／90、不同正間隔及90上限。其中每個配置各有一格純人工int32極值：progress=`INT_MAX`、base50、interval1，原`ADD W`回繞使player level為-2147483599，原RoleExp lookup遂取首列、cost22／HP1500。這是原始程式在明示極值下的行為，不稱合理UI進度、server可達或策略結果。

根代理已保存的`rog-live-initial001/002/cache.public.json`各在兩個配置下投影，輸入均為觀測Common50／5、raw進度0；原三getter得到**level50、牆HP18800、統率124**。輸出持續標示`DerivedVerified=False`、`server_response_received_verified=False`、`live_ExpConfig_equivalence_verified=False`。兩份來源仍可能含constructor/default cache狀態；本批沒有將空池／進度0升格為收到探索資料，也沒有聲稱實機ExpConfig已全量對照。

原生負例直接執行另一個`getRogItemType`：它在`0xa1fcb8`嘗試讀未投影的`+0x26c`，hook記下PC／offset／size後拒絕，session被poison；還原已知checkpoint後三getter可再次正常查詢。這是原機器碼造成的拒絕，沒有手動呼叫觀察器假造事件。兩份配置另各有一對完整觀測結果的checkpoint重播；不冒稱完整VM位元相等。

正式run002共5項測試通過、14.694秒，8份gzip保留全部來源、表及結果。先前run001亦通過、12.115秒；為增加「被拒讀取」PC／offset記錄才重跑，原source／log／captures不改，沒有調數字或挑輸入。最早一次shell重導向因父目錄未建立而未啟動測試，亦另記錄，不算原生運行失敗。

這個子域只閉合了指定條件下的client數值依賴。完整Common Load的原失敗、早期null context、實機RoleExp版本、部署slot合法性、扣費及跨層server轉移均維持各自界線。
