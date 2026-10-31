# 豪氣：完整選定域的正式可讀規格

兩個固定manifest各4個原始定義176／2200／3221／6756，已通過12項獨立完整語義審核。正式[規格](../models/prototype240-readable-spec-0433-v1.json)、[完整審核](../evidence/native-prototype240-full-selected-review-20261101.json)及[接受metadata差分](../evidence/native-prototype240-accepted-delta-review-20261101.json)分開保存；它只增加一個已接受族，不宣告全遊戲／實服或帳號裝備合法性。

豪氣在同步onTrigger設active後便參與原gate抵抗，延後exec只更新顯示；NoPassive正值、非負傷害路徑及明示bypass各有不同分支。原包／更新快取的吸攻與吞噬旁路差異見下方原規格。18個合格主案例與4次config checkpoint重播分開於6個前置反例；既有180格／8終局不改成新跑。

下方011原文完整保留作者當時接受／尚未提升formal的歷史狀態，內部009 pending也只屬舊截點。原始矩陣／trace／CP仍以本機source索引保存，不宣稱已全部附Git；這份正式文件不要求使用者去完成操作或驗收。

<details>
<summary>作者接受版011全文（原bytes，含接受前009歷史）</summary>

# Prototype240豪氣：固定selected4已獨立完整接受

兩manifest各4個原始定義、12criteria經model_search真正full-selected裁定接受。source spec011只更新接受metadata；009的raw rows、算法、參數、原生input/output／計數都不改。root指定immutable-v4 081c為基底，只240衍生為5/125，其他124包含55／206／207／64及schema/global逐值不變。此版仍在ignored，尚未改formal/current；原009／010保留原bytes，沒有新VM／UI／Git。

獨立peer：`outputs/prototype240-peer-20261101/independent-full-selected-review001.public.json`，SHA5543785c53cf4ae24699243dbca7042dd1d0acd62ddab50a7bd00469779f1b8d。只接受本族，不升其他族、正式29Unknown、實服或全C／A-H。

<details>
<summary>接受前009原文（完整原bytes，pending句屬當時狀態）</summary>

# Prototype240 豪氣：完整選定域候選009

兩個固定manifest各4列：176、2200、3221、6756，所有params／Condition／ConditionStar／Summon均空。3221的空Name／Description保留，NE仍為豪气，沒有把空文字轉noop。本稿等待獨立12項完整語義裁定，尚未增加125族主底帳分子。

來源：`prototype240-spec009.public.json`、`prototype240-matrix009.public.json`及原始來源ref；所有原包／快取row的attributes、有序children原樣並列，沒有為query去重或換schema。

## 可重現的作用算法

豪氣是接收端詢問的type11被動。它沒有安裝Card永久免疫bit；也沒有自己的傷害、百分比、命中或持續回合參數。原constructor設定Prototype240、priority200、非magic、counter99999，88／89初始false。

接收端先處理stealth>0（直接false）及NoPassive8正值（直接true），這兩種短路沒有查詢豪氣。之後按incoming signed32的符號分流：非負值排除240；負值只納入230，以及bypass=false的240。負值分支逐項更新allowed=!active88並走到結尾，不能替換為any短路。這個bypass只略240，不保證穿過230、天罡340等其他層。

原triggerPassiveSkill同步呼240.onTrigger，真正返回LR9d8b1c。240把來源Card*保存，清重建目標list為自己owner，呼checkSkillCondition；4個選定定義空條件都成功。**共用condition方法把counter+10置0**，然後240把88置true；它本體不以counter0阻止下一次查詢。接收端當下即讀88作抵抗，type11的exec稍後才由原queue排程；24B exec只設89並在88true時播放名稱。因此『exec尚未跑』不能推豪氣未生效，空參數／小exec也不是noop。

同一張13上原176＋人工slot2200／6756的3個獨立240都被查詢、各自入queue，另64上的3221也真查詢。這是人工輸入的機制實驗，不表示雙裝備是否合法或玩家已持有。

## 原caller、旁路與版本

18個直接gate site／17個完整caller、typed PLT/GOT與相符relocation均保存。這是已識別的原生路徑與參數契約，不宣稱已窮盡假想任意函式指標／server程式。

| 原caller族 | 原參數 | 原包／快取selected域 | 新真caller證據 |
| --- | --- | --- | --- |
| 14 斬殺 | p3==1略240 | 各45列，4141–4145 true，其餘40 false | 267 false：gate0且無execute；4141 true：gate1後進execute |
| 85 吸攻 | p6==1略240 | 原包55全false；快取56中4126–4130 true | 同4126原包擋，快取允許；有限格target AT1060→976，source1493→1577 |
| 91 弱值斬殺 | p2==1略240 | 各7列全false，無selected true | 原碼不可達true，不改params造案例 |
| 96 吞噬 | 有p7且==1略240 | 原包81全缺p7→false；快取81中4191–4200 true | 4191實際選己方另一卡；舊擋、新允許後到execute |

85／4126另有p5 100000→10000版本差異，本格原計算84低於兩cap；不把此結果外推所有85數值。4191 p3=2／p6=1是己方選另一卡，不能按名字猜敵方或替換成新params。

非負1200真magic接收gate不呼240並允許後續傷害。checked／unchecked／direct及真正Stun、Wound332、Curse336的原180格／8終局沿既有正式互動批，不回標新跑；後兩者真caller用unchecked，所以不能把豪氣說成一切異常的通用保護。

## 身分、離場與再入場

240目標是自己owner；incoming Card*可為null。原65兩個magic selector排除magic14=false的240，因此沒有捏造65複製豪氣的例子。原100化身則真正重建新13／新176／新up owner，constructor的88false、counter99999與沒有源Curse7均有回查，之後新的240自行抵抗。100不是把原技能物件搬走。

原dieCard→reviveCard保留同Card／普通技能物件；reset把counter設99999，88／89可保留。自然再入場後空條件再把counter置0／88置true並擋下。真正SendBack的首次Active11及BattlePlayer.sendBackCard二次gate在NoPassive正值時都允許；原reset清狀態、放牌庫前端，之後同卡自然再入場又會抵抗。NoPassive不是把豪氣從技能vector刪除，普通Affliction清除也不等於移除這個技能。

NoPassive1000不是1000回合。原NoPassive.exec只有`mov w0,#1;ret`；common execNoEffectAffliction見true後呼D0並清slot。早給NoPassive而source仍待命的兩格已自然消失，保留為前置反例；後續只把原API準備移到source自然入場／首次主動前，沒有改wait、flags或技能。

## 新證據與保留反例

新原生總共28個完整終局：18個符合oracle的主案例、4個load-config checkpoint完整重播（原始結果逐結構相等），以及6個已終局但前置不足的反例。CP在八表載入後／初始化前，不是有pending queue的中途CP。原180格／8終局另留舊epoch。

| profile | 合格案例 | microsteps |
| --- | --- | --- |
| cache | four-IDs-queue-and-same-instance-reentry | 112 |
| cache | true100-new-owner-fresh240 | 112 |
| cache | true11-first-sendback-gate-blocked | 350 |
| cache | true14-param3-false | 61 |
| cache | true14-param3-true | 24 |
| cache | true60-nonnegative-magic-skips240 | 52 |
| cache | true85-original-versioned-param6 | 89 |
| packaged | four-IDs-queue-and-same-instance-reentry | 112 |
| packaged | true100-new-owner-fresh240 | 112 |
| packaged | true11-first-sendback-gate-blocked | 350 |
| packaged | true14-param3-false | 61 |
| packaged | true14-param3-true | 24 |
| packaged | true60-nonnegative-magic-skips240 | 52 |
| packaged | true85-original-versioned-param6 | 92 |
| cache | true11-two-gates-late-original-NoPassive | 293 |
| packaged | true11-two-gates-late-original-NoPassive | 293 |
| cache | true96-actual-ready-ally-via-original-extraCard | 81 |
| packaged | true96-actual-ready-ally-via-original-extraCard | 68 |

6個前置反例各2版：4191只有敵方target；13雖先抽卻比4更晚入場；NoPassive在source待命期間就被原tick消除。最後只以原addExtraCard預置己方13、4仍從原deck自然入場取得96真caller。沒有手改state／wait來湊觸發。

純檢查器006另有錯假設『counter永為99999』而失敗；原raw本來就顯示condition將它置0。新007修檢查器不重跑VM／不改原raw。source004曾把NoPassive.exec誤註為寫value0，source005依原8B與common tick更正並保存舊稿。

## 驗收界線

12criteria有各自來源與有限閉合，現在是ready_for_full_peer、full_spec_accepted=false。本稿不自增分子，不代表完整C／A–H、實服、server或其他manifest；不以4/4列數取代語義，也不增設全遊戲無限交互笛卡兒積。所有核心來源frozen，observer只讀，原skill／flags／priority／wait／效果本體未修改。

</details>

</details>
