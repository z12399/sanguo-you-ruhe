# 升到 VIP6 所需的累計儲值元寶

整理與取得日期：2026-10-30（Asia/Taipei）。

**依 Android 0.43.3 安裝包的 `VipReward.xml`，VIP6 的門檻為累計 5,000 元寶。** VIP5 的門檻是 2,400 元寶；若剛好達到 VIP5，升 VIP6 尚差 2,600 元寶。這是累計門檻，各級不相加，也不能用目前持有的元寶餘額代替。

## 使用者提供

使用者要整理升到 VIP6 所需的儲值元寶；尚未提供個人累計儲值進度、平台與伺服器。

## 已確認：包內資料

| 目標等級 | 累計門檻（元寶） | 從前一級門檻增加（元寶） |
| --- | ---: | ---: |
| VIP1 | 60 | 60 |
| VIP2 | 300 | 240 |
| VIP3 | 600 | 300 |
| VIP4 | 1,200 | 600 |
| VIP5 | 2,400 | 1,200 |
| **VIP6** | **5,000** | **2,600** |

來源為 [TapTap 正式遊戲頁](https://www.taptap.cn/app/15537) 取得並留存本機的 APK：套件 `org.longs.cardgame.longs`、versionName `0.43.3`、versionCode `102`。原始資料是 `assets/config/VipReward.xml` 的 `VipReward` 節點，VIP6 為 `level="6" limit="5000"`。包內 `TextStrings.xml` 的 `VIP_GAP_PRE`、`VIP_GAP`、`VIP_GAP_AFTER` 將升級差額顯示為「再充值」「%d元宝」「即成为」；這支持元寶單位，但未單獨證明伺服器如何計入贈額。

本批另保留 `Pay.xml`；其 `Product` 目錄包含 `amount="6" money="60"` 等基礎檔位，亦有另一組 `Product2`。基礎比例不能直接當成各渠道目前價格或最少實付金額。本文只回答元寶門檻。

兩份新增 XML 皆從同一 APK 讀取並原樣保存，未改編碼或換行；ZIP CRC、XML 可解析性與 SHA-256 已核對。原始檔及 [manifest](../evidence/vip-recharge-0433-20261030/manifest.json) 位於 `evidence/vip-recharge-0433-20261030/`，不依賴其他尚未提交的客戶端工具。

- [VipReward.xml](../evidence/vip-recharge-0433-20261030/VipReward.xml)：SHA-256 `10f68ace9d8f7fceb3f9bbc49bb0dd93e7179f44dc134e5e58099e1fd0b2d441`。
- [Pay.xml](../evidence/vip-recharge-0433-20261030/Pay.xml)：SHA-256 `1be0e2f5b3a8cea8ad99cd25580a61b2eeb52f58f3f0836ddab481a7b746831b`。
- 完整 APK 留存 `E:\sanguo-you-ruhe-local\downloads\sgyrh_0.43.3-taptap.apk`，SHA-256 `0c05a64c6ba69c3d0a0b8cda5eb160c3ad99c8c969ccfc463ef723f59fe2ce84`。

## 歷史來源與適用限制

| 來源 | 發布／修改日期 | 內容與範圍 |
| --- | --- | --- |
| [longsgame：36區「巧授連環計」開服公告](https://www.taptap.cn/moment/15224387791752674) | 2019-02-01 | 官方歷史活動三稱，各儲值檔首次購買的雙倍元寶計入 VIP；活動標示開服首日至永久。只確認該公告內容，未確認使用者目前所在服適用。 |
| [九游：0.4.0版本更新](https://www.9game.cn/qyzsg/362329.html) | 2015-03-12 | Android 歷史更新排除儲值贈送元寶的 VIP 計入；不能直接套用到後來的首充活動。 |
| [Ruii 玩家評價](https://www.taptap.cn/review/23973284) | 修改於2021-04-07 | Android、62區玩家稱 VIP6 儲值500元；屬玩家歷史報告，未據此認定目前實付費用。 |

## 待驗證假設

若目前伺服器仍採用同一累計門檻，且已知個人「計入 VIP 的累計儲值元寶」為 C，距離 VIP6 的差額可算為 `max(0, 5000 - C)`。目前沒有個人 C，也沒有現行伺服器面板可作交叉核對。

## 未知

- 使用者的實際平台、伺服器、客戶端及服務端規則版本。
- 使用者已計入 VIP 的累計數，因此不能只依目前 VIP 等級算出精確差額；表中的差額假設剛好位於前級門檻。
- 現行首充雙倍、一般加贈、月／季卡及每日領取的元寶各自是否計入 VIP。
- 目前渠道價格、折扣、已用首充檔位及最少實付金額。

本批是安裝包基底配置的 Reported 資料，未將它標為現行伺服器已驗證規則，也未以此執行或建議任何購買。
