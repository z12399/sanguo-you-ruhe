# 完整玩家Card JSON的原生初始化

日期：2026-10-31。使用凍結Google Android 0.43.3／102的同一份ELF，配置另以Google更新快取候選manifest明示綁定。這是客戶端原生執行證據，沒有升格實戰`Verified`，也不證明伺服器接受、所有權或模式攜帶合法。

[NativePlayerBattle](../src/sanguo/native_player.py)將完整Card JSON送進原生RapidJSON，再執行原來的`Card::parseFromJson`。它保留六欄`makeInfo`沒有承載的升階、經驗與其他實例欄位，產生可交給既有原生戰鬥後端的真正Card物件。[機器可讀證據](../evidence/native-player-initialization-0433-20261031.json)保存函式雜湊、欄位位置、失敗探查與成功測試索引。

## 輸入契約與原生路徑

必須明示以下14個鍵；缺鍵、未知鍵、布林代替整數、非有限浮點與不支援的範圍均拒絕。沒有代填level、evolve、銘文、符文或造型。以下偏移是原生Card物件的位置，不是手工建立JSON Value的ABI。

| JSON鍵 | Card偏移 | 原生儲存型別 |
| --- | --- | --- |
| uid | `0x00` | unsigned64 |
| id | `0x08` | signed32 |
| attack | `0x0c` | float32 |
| hp | `0x10` | float32 |
| level | `0x14` | signed32 |
| exp | `0x18` | signed32 |
| stars | `0x1c` | signed32 |
| bless | `0x20` | signed32 |
| inscription | `0x24` | signed32，技能ID |
| rune | `0x28` | signed32，技能ID |
| skin | `0x2c` | signed32，造型ID |
| evolve | `0x30` | signed32 |
| lucky | `0x34` | signed32 |
| locked | `0x38` | unsigned16，輸入為整數 |

原生`CCComAttribute` constructor（`0xaf6a68`）建立其真正RapidJSON Document。原生`parse`（`0xaf8674`）透過FileUtils讀取已登記的JSON bytes，呼叫原生`GenericDocument::ParseStream`（`0x9cbb20`），再以該Document執行`Card::parseFromJson`（`0x9d40d8`）。最後逐欄讀回核對並呼叫原生Document擁有者的destructor。Python沒有偽造RapidJSON成員、型別旗標、Value或allocator。

新的subclass只擴充已明示的IO／libc邊界：XML仍限manifest內的`rb`讀取，JSON只接受本次登記的內容定址bytes與原生`r`模式；沒有讀任意主機路徑。RapidJSON實際使用的`memcmp`及`realloc`提供有界標準操作，未知／已釋放指標與超限請求失敗即停止。原始技能、Card parser與BattleCard constructor均未覆寫；凍結`native_battle.py`／`native_oracle.py`未修改。

## 普通戰鬥與帶入當下數值的差異

`Card::getMaxLevel`直接讀evolve，以32位元計算`20 + 10 * evolve`。這只是客戶端公式；養成上限與裝備條件須另用[LoadoutModel](native-loadout-legality.md)檢查。

普通`BattleCard(Card const&, false)`會保留level、stars、inscription、rune、skin、exp與evolve，但AT／HP取Card的原生配置getter。JSON中的attack／hp不會因此被當成普通戰鬥的出生數值。`BattleCard(..., true)`才把這兩個float32向0截斷後寫入currentAT／currentHP，maxHP與baseHP仍由原生配置getter產生。新API只把true模式作明示檢視；完整普通對局沿用原來false模式，未猜測遠征等上游模式選擇。

人工Card1、70級、5星、evolve5、attack123.5、hp4567.75的原生結果為：普通模式AT1073／HP6850／maxHP6850；true模式currentAT123／currentHP4567／maxHP6850。這些是指定配置下的原生回傳，不是替真實玩家補數值。測試也核對銘文／符文、造型、實際技能向量，以及完整對局初始化後的evolve／exp。

## 使用方式與證據界線

```python
battle = NativePlayerBattle(library, repo, manifest=RUNTIME_MANIFEST)
battle.load_combat_config()
card = battle.create_player_card(full_fourteen_fields, input_source={
    "kind": "synthetic",
    "description": "完整人工fixture，不代表玩家持有。",
})
ordinary = battle.inspect_player_battle_card(card, use_runtime_stats=False)
battle.initialize_battle([card], enemy_cards, tape=explicit_tape,
    max_turns=explicit_turn_limit, wall_hp=explicit_walls,
    strategies=explicit_strategies)
```

匿名持有快照須由呼叫端先將原UID替換成匿名ordinal，並以`kind='anonymized_player_snapshot'`、`anonymized_uid=True`及來源說明明示。模組不讀帳號，不收憑證，也不聲稱自行完成匿名化；收據依實際來源標記是否使用帳號衍生資料。人工對照只更換uid後，原生BattleCard數值與技能完全相同；此項證據不推論其他遊戲系統是否使用UID。

所有原生小查與測試先使用完整人工資料；公開證據只保存這些fixture。已完成普通完整對局及同一checkpoint重播，逐快照相等。原始失敗探查保留在`outputs/native-player-20261031`，包括舊provider拒絕文字讀取，以及未提供`realloc`時原生parser明確停止。

`bless`、`lucky`、`locked`逐欄保留，但不從名稱捏造養成效果。`Card+0x3a`保留constructor產生值並標示來源，未當帳號事實。完整玩家Card不能經既有六欄`addExtraCard`變成預置卡；該路徑會失去完整實例欄位，所以本模組直接阻擋。其他模式的JSON外層、真實擁有權、伺服器接受與完整玩家預置卡producer仍須各自閉合。
