# 幻境寶庫十二格的來源與獎池假設

2026-12-19（Asia/Taipei）｜Android Google 國際版｜唯讀靜態分析

**已確認**：取得盤面、進庫、刷新成功時，客戶端從伺服器回應讀入商品清單，逐項用商品內的獎勵繪圖。這能回答「這盤的物品從哪裡來」。**未知**：伺服器如何替各格挑選物品、是否共用獎池、權重及去重規則。也不能從盤面生成方式推得轉動後落在哪一格的機率。

## 程式證據

2026-12-19 從研究模擬器 SanguoResearch11 已安裝的 org.longs.cardgame.google 0.43.3 讀取 ARM64 分包內的 libMyGame.so。熱更新小版本未知。SHA-256 為 `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`，與 [11/01 快照](../evidence/live-phantom-slotshop-vault-20261101.json) 的 library_sha256 相同。這只確認程式庫相同，活動資料仍可能變動。此次未進庫、刷新或消費。

用 pyelftools 與 Capstone 核對 ARM64 函式及呼叫順序。下表各列的回應解析函式都呼叫 `packageRead<GoodsInfo>`，對應的 SlotShopLayer 回呼會把商品向量複製到介面並呼叫 `updateShopInfos`。

| 操作 | 回應解析 | 介面回呼 |
|---|---|---|
| 取得盤面 | MessageReturnSlotShopGet::parse | onWebGet |
| 進入寶庫 | MessageReturnSlotShopEnter::parse | onWebEnter |
| 刷新 | MessageReturnSlotShopRefresh::parse | onWebRefresh |

- `GoodsInfo::parse` 先讀 GeneralRewards，再讀三個欄位。進庫與刷新分別從回應物件偏移 0x18、0x20 取得向量，寫入介面物件偏移 0x380。偏移僅適用上述程式庫。
- `updateShopInfos → drawSlotItems` 在清單非空時逐筆讀取商品，每筆前進 48 位元組，將其中的 GeneralRewards 交給 RewardIcon::create，座標依序前進。未見此路徑按位置抽取、洗牌或查詢寶箱表。未排除其他版本或未追蹤的間接呼叫。
- 更正函式歸屬：`SlotShopInfo::loadConfig` 只讀 maxmoneycount、slotbasecost、slotcost、refreshcost、starttime、endtime，沒有逐格獎池欄位。這不代表六個欄位在本版均由本機 XML 提供。

## 三次盤面對照

11/01 依[原始快照](../evidence/live-phantom-slotshop-vault-20261101.json)及[名稱對照](saturday-phantom-vault.md)，以索引 0 對應 12 點順時針排列。12/05 為 Google 國際版 0.43.3.23 實機紀錄，12/19 為使用者截圖，見[兩次盤面與規則](phantom-vault-super-pack-20261205.md)。11/01、12/19 的精確熱更新版號未知。日期是觀察日，寶庫可保留，不能當作三次獨立隨機刷新。

| 點位 | 2026-11-01 | 2026-12-05 | 2026-12-19 |
|---|---|---|---|
| 12 | 宋朝魂 ×10 | 左慈魂 ×10 | 左慈魂 ×10 |
| 1 | 王越魂 ×10 | 于吉魂 ×10 | 于吉魂 ×10 |
| 2 | 南華魂 ×6 | 南華魂 ×6 | 法正魂 ×6 |
| 3 | 程昱魂 ×6 | 法正魂 ×6 | 龐德魂 ×6 |
| 4 | 豪氣 | 淩弱 | 冥陣 |
| 5 | 未解析（type 1） | 孫堅整卡，灰色 | 孫堅整卡 |
| 6 | 背水 | 多重5 | 神速 |
| 7 | 藍瞳! | 悟法! | 深淵! |
| 8 | 幻化! | 鬥魂! | 群緣! |
| 9 | 朱雀! | 亂世! | 紅瞳! |
| 10 | 未解析（type 18） | 進階金丹 ×60 | 進階金丹 ×60 |
| 11 | 豪氣 | 緩速 | 豪氣 |

## 可驗證的分組假設

- **12、1 點與 2、3 點**：三盤各見 ×10、×6 卡魂。法正跨 2、3 點出現，支持候選有交集，尚不能判定同池或同權重。使用者另述呂布 ×3、諸葛果 ×3 或 ×4，位置與版本未知，保留例外。
- **4、6、11 點**：以 12/19 模擬器的 Inscription.xml 和 CardSkill.xml 按 ID 核對，所見均為五階。11/01 的 4、11 點同為豪氣（2200），可排除該盤所有銘文一律去重。
- **7、8、9 點**：三盤皆為六階。九種都在 RandomBox.xml 的 VIP16 箱（type 100）26 種銘文中，沒有找到寶庫直接引用此箱的證據。使用者提供舊版不出劍魂!、擊破!、潔淨!、天雷!、絕殺!，祝福! 未知。若觀察到祝福! 或其他名單外銘文，便可排除該盤完全沿用此名單的假設。
- **5、10 點**：兩次 12 月紀錄相同。11/01 第 5 點型別與整卡 type 6 不同，第 10 點未解出數量。保留原值，不回填成孫堅或金丹 ×60。

後續優先記錄自然遇到的新盤，保留日期、平台、版號、進庫或刷新狀態、十二格順序、數量及灰色狀態。重看同盤只算一次。先用反例檢查分組，再考慮估計機率。
