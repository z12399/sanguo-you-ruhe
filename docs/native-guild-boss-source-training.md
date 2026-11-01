# 軍團邪神：一次來源訓練的開戰前預註冊

這批只固定 Google 國際客戶端0.43.3／102、凍結 ARM64來源的一次 Guild challenge 訓練預測與採集來源。它還沒有新戰鬥、實讀或原生運行結果。[機器預註冊](../models/guild-boss-source-training-prereg-20261101-v1.json)、[完整來源封存](../evidence/native-guild-boss-source-training-sourcearchive-20261101.json)與[原獨立READY](../evidence/native-guild-boss-source-training-readiness-20261101.json)須由root正式提升、推送並完整回讀後，才可進入下列一次操作。此候選包本身尚未完成這些步驟。

## 三層授權與一次操作

Root的任務訊息轉述使用者已授權一次正常軍團邪神挑戰。獨立 `READY_SOURCE_TRAINING_CAPTURE_ONLY` 只接受已凍結collector的來源與安全保存邊界，不授權手動UI或native，也不能代替root最後核對。Root必須在公開預測固定後，正常查看當頁quote、剩餘次數及challenge入口，再依既有使用者授權決定開戰。先前「10次」只是root舊摘要；新quote、元寶或次數實付仍未知，不能先填扣1或0元寶。

本預註冊上限為一次正常手動Start、一次collector，固定 `entry_kind=challenge`、預期actual mode raw8。零自動retry、零追加Start、零native／VM。失敗保留原件並停止，不以另一場補成功。不新增Story、Rog、Query、正式規則或其他模式範圍；不得分解／熔鍊、改動既有銘文或真金付款。

## XML候選預測

兩份profile均引用同一份已凍結GuildBossLevelInfo原XML。候選1101的有序卡列為586／Lv80／5星，接四張587／Lv80／3星。Battle原欄為HP500000000、StrategyID5、StrategyLevel60、AI7；BossInfo原limitTurn40。完整原屬性、特效勢力順序與原XML／manifest雜湊保存在機器預註冊；沒有由中文名字猜CardID。

這些只是配置候選，不是當次active／server選擇、實收tuple、BP／城牆／卡牌目前HP或已觀測原生maxTurn。不能直接把40換80，也不能把HP500M填進原response。最終敵Card、技能與初始化狀態正是要檢驗的訓練目標，不能事後改列exogenous來宣稱預測命中。這是training，不是heldout、B逐關接受、G或完整focus closure。

## Root轉述的唯讀刷新時期

Root另報告正常返回／重入頁面後，「軍團邪神／張遼」當頁HP為131274920／500000000、剩餘10、自己的積分0、軍團積分12770246、40回合與蜀／群每張3%。這份是root觀察的安全文字projection；本候選作者沒有開啟、雜湊或視讀私圖，也沒有把projection冒作私圖的exactcanonical alias。原始觀測時間未由本作者獨立核對；來源原文與界線另封存在sourcearchive新增時期。

原先5e8／5e8屬refresh前舊畫面背景，不能當現行T或原response。XML的baseHP／Battle HP500M仍只是配置候選；新UI的131274920亦不固定成tuple第二值。Root說明同軍團其他成員可能改變當頁HP，本包不由此推導或驗證server公式。這次root報告的兩次返回／重入沒有Start或次數消耗，但真正challenge的費用與實扣仍未知；Start前仍須再核對最終quote，不能拿本次剩餘10當未來鎖定值。

## 本次可記錄的來源

Collector在同一180秒接受期限內，依序取得真正Replay及有根戰鬥投影；共用journal與完整joint fence涵蓋roots、headers、原碼、全部tapes／實際positions與原Card來源。原碼固定O_RDONLY通道，只針對既有研究AVD／package；沒有Start、hook、遊戲函數call或記憶體寫入介面。

私有journal先於transport建立。callback原返回bytes、短讀、錯型別、晚回或原異常metadata先保存，再驗證；底層helper短pread或host短frame若未交出payload，明示不可取得，不能冒稱保存了wire原bytes。Finally觀察本機stdin／stdout／socket與worker實際關閉，不只相信_closed；最多2秒close觀察寬限不接受逾時資料，也不宣稱remote helper已確認退出。私有journal flush／fsync／close及私有描述成功後才可exclusive寫公有projection；任何錯誤都不自動重試。

Replay的完整私有UID／side／slot與runtime pointer／zone清冊分開保留。相同模板候選的歧義維持，不用alias ordinal、相等數值或四張相同隨從強配唯一實例。公有來源只含去識別投影；private image、帳密、帳號／角色識別、原始媒體、私有journal及其內容hash留本機。

## 仍未閉合的原tuple與生命週期

原 `response(+14,+27c,+280)` 仍為null，native_ready保持false。`logic+2c`只能記為當前tracked consumed projection。Phase／turn為0、手牌／場上／墓地皆空仍不能證明它從未被覆寫：已存來源指出checkBossHp讀up另一個+c8 deque，constructor會把卡同時加入deck與該deque。這是有源條件反例，沒有聲稱本次已發生覆寫。

Guild callback先start、再processStartExtraCard，返回才saveReplay；fresh Replay不保證所有初始效果之前。三個覆寫者、setBossBattle setter、resetAttribute讀T／clamp順序、本次callback／Logic lifetime與實際初始技能路徑仍待另外閉合。不能拿current HP、HPBase、XML、舊cache或任意正值補原T；本包不提供complete consumed-state restore或可運行真戰適配器。

`observations_completed`只表示這次穩定來源保存；`source_training_screen_passed`另檢查mode、必要初窗、兩視圖完整RNG及私有清冊。即使通過，association仍false、original tuple仍null、native仍false。真實結果必須另有saved-result審核，不能拿source readiness或20項主機合成測試代替。

## 原文封存與exactcanonical alias

封存保存outputs來源、原callback blocker、lifecycle反證、outer各合成QA時期及獨立READY的完整UTF8原文。6個manifest source加21個dependencies為27次綁定，再加4個overlay依賴為31次；包含重複，不能說成31個獨立新源。既有formal來源保留完整file／bytes／SHA typedref，不重標其證據時期。

每個舊outputs位置有明確canonical JSON Pointer。只能用原file標籤、原bytes與原SHA找到唯一alias；將該UTF8文字原樣編碼後再核對長度／SHA。不得normalize換行、增刪BOM、重序列化JSON、僅按basename／大小或語意相同替代。模型另固定archive容器本身的bytes／SHA。原READY的正式副本必須與原件逐byte相同，manifest身分仍是7bd14919…73bdf，collector仍是5c864c06…acc71。

這是可攜來源封存，並非已將舊collector改成可從archive直接執行。Root實際CLI仍使用已審的原路徑與完整source preflight。原pending、失敗、13／17／20項測試時期及窄source限制完整保留，不回寫成新實讀或新成功。

原當頁快取的範圍仍見[GuildBoss來源](native-guild-boss-cache-source.md)；完整模式進度見[全模型](full-game-model.md)。本批不增加原server／實服、B、G、C或Query完成數。
