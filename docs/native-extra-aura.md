# 附加技能的真 caller 與正常生命週期回歸

2026-10-31，Google 國際客戶端 `0.43.3/102` 凍結 arm64 ELF；原包配置與2026-10-31快取候選分開。這個正式入口由已獨立審核的 ignored 批次提升，保留靜態追查、固定配置輸入、4項原測試與兩輪離線原生運算的原始證據。既有 core／player／runner及其證據均不修改；本次路徑提升沒有ADB、帳號、遊戲操作或Git，也沒有重跑原生對局。

正式[fixture](../models/native-extra-aura-0433-v1.json)及[來源收據](../evidence/native-extra-aura-0433-20261031.json)與已審原稿逐byte相同。收據仍保留原draft／run來源路徑、狀態與指紋，並不把舊run改標為正式新測試source。正式[測試](../tests/test_native_extra_aura.py)只改repo root與fixture位置；observer、effect、輸入建構、step及checkpoint邏輯的AST不變。原稿與run001／002完整留在`outputs/extra-skill-producer-followup-20261031/`，正式promotion與純測試／依賴QA另存`outputs/extra-skill-producer-promotion-20261031/`。

原生run002使用原測試SHA `6b357f737be47ed03e2016f47fafb62fe20f2a0084f648138f6ac41f59caadfe`；正式檔有新的路徑指紋。原14次終點只證原source的已保存運算，本次沿用範圍由相同fixture及僅兩個路徑AST差異明示連結，不冒稱正式source另跑14次通過。

本批閉合的是**真配置光環在原生出牌／入場途中附加技能**。任意非空的開戰前 `extra_skill_ids` 仍被公開 runner 封閉；不是為舊失敗補 iterator 或 noop。既有原因與原失敗保留在[原生附加技能缺口](native-extra-skill-block.md)及其證據，本批沒有重標。

## 找到的不同 producer

`Card.getSkills()`原函數 `0x9d3814`取得配置的星級／造型技能，再由原 Card 的 inscription／rune欄加入已存在的技能來源。這不是任意 extra vector；本批也沒有拿裝備槽冒充該 vector。新建 `BattleCard`已有技能，但 current iterator `+e8` 仍為0。原 `drawCardFromDeck()`經 `resetAttribute(false)`，才以已填充 vector.begin 建立正常 current；沒有前移這個 reset 或改寫其其它狀態。

真正的新成員 caller 是 `BattlePlayer.summonCard()` `0xa09a84` 的 inline 光環迴圈：卡已寫 state2並加入場上，`0xa09bf8`經虛表 `+20`呼叫光環的 `onTriggerNewMember`，然後才呼叫卡的 `onGotoField`。本輪304／311觀測到的 LR都是 **`0xa09bfc`**。六格主要target均未進入獨立 `checkAura()`函數，不能把它當作這些target的實際中間節點。但304既有男性45的格子保留原召喚技能，自然生成Card10，兩配置各有1次獨立checkAura事件（step13、LR `0x9d7460`），合計2次；不能將主要target的0次外推為整批0次。

`initExtraAuraSkill()` `0x9db7b8` 對非空輸入也先保存當前 skill物件，再建立、加入與排序新技能，最後找回同一物件的 iterator。每次受測非空呼叫前後均在原 vector 範圍內，且 current **skill實例**相同；不是只比較可能重複的SkillID。原 `initExtraSkill()`與extra-vector BattlePlayer constructor的壞初始條件並未因此修好。

## 真配置與六個路由格

所有牌都經原 Card／BattleCard constructor與普通 draw／entry；保留各自完整原技能，裝備／造型0、兵法None、初始 extra vector空。沒有刪技能、寫 current iterator、force旗標、HP或AT。

| 配置與目標 | 真原生分支 | 本批結果 |
| --- | --- | --- |
| Card158張仲景，3471／Proto304，param `[3476,0,1]`；已在場同勢力男性45 | `exec` `0xa01e4c` → `initExtraAuraSkill`，LR `0xa0208c` | 目標真正加入3476 |
| 同來源；之後入場同勢力男性17 | 原出牌迴圈 → `onTriggerNewMember` `0xa0223c`，helper LR `0xa0231c` | 目標真正加入3476 |
| 同來源；之後入場女性24 | 確有該 target 的304 callback，性別分支拒絕 | 目標沒有加入3476 |
| 同來源；已在場異勢力男性4 | 原 `exec`的勢力選擇分支 | 目標沒有加入3476 |
| Card69于吉，2379／Proto311，param `[75]`；之後入場57 | tape1通過，`onTriggerNewMember` `0xa059e4`取target原降臨技2664／Proto80，helper LR `0xa05a94` | 2664成為兩個不同skill實例；真正AddShield.exec分別執行2次 |
| 同來源與target，tape100 | 75門檻失敗，沒有註冊該光環 | 沒有追加；target原2664仍執行1次 |

Proto304的param1在真正caller中放進待加SkillID vector；子Skill3476的原配置為Proto338、兩個原子節點值`[1,0]`。本批驗其生成與附加，沒有把未觸發的致死／復活分支當成通過。

Proto311的 **75是機率編碼，不是Skill75引用**。它遍歷target現有skill，依原Summon旗標取該skill的SkillConfig.ID；本格取到的是曹仁原降臨2664。正例兩個2664確為不同物件，也都進入原 `ActiveSkillAddShield.exec`；這不等於宣稱盾值疊成3000、所有受盾目標／實傷互動或完整技能效果已驗。

## 原生來源與驗證口徑

本輪保存25個完整原函數、3個類別的18項虛表relocation、8項相關method PLT relocation，以及新增有界caller／位址取得掃描。另保留92個BattleCard方法的原連續區段與`e0/e8/f0` offset預篩；這個文字預篩不等於排除一切alias寫入。舊extra失敗證據的12個完整函數另行引用，沒有改寫或重跑舊能力矩陣。

`initExtraSkill`的唯一直接caller仍是該extra-vector constructor；尚未找到constructor的上游。本輪追加的ADR／六指令內ADRP+ADD掃描亦未找到該constructor的地址取得候選。此有界負證不排除其它間接／外部／不同版本路徑，沒有升格為 unused 或 server-only。

`run001`的4項測試在94.925秒通過，完整保存最初source與14次終點。為核實真正entry caller與第二skill物件的exec，`run002`增加唯讀的new-member LR與AddShield.exec觀測點及對應斷言，輸入／原技能／核心皆不變；不是把新source回標到舊run。最終`run002`的4項測試在93.154秒通過：兩配置各六格共12次原生終點，另1組checkpoint以同一初始狀態完整重跑2次，所有snapshot、PC事件及原觀測逐項相等。這是**本輪最終14次終點**；舊14次另存，不加成28種覆蓋。

每格上限14 native turns、1200 microsteps、12000 observer events、每次普通原生呼叫200萬指令；配置載入沿凍結wrapper的1億指令上限。完整trace、輸入、來源指紋、readiness與原生receipt保存在兩個新run資料夾。checkpoint比較不宣稱整個VM記憶體或全部實服terminal相等。

## 可用切口與仍Unknown

這些真配置能力已能由既有 `NativeBattle`的空initial-extra入口自然執行；後續工具可用**原Card來源與普通生命週期**重現它們，無須新造「開戰前任意加技能」入口。新測試也保留runner對兩側非空initial extra的preflight拒絕。

兵法 `PrototypeAddSkillStrategy.addSkill`、affliction附加與once-skill另有靜態caller，但本輪沒有加它們的原生格子，不計效果覆蓋。仍未驗任意初始extra producer、所有304參數／勢力性別互動、311邊界值與分布／召喚卡／移除光環、全部死亡或復活、盾與傷害互動、合法配隊及實服結果；不改正式129來源／226斷言／29Unknown／6觀測或全模型驗收。
