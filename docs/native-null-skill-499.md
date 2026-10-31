# 兩個Prototype499技能：已證路由與仍未知的用途

日期：2026-10-31。這是**唯讀離線分類**，沒有重跑工廠矩陣、啟動原生VM、讀取實機或操作帳號。使用Google `0.43.3/102`凍結ELF（SHA `31ee9c66…c0a1e4a`）及原包／更新快取候選兩份52表，來源各自保留。

結論：**1145與1146仍為用途／producer Unknown**。本批新增了真正的原生ID排除consumer，但尚未證明完整非戰鬥、獎勵或placeholder產生路徑；不能補noop、標unused或宣告[驗收契約C](full-model-contract.md#完整模型的驗收門檻)通過。[新靜態證據](../evidence/native-null-skill-499-0433-20261031.json)保存原XML位置／bytes hash、完整函數、指令與負證範圍。

## 目前有的來源

| SkillID | 兩份配置中的原文 | Prototype／原參數 |
| --- | --- | --- |
| 1145 | 名稱「随机？」；「随机获得1个四级铭文」 | 499／`[1,1]` |
| 1146 | 名稱「随机？」；「随机获得1个五级铭文」 | 499／`[1,1]` |

兩份CardSkill的來源分別是`/SkillRoot[1]/Skill[1145]`及`Skill[1146]`；兩列條件均空。文字可報告為原文，不能由「獲得」推成客戶端會給物品，也不能從相同的兩個參數自行還原四級／五級算法。

[既有能力收據](../evidence/native-capabilities-runtime-20261031.json)已真正建立全部4332個選定SkillID，其中這兩個工廠結果為null。本批只引用該次結果，沒有新VM執行。原[signed32更正](../evidence/native-capabilities-runtime-signed-v2-20261031.json)亦維持自己的派生範圍，不重標舊矩陣。

## 工廠null的真正型別資料流

`ConfigManager::createSkill`（`0xa3a214`）先以請求的SkillID找配置tree，取得node value `+0x28`；`getSkillConfig`（`0xa38754`）也返回同一value。工廠從該SkillConfig的`+0x4c`讀取Prototype，減1後索引跳表。499對應index498，`0xf172fa`的原始兩byte為`07 00`，跳至`0xa3a2b0`；此路保留null並返回，沒有建立效果物件。

這條證據有綁到SkillConfig.Prototype，不是看到數字499就當技能分支。null沒有提供可讀效果物件或參數執行證據，更沒有說明其它UI、獎勵或server路由如何處理它們。

## 新找到的1145／1146原生consumer

`ConfigManager::loadInscriptionConfig`（`0xa35254`）確實另有對這兩個ID的原生處理：

1. `Inscription.xml`的ID／Rare先存入InscriptionConfig，並放入具型別的map。
2. `0xa35724`讀map value的ID；先限1至2999，再於`0xa35734`計算`ID-1145`，以無號`<2`排除1145與1146。
3. 同路還檢查Rare4至8，將符合者放入五份候選vector，最後保存到ConfigManager `+0xc0/+0xc8`的map。
4. `getRogRandomInscription`（`0xa3bea0`）讀取同一候選map。本批沒有執行其隨機裝置或取樣。

**這是InscriptionConfig.ID的資料流，不是Prototype499比較，也不是產生1145／1146的producer。** 兩份現有Inscription與Rune表都沒有這兩個ID，因此本快照沒有可實際命中這個排除的表項。它支持「客戶端程式明確保留這兩個ID的候選排除」；「因此它們就是完整的隨機獎勵placeholder」仍只是未通過的推論。沒有把兩列加回配置或人工建立缺失表項。

## XML引用與generic文字consumer

兩份manifest各52表，共104個邏輯來源，逐項核原bytes後搜尋XML解碼後的屬性、text及tail中完整十進位token1145／1146。每份只有上表兩個自身ID定義，沒有其它字面命中。已知typed引用僅計Card／Skin的SkillID、銘文／符文技能槽及原生346／347／348的param2；這些在兩份快照對1145／1146均沒有引用。任意cost、關卡ID、字串偏移或其它參數同值不算SkillID引用。

全`.text`對`getSkillConfig`原入口／PLT的直接B／BL候選共21處。卡詳情、合成、造型、銘文／符文及`GeneralRewardInfo::getRewardName`確有generic文字查詢，例如RewardName從自身`+0x90`或`+0xc8`取ID後查SkillConfig名稱。但尚未找到1145／1146送入這些函數的真正來源；`InscriptionSprite::init`還先要求InscriptionConfig存在，這兩個ID在目前表中缺失。不能把generic consumer當兩ID已實際顯示、給獎或更新庫存的證據。

本批也保存一個偽線索：`EventReward::load`兩處`#0x1f3`其實用ADRP／ADD構造`rewardid`字串地址，沒有從SkillConfig讀Prototype。ExtraCard中`#0x47a`則是JSON key的rodata偏移，不是SkillID1146。這些數字命中均未算效果或引用。

既有快取有限根閉包外的213個ID仍維持原分類。拿**同一快取集合**對照原包時，原包另有Card46 `Skills_5`第6列引用6001；快取的已知typed圖對該集合則無引用。這個版本差異再次說明，213不能跨版本統稱unused；其餘211個ID本批沒有做完整producer審計。

## 負證界線與下一個可驗證缺口

字面掃描與直接call候選都不是完整程式資料流。指令掃描只列對齊ADD／SUB immediate、MOVZ及指定B／BL形式，甚至可能把資料解成指令；沒有排除以其它常數形成範圍、計算ID、inline／間接查詢、歷史資源、未取得的server輸入或動態來源。

仍需取得一條**真正產生1145／1146的來源**，將它送往有型別的Card技能、Inscription、獎勵或模式欄位，再追原生應用／庫存更新consumer；或者找到足以證明它們僅為歷史／保留項目的完整程式契約。現有null、文字、候選排除及無直接Card引用均不足以單獨完成分類。完整C仍未通過，正式129來源／226斷言／29Unknown／6觀測不變，沒有新增配隊結論。
