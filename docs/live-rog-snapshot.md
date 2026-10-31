# 探地牢client cache的唯讀快照

日期：2026-10-31。[decoder](../src/sanguo/live_rog_snapshot.py)只接受外部提供的read callback與library base，本身沒有ADB、UI、網路、真process函數呼叫或寫入能力。本批只跑人工記憶體mocks，沒有讀取帳號或操作遊戲。布局見[原生證據](../evidence/native-live-rog-layout-0433-20261031.json)，測試及歷史見[QA收據](../evidence/native-live-rog-check-20261031.json)。

```python
from sanguo.live_rog_snapshot import LiveRogStateSnapshot, RogSnapshotBudgets

capture = LiveRogStateSnapshot(reader, library_base,
    budgets=RogSnapshotBudgets()).snapshot(includePrivate=False, retries=0)
```

`reader(address,size)`必須回傳完全相同長度的bytes、bytearray或memoryview。它如何取得bytes由呼叫者負責；decoder不自行尋找process、掃描heap或點擊入口。由根代理後續另行建立UI／讀取上下文，本批不冒稱已實收地牢資料。

## 真root與構造／載入的區別

原Get／Reset成功consumer把response的`RogInfo`寫入`ClientInfoManager+0xfb8`。固定Client singleton為VA`0x126d590`、guard`0x126f0b0`，GOT對應`0x125aa50／0x1254490`；ELF動態symbol／relocation與原始consumer均核對。decoder每次先驗原始17個函式bytes與GOT／guard，不從目前場上卡反推模式狀態。

`completed`只表示**這份client cache/view在兩次讀取間相符**，不是已取得成功server response、原子快照、有效探索或模式驗收。公開`server_response_received_verified=False`；沒有來源支持的loaded flag，不從非空pool、進度0或ctor預設推斷曾收到server資料。即使空pool／進度0能穩定解碼，也保留相同限制。Client singleton尚未構造則回`not_available`，不回state。

Common singleton另外核VA`0x126fbc0`、guard`0x126fe60`及其GOT。guard成立只證明singleton構造狀態，不證明`CommonConfig.Load`成功；因此`config_load_verified=False`。公開只原樣讀有原Load store與Rog consumer支持的12個欄位：

| Common欄 | offset | 用途依據 |
| --- | --- | --- |
| RogLevel | 0x264 | 角色進入模式的等級閘 |
| RogPlayerLevel | 0x268 | 模式玩家起始level |
| RogNewCardLevel | 0x26c | Rog item-type間隔 |
| RogRefreshMoney | 0x274 | 刷新確認／餘額比較 |
| RogMaxReset／RogMaxRefresh | 0x278／0x27c | reset／refresh餘次顯示 |
| RogPlayerLevelUp | 0x280 | 模式玩家level-up間隔 |
| RogGetInscription | 0x284 | 銘文選擇的原bool byte |
| RogEventMoney／RogMoneyLevel | 0x288／0x28c | 付款提示的報價／進度比較 |
| RogRestartMoney／RogMaxRestart | 0x290／0x294 | 重玩報價及餘次顯示 |

Common未構造時這些值為`null`，不補0。即使原樣讀到0，也只稱觀測值，不替換為普通帳號limits。本decoder不查ExpConfig、不計算當前最大統率／牆HP、不確定server費用；derived欄均為null。三個50的不同意義及[原生狀態adapter](native-rog-state.md)的依賴界線仍保持。

## 公開與私有schema

公開`state`包含：

- `progression`：原生raw進度、最高進度、reset／refresh／restart已用數與結束／戰前選擇／付款閘的原整數。不把`ended_gate_raw`命名成命數，也不自行轉換顯示層數。
- `cards[]`：完整14個已知Card gameplay欄位。UID0保留0；非零UID換成這一份capture內的ordinal，同UID保持同ordinal，每個pool slot仍有獨立instance alias，不合併同CardID或UID。公開沒有原UID、UID hash、原64B Card hash或動態地址。
- `decks[6]`：匿名deck-0..5、CardID順序、兵法ID及開始turn，另有`current_deck_index`。這是保存編隊，不是六個出場槽。容器64-bit ID須落在原consumer已證的signed32 ID域，不能靠低32位截斷假成功。
- `opaque_fields`：只列兩個未知scalar、兩日期的數量與兩opaque vector的長度；原值／hash均不公開。
- `common`：上述12項已證client配置原值及未證Load／server的標記。牆HP、統率、剩餘命數及跨層server轉移保持null。

只有`includePrivate=True`才另附`private_diagnostics`，明標`do_not_publish_or_commit`：包括原UID對照、動態地址、原64B Card、未知`+0／+4`、兩日期全部8個signed16、兩opaque vector、Deck `+0x18`。Card未知`+0x3a`及未被wire序列化的尾4bytes包含在私有raw64B，沒有替換成0。私有原值只能留在忽略的outputs，不能提交Git。

角色名、所有Deck名字及其std::string header／buffer**連私有模式也不讀**。Client物件內Rog以外的範圍及六個Deck名字header列為禁止讀區，來源pointer若指向這些區域即失敗。未讀名字也不在一致性聲明之內；後續若要重建匿名wire，必須由caller明示匿名名稱來源，不能宣稱保留原始名字。

兩日期確為各8個signed16，weekday／year_day沒有被當padding；本批因日期在Rog中的角色尚未綁定，整組只保存在私有欄，沒有用前六值推導後兩值。

## 一致性與失敗

所有實際讀取的header、Card pool、兩opaque vector、六Deck的已知／私有欄、索引、Common值、GOT／guard及code bytes均保存第一次bytes，再逐region重讀。任何改變回`torn`且沒有state；來源讀取失敗、short read、非有限Card float、錯root／code、非法容器或超預算回`error`且沒有state。callback例外內容不公開；錯誤只給固定error code。失敗時私有診斷亦不回半份raw狀態。

可選retries只針對torn，從全新讀取開始；每次attempt都有獨立read call／byte及容器上限。預設上限：1024張pool卡、每opaque vector2048個int、每Deck128個ID、4096次read、4MiB；不表示遊戲合法池或編隊上限。零長向量不解參照未使用data pointer。雙讀安穩仍不能排除ABA或證明其他未讀記憶體原子一致。

15項純mock測試涵蓋根與每個code指紋、完整欄位、UID匿名／零值／重複實例、私有隔離、不讀名字、兩日期尾short、private-only欄與Common的torn、重試、容量／budget、錯誤訊息隔離及空constructor-like cache。正式通過為run002；run001有一項測試把零長向量的未用對齊指標錯當必然錯誤，原source／test／log已保留。decoder未為這項修訂改動，新增回歸明確驗證不會讀取該空指標。

本版不回標既有人工Rog response或其他live snapshots，也不把來源的新metadata當先前已採集欄位。真正進場採集、UI數字對照、server當輪池與跨層狀態仍由後續獨立證據建立。
