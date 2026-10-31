# FirstBattle：原始XML的Card生成器與有條件初始場面

正式實作是 `sanguo.native_firstbattle.NativeFirstBattle`；[來源模型](../models/native-firstbattle-source-0433-v1.json)與[原批QA收據](../evidence/native-firstbattle-source-0433-20261101.json)保留原生執行時期的來源、雜湊與範圍。程式從已審草稿逐byte提升，沒有因路徑改名新增原生執行；收據的 `draft_native_firstbattle_sha256` 沿用原鍵，值亦不變。歷史來源索引仍指向原批保存位置，不代表已由新路徑重跑。

2026-11-01。這次找到並執行一條真正client XML→Card來源鏈：`LoginLayer.enterGame → BattleReplay.load → loadPlayerInfo → Card::Card／makeInfo`。兩個指定manifest的`FirstBattle.xml`均完成原生解析、完整來源回查及checkpoint重播，另接通明示條件的原生初始場面。它是`encounter:FirstBattle:/Replay[1]`這一類配置Replay，**不是972個legacy CardLevelInfo的server producer**，沒有解除它們的阻擋。

## 真caller與原始false返回

完整`LoginLayer.enterGame`（`0x6f8d54`）在Client `+0x168`為0的分支寫該欄為1，亦寫`+0x15f4=1`。`0x6f8fc4…0x6f8fe0`把原literal `config/FirstBattle.xml`交給Client `+0x1908`的BattleReplay，隨後完全沒有檢查W0返回，便走`UICommon.enterLayer`。這裡只保留已見的欄位與控制流，不替`+168`發明完整server狀態語義。

原`BattleReplay.load`（`0x9d0460`）依次讀Player1、Player2、RandInfo、SpecialInfo、ListStr。現有XML**沒有ListStr**；原`loadListStrategy(null)`先清空原命令list再回false，導致最外load回0，但此前兩BP、Card、tape和Special已寫入。這次兩版本／兩次CP都實測原返回0；沒有補XML節點、攔截函數返回或改成native true。

所以這個adapter不以「布林成功」描述該原函數，而是在固定原XML／函數指紋及逐欄回查下，回報「已取得這條真正caller所使用的來源狀態，原返回仍0」。任意early false、缺卡、未知輸入或欄位不符仍拒絕。不能把這個特例推成所有native loader的false都可忽略。

## 從XML到原生Card

Player1對應第一個BP，Player2第二個BP；BP步長`0x68`。名字為配置中的劇情名稱，沒有讀取帳號或process。

| XML欄／來源 | 原生欄位 | 這份原文的值 |
| --- | --- | --- |
| Player.name | BP的原std::string | 黑幫聯軍／董胖聯軍的原簡中文字串 |
| level／icon／HP | BP `+1c/+20/+24` | 60／109或600／25000 |
| StrategyID／StrategyLevel | BP `+38/+3c` | 1／2，各60級 |
| StrategyStartTurn缺欄 | 原IntAttribute明示預設0→BP `+28` | 0；不是主機補值 |
| Card.id／level／star | 原Card.makeInfo六欄的前3個 | 603／60／5 |
| inscription／rune／skin缺欄 | 原IntAttribute明示預設0→makeInfo後3個 | 各0；這個真正producer有讀rune，與legacy四欄loader不同 |

`Card::Card`（`0x9d2a7c`）清零原物件前60B；`makeInfo`（`0x9d2aa4`）按Config查ID，寫六欄、將星級限制在該模板maxstar，並以原getter算AT／HP後作`int32→float32`保存。不是從XML任意填runtime AT／HP。這份來源原生回查Card14得到603、Lv60★5、AT1200、HP7500，其餘已知欄為原ctor／makeInfo產生的值；`getMaxLevel=20`不表示這張type3劇情卡要按普通玩家養成上限改成20級。

Card `+3a`另以原u16回讀；尾4B不命名為padding，也不宣稱語義已還原。有條件初始化前，原生來源向量到`initPlayers`的**內部64B複製**另逐byte核對，這不是從wire或JSON重建任意live物件尾部。

## Special與亂數來源

原Special載入Dialog21000、7個ExtraCard及空VictoryCondition。`down=false`三張600／601／602，`down=true`四張604／605／606／607，全部Lv60；602、607為★4，其餘★5。原native descriptor載入與原logic的Special consumer均回查，沒有主機另外生成一份重複Extra。

RandInfo是XML明文256個byte，原`loadRandomInfo`逐個讀`r.v`並存byte。兩個新Replay的position均0；這條流程沒有把libc rand／srand或Python seed充當生成器，也沒有聲稱這份固定帶代表一般關卡分布。DateTime八個short在新原物件均0，只是此配置來源狀態，並非實服日期。

## 可執行的有條件初始化

[正式adapter](../src/sanguo/native_firstbattle.py)只接受兩份已審manifest與同一FirstBattle原文SHA。它先由原XML建立Card，之後可顯式選擇：

```python
from sanguo.native_firstbattle import NativeFirstBattle

# engine 是已載入八張戰鬥配置表的 NativeFirstBattle 實例。
source = engine.load_configured_firstbattle()
initial = engine.initialize_configured_firstbattle(
    source["id"], route="conditional_ordinary_false_stats",
    max_native_turns=80,
    command_policy="preserve_original_empty_list_native_default",
)
```

這是**有條件的普通false-stats core bootstrap**；不是宣稱完整首次登入UI分流已重現。兩個原Player ctor的W3實測均0。完整原BP、Card14和原64B向量、Special及source tape送入既有凍結後端；沒有手寫BattleCard數值、iterator、技能旗標或移除原技能。

兩版本原初始state均為turn0／phase0／down，城牆各25000，玩家場上604–607四張、敵方場上600–602三張與牌庫603一張，手牌／墓地空；兵法1／2各Lv60，gate0、空命令沒有開command mode，RNGposition0。原603出生AT／HP／maxHP為1200／7500／7500。兩次完整初始化回傳及所有父層回查由CP精確重播。

首次登入的實際Replay selector、UI Auto／manual教學政策、Dialog如何暫停或引導玩家、玩家後續兵法命令沒有在本批執行；max80是明示core條件，不能標為已實讀教學戰上限。這些影響完整首戰流程，必須另外閉合。此批沒有任何battle microstep或終局、積分或勝負結論。

## 原生執行與剩餘域

原parser批共兩版本、4次load（含2次CP）；新adapter批另2次load、4次有條件初始化（含2次CP）。每版本3個負例分別拒絕冒稱actual UI路由、bool型maxTurn與force-auto政策，回報failed closed並由同owner checkpoint恢復。兩輪prereg、source版本、raw與凍結core指紋全部保留；舊parser結果不回標成新adapter執行。

已閉合的是**這份指定XML的真client Card producer及明示條件出生場面**。972關的最終server生成、270個未消費rune卡位、ordinary request／response同場關聯與初始化抽樣歷史仍未知。不同來源語法不能互相補值：這裡的`inscription`／`rune`原生預設0，不替legacy的`ins`或server Card缺欄提供默認。沒有修改frozen core、正式data、既有coverage、UI、帳號或Git。
