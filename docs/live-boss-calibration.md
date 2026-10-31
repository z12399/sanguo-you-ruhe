# 真實魔王試打與離線重建

2026-10-31，國際Google Android0.43.3／102、登入UI0.43.3.18、28區。此次新增的是可重建的實場輸入與局部校準，整個遊戲仍未完成驗收。

[匿名完整案例](../models/native-live-boss-trial001-20261031.json)保存雙側9張Card的14欄、初始256B亂數帶、兵法、SpecialInfo及實際記錄的下方兵法internalTurn `[5,11,17,23]`。上方三張起始卡為魔王592、卡2及卡1；召喚出來的兩張58與卡220各自保留戰鬥實例，沒有合併到起始牌組或玩家持有卡。

魔王位置0、初始HP十億與80個nativeTurn由有效戰鬥根及初始化欄位另行唯讀取得。原始response producer將相同HP欄傳給兩個覆寫參數；沒有拿XML baseHP替代實服當前HP。初始Replay在戰鬥中保留起始資料，結束後補全兵法施放清單；中途場面不當完整checkpoint。

## 比對結果

原生離線執行515個microstep終局，核心程式未因這場結果改寫。完整[證據收據](../evidence/live-boss-trial001-calibration-20261031.json)保留輸入、執行器版本、原始資料及失敗採集雜湊。

| 比對範圍 | 結果與限制 |
| --- | --- |
| 初期nativeTurn5／phase2，離線step23 | 所有解碼state完全相等：雙方城牆、牌庫／手牌／場上／墓地的有序位置、9張卡的全部已解碼欄位、phase／flags、亂數帶與位置。未解碼的技能、狀態及待處理佇列不在此等同聲明內 |
| 結束前後畫面序列 | 415秒的未遮擋畫面支持敵方5張卡AT／HP，420／425秒結算畫面支持UI第12回合、城牆538／9960329、我方場上空及剩餘手牌卡2，均與模型相容。結算視窗遮住部分卡值，不能合稱一個同時觀測到的完整終局狀態；也未取得終局完整內存快照 |
| 魔王HP | 模型int32為999916645，畫面為999916672；原生數字顯示consumer經float32轉換，此顯示投影吻合，不修改底層HP來迎合畫面 |
| 積分 | 畫面832×1.83，累積1524；模型原始淨HP差83355。伺服器回覆提供最終積分／倍率，UI反算base標籤；damage→pts公式未知，不能把83355直接稱UI積分 |

顯示與計分的原生consumer見[積分顯示](native-boss-score-display.md)。此例的召從、光環、傷害、死亡及兵法由原生運行，尚未把每個畫面事件逐項轉成獨立校準條件；也沒有一個未參與調整的第二場保留實戰。因此不將所有效果、所有關卡或正式Unknown規則一起升格為Verified。

## 重建同一份輸入

需要固定版本Unicorn／pyelftools及符合既有SHA的外部ELF，方法與[全模型執行](full-game-model.md)相同。下列API只離線運算：

```python
import json
from pathlib import Path
from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_replay import NativeReplayBattle

repo = Path.cwd()
case = json.loads((repo / "models/native-live-boss-trial001-20261031.json").read_text(encoding="utf-8"))
battle = NativeReplayBattle(library_path, repo, manifest=RUNTIME_MANIFEST)
battle.load_combat_config()
prepared = case["input"]
parsed = battle.parse_replay_json(prepared["native_replay_json"],
    excluded_fields=prepared["excluded_fields"], input_source=prepared["input_source"])
initialization = case["initialization"]
battle.initialize_from_replay(parsed["id"], **initialization,
    input_source=prepared["input_source"])
result = battle.run(max_steps=20000)
```

來源未支援欄位明示為0才可重建；不是以預設值掩蓋未知。原始錄影599.767756秒、完整開戰至結局保留本機；解碼exit0並有7個輸出DTS警告，沒有聲稱時間戳完全乾淨。已檢視確認窗、戰鬥與結算及選定原尺寸畫面，未逐幀人工審完整600秒。

## 帳號資源及拒絕結果

本場確認窗為第1次試打、0元寶；前後元寶8075、正式挑戰10不變，試打20→19。沒有分解卡牌、改動既有銘文或真金購買。原始含角色識別的畫面不進Git，公開案例使用本地ordinal及匿名名稱。

中途採集因場面變動回傳torn，後續讀初始化上下文時根已切換而拒絕；兩者不納入有效state。較早慢速讀取、原成本fixture與NaN假成功亦各保留來源／失敗記錄，不能用後來成功結果覆蓋。

本批完整輸入模組、測試版本及獨立審核彙整於[接續整合收據](../evidence/full-model-live-inputs-20261031.json)；它明示全遊戲目標仍在進行，沒有因本場相容就結束驗收。

## 第二場：先固定條件預測，再恢復Auto

[第二場預登記與原預測](../evidence/live-boss-trial002-preregistration-20261031.json)保持不改，結果另存[獨立驗證收據](../evidence/live-boss-trial002-validation-20261031.json)。這場使用同一既有牌組、另一份真實亂數帶；在進場後取得初始Card／tape／魔王tuple，於手動暫停時以原模型完成預測，之後才恢復Auto。不是進場前猜伺服器亂數。

時間鏈為11:58:55 UTC預登記、12:01:38輸入就緒、12:01:44.356預測完成；獨立抽查錄影100秒仍手動、120秒已Auto，`df51168`於12:04:39同步，而350秒仍在UI第18回合。錄影與host-before-launch只建立時間下界，沒有補造精確點擊時間。預測先於Auto與結局，模型、參數及亂數帶都未為通過結果調整。

| 預測項 | 實場對照 |
| --- | --- |
| UI第19回合；模型nativeTurn38 | UI19吻合，未直接取得終局nativeTurn |
| 城牆0／9960329 | 結算畫面吻合 |
| 下方兵法internalTurn5、11、17、23、29、35 | 結束後保存的完整command list逐項吻合 |
| 呂布AT7870／HP20506；敵方5卡AT／HP及手牌 | 原尺寸361.8秒畫面與forecast對照吻合；魔王int32 HP999568623按原顯示路徑為999568640 |
| 不預測server積分 | 另記畫面4312／1.83／7892；damage→pts仍未知 |

原模型共1074個microstep；這是軟體執行數，不稱實服逐微步均已觀測。初期另比對雙側9卡的10個共同欄位、區域順序、城牆及亂數位置；原trace未包含wait／base／evolve等全部decoder欄，所以此場不聲稱初期完整decoder state全等。終局沒有完整live memory、RNG／狀態／佇列或maxHP實測。

原forecast只列field deque，沒有讀原生position。終局畫面的呂布在第2格，後續[位置證據](../evidence/native-live-position-layout-0433-20261031.json)確認死亡會先縮排deque，EndPhase才重編position；城牆在phase4歸零可提前結束。新增v3 observer後，另作**事後**同輸入重跑，原1074步完整trace相等，讀到呂布deque index0、position1。這解釋畫面，但不回填為原先已驗證的站位預測。

第二場確認窗同為0元寶，試打19→18；兩場累計元寶8075及正式次數10不變，未改既有卡／銘文。錄影599.901689秒完整保存；decode exit0有1637行輸出DTS警告及10行重複摘要，原警告與第一次分類器失敗均保留，未稱時間戳乾淨。各批共同剩餘範圍與來源見[接續整合收據](../evidence/full-model-coverage-holdout-20261031.json)。
