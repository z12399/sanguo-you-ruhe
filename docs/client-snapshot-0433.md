# Android 0.43.3 包內資料快照

取得與錄入日期：2026-10-30（Asia/Taipei）。本批由 [TapTap 正式商品頁](https://www.taptap.cn/app/15537) 更新取得，已核對安裝後正常取回的完整 APK，封存九份原始 XML。全部資料以 Reported 記錄；正式戰鬥規則仍為 Unknown。

## 版本與來源範圍

APK 套件為 `org.longs.cardgame.longs`，versionName `0.43.3`、versionCode `102`、minSdk `21`、targetSdk `35`、ABI `arm64-v8a`。完整 APK 大小68,851,246 bytes，SHA-256為 `0c05a64c6ba69c3d0a0b8cda5eb160c3ad99c8c969ccfc463ef723f59fe2ce84`；MD5 `46fa8920929f3fa3df6be46054cb1b84` 與 TapTap 商品頁公開資料一致。2,975 個 ZIP member 的 CRC 全部通過，aapt 身分核對成功。

本輪啟動另見熱更新後登入畫面顯示 `Version 0.43.3.18`。這個字串與 APK 的 versionName 不同；本批沒有提取、雜湊或校對該熱更新資源。因此本批 scope.release 固定為 `0.43.3`，只指安裝包基底；不能冒充 `0.43.3.18` 的資料，也不宣稱伺服器採用相同配置。platform=`android`、server=`null`；非特定模式的 mode 保持 `null`，只有 Rog 說明標 `dungeon`。APK 原發布日未知。

來源 URL 使用實際正式商品頁，沒有猜測或虛構 APK CDN 直連。完整 APK 留存本機；Git 中保存九份原始 XML 及 [凍結 manifest](../evidence/client-resources/taptap-0.43.3/manifest.json)。manifest 的取得時間指建立快照的時間。

| 來源 ID | 相對 locator | SHA-256 |
| --- | --- | --- |
| `source:client-0433-apk-20261030` | `evidence/client-resources/taptap-0.43.3/manifest.json` | `0c05a64c6ba69c3d0a0b8cda5eb160c3ad99c8c969ccfc463ef723f59fe2ce84` |
| `source:client-0433-cards-20261030` | `evidence/client-resources/taptap-0.43.3/assets/config/CardBaseInfo.xml` | `6e053aff02325456abddbefd30bf4e9aa51907b4da6e86d42ee828c5b7b14491` |
| `source:client-0433-skills-20261030` | `evidence/client-resources/taptap-0.43.3/assets/config/CardSkill.xml` | `4c5ca0b9d341bee58aedd6920dafa81fc94d67087bab1f9efe7d2940cc1fc060` |
| `source:client-0433-help-20261030` | `evidence/client-resources/taptap-0.43.3/assets/fonts/help.xml#Help[@name=Rog]` | `8923ae30b1797cad7a9331a8bc97fb35ddb35eaceb1cf062e018e80bbc3421e0` |

完整 APK 來源的 hash 指 APK 本身；其 locator 指向凍結清單。其他 hash 指完整 XML bytes，help 的片段只用於定位 Rog。原 bytes、空字串、原屬性名稱、參數順序及不同 ID 均保留。

## 可查到的資料

新版有472筆 Card 配置、472個 Card ID、250種不同顯示名稱，以及4,261筆含等級／變體的 Skill 配置。這些數字包含重名、敵方、召喚與占位，不能當成可用武將數或獨立技能數。相對0.42.0新增6個 Card ID、126個 Skill ID，仍無法據此確定最新十位或推出順序。

沮授為 Card ID `182`，原始屬性與 `Skills_1` 至 `Skills_5` 分組完整保存在 `claim:jushou-client-0433-card-record`。三項技能分別保留匹敌 ID `6031`、良谋 IDs `4131–4135`、矢北 IDs `4136–4145`。後五筆矢北記錄的 `Name` 是空字串、`NE` 是 `矢北`；沒有替它們命名、刪除或把 opcode 解釋成額外技能效果。

### 矢北5的完整文字

`CardSkill.xml` 的 ID `4140`、Name=`矢北5` 描述為：

> [ 主动 ]沮授专属技，随机对3个敌人造成800+80%攻击的法术伤害，并斩杀1个当前生命低于50%的敌人（无视豪气）

上段為移除配色標記的顯示文字；精確原文、空欄位及參數都在 [CardSkill.xml](../evidence/client-resources/taptap-0.43.3/assets/config/CardSkill.xml) 與 `claim:jushou-client-0433-shibei-records`，原標記未被改寫。這補充了另一版本的完整包內描述，沒有回填或覆寫2025年裁切面板的 Unknown。

若 A 明確指該描述所採用的攻擊值，文字算式可寫為 `800 + 0.8 A`。這只支援條件算術；A 的取值時點、傷害修正、目標抽樣、斬殺篩選及發生順序、豪氣互動與取整都尚無實戰校準。`param1` 等欄位與 `Prototype` 保留原值，不硬映射成執行機制。

良谋 ID `4135`、Name=`良谋5` 包含 `500+60%攻击` 與連鎖傷害加成 `120%` 的文字。全部五筆原記錄位於 `claim:jushou-client-0433-liangmou-records`；沒有由這些文字推定連鎖上限、重複命中或幾何級數。

### 地牢與完整性診斷

`help.xml` 的 Rog 中保留8條 Content 原屬性，範圍包括開放時間、失敗重置、刷新、選卡、卡池階段、銘文選擇與排名獎勵。這是包內說明，不取代熱更新後「比賽規則」頁或連續實戰觀測。18項核心規則與11項地牢規則仍為 Unknown。

`client_catalog` 會核對 manifest 與九份 XML 的大小及 SHA-256；此快照有8項重複ID、10項技能引用缺失警示，原資料與警示均保留，沒有自動修復。這些查詢與完整性檢查不等於戰鬥規則驗證。

## 本批正式紀錄

本批新增4個 sources與7個 Reported claims，位於 [來源 JSON](../data/sources/client-0433-20261030.json) 及 [claims JSON](../data/claims/client-0433-20261030.json)。只將新 claim IDs 附加到遊戲、沮授、三項技能及地牢既有實體的 claims 陣列；舊證據、未知值與正式規則不變。

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 summary
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 card 182
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 skill 4140
python -m sanguo validate
```
