# 一般關卡 context 的配置來源身分

日期：2026-10-31。適用於 Google 國際包 `0.43.3/102` 的凍結 ELF，以及分開保存的原包與 2026-10-31 更新快取候選。這個純 Python 入口只將一般開戰 request 的已知 context 綁到配置身分，沒有生成敵卡、初始化或執行戰鬥。

```python
from sanguo.game_catalog import GameCatalog
from sanguo.ordinary_context import OrdinaryContextBinder

catalog = GameCatalog(repo_root=repo)
binder = OrdinaryContextBinder(catalog, snapshot="packaged_0433")
result = binder.bind(route=0, story_id=0, difficulty_index=0, opaque_u16=0)
```

快取候選須明示建立該 manifest 的 `GameCatalog`，再指定 `snapshot="runtime_cache_20261031"`。兩份 `LevelInfo.xml` 的原始 bytes／hash 不同，不合併版本。constructor 重新核對 manifest、XML、catalog 程式及[靜態來源收據](../evidence/native-legacy-encounter-producer-static-0433-20261031.json)，捕獲獨立來源快照；之後 bind 不宣稱檔案或伺服器仍為現行版本。輸出另含本 module 完整來源 SHA-256。

四個輸入均要求真正 `int`，拒絕 `bool`、float、字串與缺值。route 僅允許0；story_id 是 signed32 且須存在於 root 直屬 Story；difficulty_index 是 `Difficulty` sibling vector 的零基 ordinal，須在該 Story 的實際長度內。opaque_u16 僅驗0至65535並原樣保存，**未知語義，不命名為牌組編號**。

返回既有 `GameCatalog` 的 `encounter:LevelInfo:/Levels[1]/Story[n]/Difficulty[i+1]/Battle[1]`，連同 Story／Difficulty／Battle XPath、原 bytes 起訖、line／column、fragment hash及原屬性／子節點。沒有補 rune、skin、evolve、AT／HP 或任何 runtime Card 欄位；其它 SpecialInfo／Reward 子節點只是保留原值，不代表已執行。

兩份來源各有206個 root 直屬 Story、552個 Difficulty／Battle：28個 Story 有1個 Difficulty、10個有2個、168個有3個。第一個 Story id=0 的唯一 Difficulty 原文為 `level="1" value="1"`，對應 request index **0**；index1會拒絕。不能將 ordinal 換成 level／value。

原生來源鏈以 ELF SHA `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a` 為準：

- `LevelInfoManager.load` `0xa1d804` 只遍歷 root 直屬 `Story` sibling，將 `LevelInfo.load` 讀入的 id `+48` 作 map key。constructor `0xa22048` 的參數寫 `+54`，不能誤當 id。
- `LevelInfo.load` `0xa2216c` 依原 `Difficulty` sibling 順序 append 至 `+78` vector。
- `SceneDetailPopupLayer.onFight` `0x8d0a4c` 使用 sender 虛擬 getter `+0x240` 的結果，以實際 vector 長度檢界後索引，ordinal 寫 manager `+15d4`、id 寫 `+15d0`、battle type 設0。該虛擬 getter 名稱未還原，沒有將 callback 第二個 unsigned 參數當 index。
- `CardBattleLayer.battleStart` `0x7ba694` 的 route0 分支，將 manager `+15d0/+15d4` 寫 request `+24/+28`；manager `+1d8` 低16位寫 request `+20`。MessageBattleStart command100與2／4／4-byte writer／parser另有原函數證據；本入口不製造 wire header 或推定同一session。

詳細函數、來源指紋與正式純測試見[本批證據](../evidence/native-ordinary-context-0433-20261031.json)。原 ignored 草稿及第一輪靜態收據保持原 bytes；正式靜態副本亦逐 byte 相同，沒有把搬移當成新原生執行。

結果固定為 `identity_bound_only`，`runtime_cards_generated=false`、`execution_ready=false`、`server_producer_verified=false`。10項正式純測試通過，其中包含兩份來源各552個身分的逐項回查，核原 XML 描述符、片段位置／hash、版本分離、型別與範圍、缺失／重複節點、來源錯誤及輸出隔離；這是1104個來源身分回查，**不是1104場戰鬥，也不是552關已可執行**。對畸形 XML 的拒絕域刻意比 tinyxml2 一般整數轉換更窄，不宣稱原生對任意畸形配置也同樣失敗。

仍未知的項目包括 request+20 語義、request／response 同場來源關聯、真正 XML→runtime Card producer、rune與其它完整 Card 欄位、CardLevelInfo 的實際 rand 呼叫歷史、authoritative response tape／seed，以及目前帳號／模式合法性與伺服器適用性。既有 [response adapter](native-response-producer.md) 可接完整來源，context 綁定不能跨過這些缺口。既有 getCard 直接引用負證仍屬有界掃描，不排除間接或外部來源，不升格為 unused、noop 或 server-only。

本批沒有 VM、ADB、實機、Git操作或既有972關矩陣重跑，不改正式129來源／226斷言／29 Unknown／6觀測，也不提供配隊或勝率結論。
