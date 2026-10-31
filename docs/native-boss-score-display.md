# 魔王結算顯示與原生停止流程

指定 Google 國際包 `0.43.3/102` 的原生程式，已能解釋魔王大數值 HP 顯示及結算畫面的「基礎分」；**伺服器如何把傷害換算成積分仍未知**。本文件不是配隊、積分收益或所有魔王模式的驗證。

來源為[獨立靜態證據](../evidence/native-boss-score-display-0433-20261031.json)。每個函數保留 VA、完整機器碼 SHA-256、關鍵指令 bytes，以及本機反組譯索引。來源 ELF 仍為 `31ee9c66…c0a1e4a`，範圍 `packaged_not_live`。這批沒有操作帳號、讀取遊戲程序或修改凍結核心。

## HP 顯示確實經過 float32

`CardSprite::updateCardValues`（`0x7e0830`）把原生整數 `getHP()` 交給 `CLabelNumber::setNumber`（`0x7e9250`）。標籤顯示路徑先將非負整數轉成 float32，再升為 double 加 `0.0001`，轉回 float32 後向零截斷成整數、產生文字。數字動畫的最終幀 `CLabelNumber::exec`（`0x7e93a0`）也走同樣的轉換。因此，大數值標籤不保證逐位保留原生 HP；動畫中間幀更不能直接當終局狀態。

單獨執行原始 AArch64 指令區塊，`999916645` 會顯示為 `999916672`，`538` 仍為 `538`。這個探針只執行原封不動的顯示指令片段，沒有建立完整 Cocos 畫面，也沒有重新執行一場戰鬥。它沒有把戰鬥 HP 欄位改為 float32。

## 結算「基礎分」由獎勵反推

`MessageReturnBossEnd::parse`（`0xa661a4`）從 Socket 解析嵌入的 `BossEventInfo`。`onWebBossEnd`（`0x7cfe40`）將它複製到客戶端狀態。`RewardMessageLayer::showRewardMessage`（`0x7a4bb0`）讀取其中 `+0x1c` 的 signed32 本次積分及 `+0x20` 的 float32 倍率，傳給 `RewardMessageBossNode::init`（`0x7a38b8`）。

該節點顯示的基礎分是 `trunc(float32(float32(本次積分) / 倍率) + float32(0.01))`。單獨執行原始區塊，以本次積分 `1524`、倍率 float32 `1.83` 作輸入，結果為 `832`。所以畫面上的 `832` 不是直接取得的傷害換算基數，不能用它否定或證實伺服器先取整再乘倍率的假說。

主代理回報同一真試打的模型淨魔王HP差為 `83355`，UI 顯示 `1524`、`1.83`、`832`。`floor(83355/100)=833`、再取 `floor(833×1.83)=1524` 與此單例相容；這仍只是待驗證假說。這份證據沒有獨立採集或雜湊該場影像，實場觀測的來源與完整比較由另一份試打收據負責。

## 倍率 helper 的已知範圍

包內 `BossEventInfo::calcPtsParam`（`0xa96ff8`）以初始 `BattlePlayerInfo` 的卡牌向量及指定 `BossShowInfo` 計算倍率。起點為 float32 `1.0`；每張卡每個符合的稀有度條目、勢力條目及性別條件，分別增加 float32 `param/100`，加法也逐次用 float32。性別條件以女 `1`、男 `2` 比對；找不到 show-info 回傳 `1.0`。

此函數不讀取戰鬥傷害或卡牌 AT／HP。這裡確認的是指定原生 helper 的內容，尚未確認其有效客戶端呼叫點、目前 live show-info 輸入或與伺服器實作等價；沒有把它接成一套已驗證的積分模型。

## 停止流程沒有要求再推一回合

`CardBattleLayer::exec`（`0x7b1c70`）先處理等待中的視覺效果，隨後呼叫 `isBattleEnd()`；已結束則進入 `battleEnd()`，否則才再呼叫 `execTurn()`。`isBattleEnd`（`0x9d70a4`）讀取 `BattleLogic+0x3c`。原生 `execEndPhase`（`0x9d8644`）處理回合限制、牌空、城牆、適用的特殊勝利條件與終局魔王 HP。

這條 UI 控制流程沒有顯示在結束旗標成立後必須額外執行一次戰鬥微步。因此，本批不依先前縮圖誤讀提出核心提前停止修正。它也沒有把已解碼的部分狀態當完整 VM、所有事件佇列或所有狀態欄位的證明。
