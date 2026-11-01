# 今日1101：死亡事件派發與噬魂

這批只接受指定死亡派發條款：同一原生CP下三組條件、兩次cold來源重播，共6個片段，507項獨立實際核對通過。它們不是6場完整戰鬥，也沒有新增實服挑戰；原epoch012的D06 Unknown保持原樣。

原生普通死亡分兩段。receiveDamage可先使HP為負，dieCard已將卡移到grave／state3，並把它放入moving佇列；這時還不能宣稱onDied或噬魂已派發。原execMovingCard每次只消費頭一項，state3／4才進onDied。onDied與type16再找原本註冊且仍state2的listener，呼叫各自onTrigger，再由原被動佇列執行。不能先排空所有moving，因為原scheduler的優先序是passive→tempDamage→moving。

新CP使用原初始化與手動轉Auto來源：prefix共143步（原23＋額外120），native turn12／UI6、phase2、RNG43。完整6個工作佇列均核空，原type16 listener包含Card25及586。沒有選seed、強改HP、補註冊或刪佇列；每組從同一完整CP恢復。

這裡的samePlayer是戰鬥中同一邊的Player物件（up／down），不是魏、蜀、吳、群的國別或勢力。計分SpecialForce／getCountry是另外的欄位；不能把「王對同邊死亡不加攻」寫成「同勢力死亡不加攻」。

| 指定片段 | 死亡與派發 | 王7026結果 | 其他保留觀測 |
| --- | --- | --- | --- |
| 不介入 | moving回1、passive回1，沒有選中死亡 | AT1000保持 | context與RNG保持 |
| 我方原Card62致死 | request22257、原可用HP回傳22256、HP−1；moving回0，onDied→type16完整 | 死者不同Player，active1、queued exec，原attackChange+10000，AT1000→11000 | 只驗這次合格事件，沒有外推自然頻率 |
| 原敵護衛587致死 | request269079、可用HP回傳269078、HP−1；同樣完整死亡派發 | 與王同Player，active0，仍queued／進exec並設executed1；沒有王7026加攻，AT1000保持 | 我方Card25的Skill1721／P341因死者不同Player，合法active1／exec，原加攻200：5270→5470 |

兩個cold pass的整份原始片段逐byte相同；六份完整raw、六份post-API raw、兩份CP、三份comparison及14,298,138B journal均保存。310步由286個正常execTurn與24個原API呼叫組成，events2372；整個原生process exit0／79.0844秒。這只證明完整觀測語義重播，不宣稱比對全部guest memory。

「同Player時王沒有加攻」不能寫成「全場AT不變」。Card25／1721是原有合法listener，它的+200完整保留，也說明必須按listener、死者Player和精確技能分帳，不能裁掉看似無關的事件來湊控制組。相同Prototype也不代表參數或owner相同。

原HP差包含多出的1點overkill；signed HP、request、可用HP原回傳、HP差分欄，不能將HP前後差當gross。本批gross、server公式、實服合法性、自然時序／頻率均未閉合；完整341族、焦點0／14、C10／125、A–H0／8不升格。

來源與失敗沿革全部可還原：原source001／002／003、作者修正、source peer與actual peer所有失敗helper原稿／receipt，18完整來源函式，以及156pins（原116無缺）都有完整定位。既存119函式／84後端／180 API來源archive依原hash重用，不整包重複。root-controls003的maxends1／CP1錯配在VM前阻擋、VM0；錯誤版本與004兩份新精確歷史許可一併留存。已保存許可只是歷史證據，不能作新執行授權。

見[獨立實際審核](../evidence/guild-boss1101-death-dispatch-actual-20261101.json)、[去識別觀測](../evidence/guild-boss1101-death-dispatch-observation-20261101.json)、[保存索引](../evidence/guild-boss1101-death-dispatch-preservation-20261101.json)與[完整來源還原表](../evidence/guild-boss1101-death-dispatch-source-restoration-20261101.json)。原始輸入及每一個失敗版本各保留原日期／hash，不回寫舊結果。
