# 配隊成本、普通編隊UI與魔王禁卡約束

日期：2026-10-31。[可執行模組](../src/sanguo/deck_constraints.py)與[回歸測試](../tests/test_deck_constraints.py)綁定凍結Google 0.43.3原生程式，包內與更新快取候選分別核對manifest；尚不判斷帳號持有或實服接受。

本輪發現並修正一個會使rare9銘文成本多算4的配置載入差異：[原始收據](../evidence/native-deck-constraints-0433-20261031.json)保留當時九值ABI案例及其結果；[新增loader查核](../evidence/native-deck-cost-loading-0433-20261031.json)明確supersedes其第九項數值綁定。原生loader只讀L1..L8，更新XML新增的L9=4沒有被消費，第九槽保留ELF靜態BSS初值0；建構子沒有明寫該槽為0。成本算法、UI預算、槽位與魔王禁令的既有證據不因此重寫。

## 卡牌統率成本

`Card::getCost 0x9d3268` 讀取原始 `CardBaseInfo.cost`，加上兩個裝備槽的費用：

```text
inscription_add = CommonConfig載入後陣列[Inscription.rare - 1]
rune_delta = CommonConfig.RuneCost[L(Rune.rare)]
若Rune的SkillConfig.Prototype == 507：rune_delta -= param0
cost = int32(int32(base_cost + inscription_add) + rune_delta)
```

空槽加0。銘文稀有度1–9、符文1–3對應原生載入後的陣列；超出原生分支範圍的稀有度費用為0，不能拿這個0當裝備合法證明。銘文有效陣列為 `[0,0,1,1,2,2,3,3,0]`，第九項由上述BSS與loader未寫入的證據決定，不能直接複製XML L9。模組要求正數裝備ID同時屬於相應裝備表及已解歧義SkillConfig。未知ID、錯槽與布林值不能悄悄變成免費裝備。

Proto507會使費用下降，原生沒有歸零下限。收據含Card4成本17、符文6711後14、符文6762後11；一個明示特殊模板配6762的原生成本為-5。這是算法邊界案例，不是宣稱該模板可由玩家取得或這套裝備可合法攜帶。等級、星數、evolve和造型不是這條成本getter的輸入；攜帶門檻另由[玩家配裝約束](native-loadout-legality.md)處理。

## 普通編隊UI的限制

`EditPlayerDeckNewLayer.showSelectLayer 0x86d96c` 從實際ClientInfoManager物件的 `+0x58` 讀成本上限。模組要求明示這個來源值，沒有固定200成本。`refresh 0x86b5b4` 從同物件 `+0x5c` 讀解鎖槽位，再以8為該UI的顯示上限；這不是固定6張，也不是戰鬥場上的5個位置。ExpConfig列有cost／slot，原生索引與UI顯示等級的映射未在本模組假定。

標準UI比對已選卡的 `CardConfig.ID`，禁止新增相同模板ID；不同UID不能因此繞過，卡名則不是比對鍵。這條規則只在呼叫者明示 `deck_context="standard_player_deck_ui"` 時啟用；未選模式的重複限制保持Unknown，不能套到所有模式。

選卡行為還有一個總和檢查容易漏掉的分支：

```text
remaining = int32(max_cost - max(0, int32(current_total - replaced_card_cost)))
candidate_cost <= remaining
```

負的剩餘牌組總成本不會使預算超過max_cost。因此，`assess` 可檢查指定牌組的總成本，`selection_check` 另計算新增／替換動作；只檢總和不足以重建選卡行為。兩者都保留 `player_legal=null`，通過已測條件時仍為partial。

## 有原生consumer的魔王禁卡

`BossShowInfo::load 0xa26a30` 將 `BossInfo/AbandonCard@id` 放入 `+0x68` 向量，`AbandonForce@id` 放入 `+0x80`。`BossShowInfoManager::checkDeck 0xa2827c` 對每張卡檢查模板ID及有效 `Card.getCountry`；空牌組亦返回false。DailyBoss／GuildBoss的正式與試打按鈕各有實際呼叫點，記於收據。

`boss_restrictions` 只接受所選manifest內明確的SpecialBossLevelInfo／GuildBossLevelInfo與BossInfo ID。例如1002／1012配置禁止36、65、72，不能把這個清單套到1005或其他模式。有效勢力會納入符文Proto503，額外勢力連攜Proto500不會改變 `Card.getCountry`。

SpecialForce與SpecialSex屬另外的效果資料，不是上述禁止向量。CardPool.Abandon用於隨機卡排除、NotCopyable用於複製限制，也不是已證實的通用玩家禁卡。CardGuide與Card.type不能替代持有或可取得證據。其他比武、遠征、地牢等限制未在本輪完成，仍保持Unknown。

## 原生差分的明確界線

原先在兩份配置分別跑13／16筆原生Card.getCost與Card.getCountry查詢，當時把完整XML九值陣列人工供給getter；這29筆仍是該明示ABI輸入下的原始結果，其中rare9項不能當原loader的有效數字。新增查核保留原資料、修正供值並重新比對。Card／Skill／Skin／Inscription／Rune仍由原生loader載入，Rune數字欄位另逐列回查。

[修正後重查收據](../evidence/native-deck-cost-recheck-0433-20261031.json)已實跑原29項與新增rare9＋Proto507組合，共30項均與純模型相符。原29項中只有快取候選Card4配銘文6620一項改變，原人工九值fixture的21改為loader有效供值的17；新增銘文6620＋符文6762案例為11。兩profile都回讀銘文陣列 `[0,0,1,1,2,2,3,3,0]`，並核第九槽於建構子前後為0。這是兩次全新隔離VM的原生getter差分，不是帳號配裝可用性證明。

**CommonConfig完整loader本輪沒有成功。** 它還解析不影響成本的ReplayBlock日期，進入DateTime與libc++ locale初始化；首次在pthread mutex邊界失敗，狹義單執行緒實驗之後又在newlocale失敗。兩次都未接受結果，最終模組沒有保留這些locale替代實作，也沒有宣稱完整CommonConfig載入通過。

修正後仍採明示的數字ABI案例：在全新隔離ELF驗證 `CommonConfig+0x6c` 的BSS初值為0，執行真CommonConfig建構子後再查仍為0；若非0則拒絕，不強制填0。只將loader真正消費的8個InscriptionCost及3個RuneCost整數放入已還原的 `+0x4c`／`+0xe8` 固定陣列，第九項完全不寫，最後回讀9／3項。原生getter程式碼沒有override。這驗證成本算法與loader有效數字的綁定，不能升格為整個CommonConfig／日期parser已支援，也不能用來解除一般原生戰鬥的八表門檻。

## API例子

```python
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.deck_constraints import DeckConstraints

model = DeckConstraints(GameCatalog(RUNTIME_MANIFEST))
model.card_cost({"card_id": 4, "inscription_skill_id": 0, "rune_skill_id": 6762})

# source需指向真的截圖／唯讀欄位收據；此處僅示範條件性人工輸入。
caps = {"kind": "explicit_client_player_limits", "max_cost": 38,
        "card_slots": 3, "input_source": "synthetic example"}
deck = [{"instance_id": "fixture-a", "card_id": 1,
         "inscription_skill_id": 0, "rune_skill_id": 0}]
model.assess(deck, client_limits=caps, deck_context="standard_player_deck_ui")
```

缺少client_limits時，上限檢查為Unknown；缺少明示模式時，不補通用模式禁卡。要提供玩家組合建議，仍須結合實卡初始化、配裝門檻、庫存數量、模式實際選擇及實戰校準，不能只依成本通過便宣布可用。
