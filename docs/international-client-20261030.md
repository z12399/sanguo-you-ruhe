# 國際服客戶端：來源、靜態驗證與實機進度

本頁保留2026-10-30來源與登入歷史；現行採集進度見[2026-10-31後續紀錄](international-session-20261031.md)。

日期：2026-10-30（Asia/Taipei）。研究目標依使用者更正為國際服。原先「國際服不需姓名／身分號實名驗證」屬UserProvided；本輪已在本機觀測到只有帳號與密碼的註冊表，明確輸入研究憑證後建立新角色並進入董卓新手序章。先前longs中國渠道／混服的實名彈窗保留為該渠道歷史觀測，未要求使用者完成中國實名。

本頁分別記錄已安裝Google渠道套件的鏡像來源、靜態驗證與本輪實機進度，不新增正式 `data/sources/` 或 `data/claims/`。機器可讀記錄分為[國際客戶端靜態收據](../evidence/international-client-0433-20261030.json)與[國際服實機收據](../evidence/international-runtime-20261030.json)；啟動成功不改變下列簽章來源可信界線。

## 官方商品頁與實際下載來源

本輪查核的 [Google Play官方商品頁](https://play.google.com/store/apps/details?id=org.longs.cardgame.google&hl=zh_TW) 對應套件 `org.longs.cardgame.google`，列示版本0.43.3。這項商品頁資訊與實際取得安裝檔的來源分開記錄。

本次XAPK透過正常瀏覽器下載流程取得，來源是 [APKFab鏡像頁](https://apkfab.com/%E4%B8%89%E5%9C%8B%E5%8F%88%E5%A6%82%E4%BD%95-%E6%9C%80%E7%87%92%E8%85%A6%E5%8D%A1%E7%89%8C%E7%AD%96%E7%95%A5%E9%81%8A%E6%88%B2/org.longs.cardgame.google)，**不是從Google Play直接下載**。檔名為 `sgyrh-google-0.43.3-apkfab.xapk`，大小87,605,090 bytes，SHA-256：

`19b6b7761f113ae575a375f10083925762fd3a49c1b4b6908c849b54b27f720c`

XAPK的SHA-1為 `70f7a323f61b0e6e0296e8379f4efa916da29248`，與鏡像頁列值一致；ZIP CRC及五個APK的大小／SHA-256已核對。這只支持與該鏡像列值及本地收據一致，不等同官方發布者公鑰認證。

## 五個APK與簽章界線

| APK | 大小（bytes） | 靜態識別 |
| --- | --- | --- |
| `org.longs.cardgame.google.apk` | 61,776,033 | base：versionName 0.43.3、versionCode 102，minSdk 23 |
| `config.arm64_v8a.apk` | 25,596,479 | ARM64 split |
| `config.xxhdpi.apk` | 101,787 | 顯示密度split |
| `config.en.apk` | 29,081 | 語言split |
| `config.fr.apk` | 24,985 | 語言split |

五個APK的套件名稱皆為 `org.longs.cardgame.google`、versionCode皆為102；base的versionName為0.43.3，split的versionName可為空。split ID與XAPK manifest相符，五份逐檔SHA-256、簽章scheme與檢查結果保存在收據中。

Android SDK build-tools 36.0.0的`apksigner`對五個APK均驗證成功，且五包使用同一張證書。其SHA-256為：

`cd99681323bbb8a89d456f3b5e08409c836a1ff8a7d6c56a3cc7605823507c66`

作為對照，既有官網0.42.0與TapTap 0.43.3的 `org.longs.cardgame.longs` 參照包使用：

`cca95d964ed50fa2987802b383aa07fdd482137f19492180021cf727e3309240`

兩者不同。此次沒有核對到可作信任參照的官方Google渠道簽章指紋，不能把「五包簽章完整且同證書」寫成「已通過官方Google發布公鑰認證」。是否由Google Play App Signing造成差異仍未知，證書主體文字也不能補足這項來源證明。

原外部靜態收據v2已修正aapt屬性解析：以完整屬性token比對套件名，不把 `compileSdkVersionCodename` 的字尾誤讀為package name，且接受正常的空split versionName。本專案收據引用v2的SHA-256；沒有把該修正寫成APK檔案或簽章發生改變。

## 九份XML完全相等，沿用既有原檔

已直接比較Google base APK內的九份XML與 [TapTap 0.43.3凍結目錄](../evidence/client-resources/taptap-0.43.3/manifest.json)：CardBaseInfo、CardSkill、Inscription、Rune、Strategy、RogInfo、help、TextStrings、TextStringsT。九份原始bytes逐一完全相等，大小及SHA-256亦一致，結果明列於國際客戶端收據。

因此不重複凍結第二套相同XML。既有目錄仍保留原 `org.longs.cardgame.longs` 來源、套件metadata與manifest；Google XAPK的來源、五包hash與簽章由新收據另行追溯。既有來源與claims不重新標為國際服，也不以XML相等推定程式邏輯、熱更新、伺服器配置或國際服可用卡池相同。

可沿用原目錄查詢相等的文字內容；輸出的scope仍表示原TapTap快照：

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 card 182
python -m sanguo.client_catalog --resources evidence/client-resources/taptap-0.43.3 skill 4140
```

不要把上述命令的 `--package` 改成google套件去覆蓋原manifest身分；查詢工具會正確拒絕該衝突。

## 本輪已觀測的實機進度

五個APK經ADB正常安裝成功，OS確認套件 `org.longs.cardgame.google`、versionName `0.43.3`、versionCode `102`、minSdk `23`、targetSdk `35`。未登入個人Google帳號；拒絕 `READ_PHONE_STATE` 後重新啟動，仍可正常完成畫面標示4.53M的熱更新，更新後畫面版本為 `0.43.3.18`。這只確認本輪執行流程，未另行提取熱更新資源。

登入頁預設116區「擒孟達」，公告國際117區「失街亭」將開。註冊表只有4–20字元帳號、密碼、確認密碼，未出現姓名／身分號欄位；本輪流程未要求中國實名。原始畫面只支撐當次觀測，沒有延伸為所有地區、帳號或版本的通則。

### 來源未知的22級角色畫面

隨機研究帳號提交後，客戶端曾短暫顯示一個既有22級角色，來源／關聯未知。期間未進行戰鬥或消耗資源；該畫面隔離，不作持有卡、角色進度或策略分析證據，也不將該22級角色歸屬給新研究帳號。現階段未查明該畫面成因，沒有宣稱帳號關聯問題已修復。

### 明確研究憑證登入後的新角色流程

主代理使用「切換帳號」返回登入頁，明確重填研究帳號與密碼，隨後出現建立新角色流程。使用遊戲內建隨機命名正常建立新角色後，已進入新手序章董卓劇情，原始截圖定位032／035。可確認本機啟動、研究憑證登入後的角色建立與新手進入成功；不能將此結果用來解釋前述22級角色的來源。

角色建立後完成一次force-stop、重新啟動及「開始遊戲」檢查：登入頁保留研究帳號、116區與0.43.3.18，重新進入同一董卓新手畫面；截圖040與032的原始bytes完全相同。這只是一輪重啟檢查，長期登入持續性、普通玩法／實戰及地牢仍待驗證，未新增正式戰鬥observations。機器可讀細節見[國際服實機收據](../evidence/international-runtime-20261030.json)。含帳號的原始截圖及影片只保留本機 `outputs/`，不納入Git；研究帳密以Windows DPAPI加密保存在倉庫外。本機安裝與新手進入不等同官方Google公鑰認證，也不會將遊戲規則提升為Verified。

## 2026-10-31後續採集

以上保留2026-10-30來源與登入歷史。後續已完成新手教學、免費沮授圖鑑兩組三技能預覽、兩份普通劇情重打戰報，並在force-stop重啟後回到同一Lv5角色。地牢入口實際顯示50級開放，未進入內部。現行結果與限制見[後續紀錄](international-session-20261031.md)及[獨立新收據](../evidence/international-session-20261031.json)，不回寫舊收據或升格發布者簽章認證。
