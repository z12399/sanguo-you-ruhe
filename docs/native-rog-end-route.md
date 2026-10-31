# 探地牢結算、返頁與快取刷新路由

日期：2026-10-31。這是凍結Google Android arm64客戶端0.43.3的有界只讀程式追查，見[獨立收據](../evidence/native-rog-end-route-0433-20261031.json)。本代理沒有讀取process、操作帳號、執行原生VM或修改既有模型。30個原函數完整bytes／雜湊、7個GOT relocation及36個指令錨點另存收據；未升格實服機制Verified。

## 敗北分支也會送RogEnd

正常結算的前提是`ClientInfoManager+0x15f4=0`，且`+0x15f0=15`。`CardBattleLayer::battleEndFinish`在`0x7cb848`建立`MessageRogEnd`，其command為1604。

Rog自己的結果分支位於`0x7cbc18`之後：`0x7cbc1c`呼叫`isPlayerDownWin`，`0x7cbc24`把0／1寫入message的`+0x22`。只有勝利但特殊條件未完成才改成2；三種結果共用`0x7cbc84 WebClient::send`。**沒有僅因玩家敗北而跳過send的分支。** `message+0x24`另從`Client+0x1604`取得，不能混作勝負欄位。

先前探索訊息曾把鄰近另一mode的`0x7cb930`誤列為Rog結果位置；正確Rog callsite是上述`0x7cbc1c／24／84`。原初稿與更正記錄保留，沒有用錯誤位置作本版依據。

`onWebRogEnd`在response結果碼0時，才於`0x7d2bb4`呼叫`RogInfo::operator=`，將response的`+0x1e8`整體置換`Client+0xfb8`，之後播放結果動畫。非0結果碼另有錯誤處理，不能當成已成功更新。由於沒有該場網路／回調軌跡，目前仍不知道第一場是否發送、送達或成功接收End。

## 共用旗標與試打不能混稱

`battleEndFinish`先於`0x7ca2f0`讀取`Client+0x15f4`；非0時只呼叫`playBattleEndEffect`後離開，跳過整段mode結算request。因此這個原始值確實影響是否派送，但沒有當場採樣就不能套到某次戰鬥。

共享`battleStart`也先檢查同一欄位：0才依`+0x15f0`派送Start；非0且非3走`battleReplayStart`，3離開此Start派送。正常RogStart在`0x7baed8`建立，故「已走正常RogStart，但從開始到結算始終殘留非0」不符合這個入口，除非另有後續writer或不同路徑。

DailyBoss試打確認`0x9177a0`呼叫`setCurrentBattleType(7)`；Rog挑戰呼叫同setter寫15。setter只寫`+0x15f0`並保存lastBattleType，不清除／寫入`+0x15f4`；RogStart成功函數也未見直接寫該欄。**本批沒有把Boss試打綁成`+0x15f4`非0的來源。**

本凍結ELF的直接立即offset掃描找到以下9處store：

| callsite | 值 | 來源 |
| --- | --- | --- |
| `0x6f8fb8` | 1 | `LoginLayer::enterGame`的條件Replay載入分支 |
| `0x75db18` | 0 | `ClientInfoManager`建構 |
| `0x771b5c` | 1 | 未命名成功回調區域；不沿用objdump前一個destructor thunk的誤導標籤 |
| `0x7ac268` | 2 | Config Replay按鈕 |
| `0x7b386c` | 0 | `battleReplayEnd`共同返回清除 |
| `0x8f2c20` | 2 | EntireCompete Replay按鈕 |
| `0x8f7e34` | 2 | Compete Replay按鈕 |
| `0x91e22c` | 2 | Replay按鈕 |
| `0x952e30` | 2 | Scene Replay按鈕 |

這是已找到的直接store，沒有證明所有間接寫入、其他binary或熱更新均不存在。數值3的writer未在此掃描閉合，欄位仍稱`aux_route_raw`，不以「試打旗標」命名。

## 回頁會要求Get，但相等快取不能證明server結果

普通結果動畫排程`startRewardMessage`。其reward callback在mode15要求`UICommon.enterLayer(3,112,...)`，由`LoginScene`處理頁面切換。真正執行`RogLayer::onEnter`時，會於`0x93e110`建立RogGet、`0x93e160`送出；成功回調在`0x93e29c`整體置換RogInfo後重畫頁面。這是程式時序，不是該場callback已成功的實測紀錄。

既有公開快取`deckv2001`與`postfight001`的state全等。根代理後來重新進入Rog頁，先於14:15:17.950507至14:15:18.661787 UTC採集`reentered001`，公開state仍與前兩份全等；再於14:17:32.821676至14:17:33.316434 UTC採到目前`mode_raw=15／aux_route_raw=0`，雙讀相等、helper驗證及關閉完成。這份現在值不能回推第一戰Start／End時的旗標，也不能證明原End未送或server未改。三次快取均只是穩定client cache/view，沒有已證server-loaded flag。

可繼續收集的缺口是當次Start／End選擇值、實際End發送／response結果碼與內容，以及成功Get前後的有源上下文。敗北跨層轉移、重試／重置要求與費用仍未知；不由說明文字或相等快取改寫狀態。
