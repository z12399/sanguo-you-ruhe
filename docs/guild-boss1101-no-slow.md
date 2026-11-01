# 夏侯霸抗緩步：首個端點與整隊真結果

2026-11-01。本頁依正常CLI的main＋coldCP終局，以及凍結分析器的1591項輸入、配對與小計核對整理。獨立複核未再執行原生程式，也未修改原raw、預註冊或判準；整批沒有新增登入或實戰。以下分列抗性端點、實際入場與整隊傷害差額。

## 首個query吻合，不是事後挑例

原down[4] pointer綁定 `guest-card-0005` 夏侯霸107。第一個符合候選形狀的是step163／UI7／event448：真caller7028／P63、原卡hand/state1、raw `nullptr,-1,63,false`，NoPassive明確為null pointer。沒有因結果或wait差跳到後例。

同一API內，3378／P230的onTrigger為event449→450，原skill／owner一致，active由0→1、executed仍0；query448→451隨後回boolfalse。實際handler排除stealth先早退的另一種false來源。原P63完整frame只包含query448，沒有後置230／240，也沒有fallback query。

step162／163各自guest-pointer map對回的metadata，均保存原有序技能3374／95、3378／230、62／205；唯一230／240為3378。`[11,63]`、空Condition與type11綁定凍結來源，沒有假稱在API當刻重讀全部runtime參數。這條負值query不dispatch231，不能歸因NoMagic／P231。

前一curve的手牌依序是董白153/wait5、夏侯霸107/wait2，與完整來源「signed最小wait／同值取deque首項」相容；本例沒有實測tie分支。query的before／return wait均2，但return在可能的+5之前，**不以這個相等本身證明免疫**。真active與bool端點，加上原false分支，才支持「這一次P63沒有呼changePrepareTurns(+5)」。既有observer沒有wait-store／selector hook，所有wait寫入仍非直接觀測。

## 確實進入第五個場位

第一次保存的原107 field快照在step232／UI9／slot4，當時我方五張field；wait0、current/max HP7570、AT1403。終局仍在slot4，五張field、一張hand、零grave；董白仍hand、wait132。這是新整卡與完整排程的實際結果，不是所有隊友免疫，也不是NoSlow單技能的隔離收益。

## 填了場位，王傷仍下降

正常main與coldCP各2204exec、皆UI40，完整gzip逐byte相同。原王pointer固定，從BASE entry／paired return／finalHP差獨立重算：

| 真caller路徑 | 原生存／輸出 | 夏侯霸整卡替換 | 差額 |
|---|---:|---:|---:|
| 原諸葛果155普通攻擊（各34筆） | 303526 | 257894 | −45632 |
| 護衛7023／C221分攤至原王 | 51980 | 62812 | +10832 |
| 呂布332／P60 | 23800 | 23800 | 0 |
| 7013／C342牆轉至原王 | 5698 | 5698 | 0 |
| 原王已知小計 | 385004 | 350204 | **−34800** |

C221增加10832，可沿真enclosing normal API再分為新107攻擊來源8960、原呂布來源額外1872。不是按傷害相等猜instance，也不因分攤handler的owner是敵護衛就排除王傷。原王護衛／牆與外層divine不雙算。

諸葛果實際儲存AT增幅7360→5840、終局9062→7542。3404／P331兩版各2筆合計+400；3399／P330由24筆+6960變20筆+5440。這些均為配對attackChange前後欄差，void函式的W0不作增攻量。

群療899／3389的穩態call由每frame4對象變5對象，新版各32個5對象frame；這是並存的機制見證，不能單以分母變化解釋全部降幅。初始native replay只改slot4整張持有卡的8個Card14欄位，其餘共同五卡、敵方、BP、tuple、Auto、上限與初始tape不變；成本123→115。這不是只開關3378，整卡、其他原技能、第五攻擊者與目標／排程均會改變。終局RNG游標218→122，保留原生消耗順序的差異，不另換seed重跑。兩版皆沒有dieCard／dieConjureCard entry，不能用死亡餵王解釋本批AT差。

| UI末原王已知小計 | 原生存／輸出 | 夏侯霸整卡替換 |
|---|---:|---:|
| 8 | 12332 | 12332 |
| 9 | 18508 | 18788 |
| 12 | 41388 | 41612 |
| 20 | 114996 | 112604 |
| 30 | 234532 | 219340 |
| 40 | 385004 | 350204 |

本批接受的是首個來源條件下3378抗P63端點，以及這個固定整卡方案的完整終局。沒有接受230／63全分支或所有RNG。原王小計仍是known candidate／positive-return量，certified gross與server積分公式保持Unknown；沒有拿新隊去擬合舊2116，也不以輸出下降改牌或重選事件。


## 可復刻的調度規則

[原完整來源規格](../models/guild-boss1101-no-slow-source-20261101-v1.json)另區分施法者NoMagic與目標NoPassive。7028先挑hand中signed wait最小者，平手保deque第一項；選好才檢抗性，抵抗後不改挑第二人。這是直接加wait的效果，並非等待五回合到期的異常狀態；免疫也不會把隊友已累積的wait清零。普通draw每次先tick既有手牌，普通summon只有wait≤0且field少於5才append；這兩函式路徑的五張限制不能泛成所有特殊召喚或server布陣合法性。

```mermaid
flowchart LR
  A[既有手牌等待值減1] --> B{等待值就緒且普通場位未滿}
  B -->|是| C[進場與入場技能]
  K[7028選最小等待手牌] --> G{負值控制gate}
  G -->|3378抗性成立| N[不加5且不改選別人]
  G -->|允許| W[等待值加5]
  W --> A
  C --> D[實際場上人數與攻擊排程]
  D --> E[群療分母與RNG消耗]
  E --> F[原王傷害曲線]
```

## 重跑輸入

此[情境](../models/guild-boss1101-no-slow-scenario-v1.json)仍保原兩零宣告，正常CLI負責派生6卡；完整[事前輸入與條件預測](../models/guild-boss1101-no-slow-preregistration-20261101-v1.json)不改原裝備。

```powershell
$env:PYTHONPATH = 'src'
python -m sanguo.guild_boss check --scenario models/guild-boss1101-no-slow-scenario-v1.json --lineup card47 card260 card192 card194 card206 card214
python -m sanguo.guild_boss run --scenario models/guild-boss1101-no-slow-scenario-v1.json --lineup card47 card260 card192 card194 card206 card214 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/guild-runs/no-slow-new001
```

正常指令main＋coldCP共耗137.09秒，原裝備與其他五卡、環境保持。原王條件估分為3384–3922，仍只是已知小計的有限投影，不是實服分數界限；未與舊2116擬合。原231,030,244B輸入／raw／journal完整保存於[索引](../evidence/guild-boss1101-mechanism-followup-preservation-20261101.json)，沒有為下降結果另換牌或seed。
