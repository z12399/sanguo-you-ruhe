# 今日軍團邪神1101：張遼、虎豹騎與共用節奏

後續已用[新死亡派發試驗](guild-boss1101-death-dispatch.md)補驗moving→onDied→type16→原7026：我方死亡active1加10000；同邊護衛死亡active0仍入列／執行、不加王攻，另保留我方1721合法加200。兩cold三組共6片段及507獨立核對；下方原epoch012的Unknown與來源時點保留，不回寫舊結果，不宣稱完整341族已通過。

後續實際證據已補：[API差分](guild-boss1101-api-differentials.md)7 matched／3 Unknown，另有舊training的死亡加攻、反擊、緩步及衝鋒端點；[計分來源](guild-boss1101-score-producer.md)分清client F32 helper與未知server公式。下方「0新VM／待執行」及消失原因Unknown保留原來源批次時點，不能覆蓋後續逐項觀測；九技完整分支與完整族接受仍未完成。

更新：2026-11-01。Google國際Android0.43.3／102，凍結原生庫31ee及2026-10-31快取配置。這是可審閱的來源規格候選：本批0新VM／實戰，不把完整原碼或進入exec當成效果驗收；焦點仍0／14，C10／125及B／G不增。

範圍只含586張遼Lv80★5與四個獨立587虎豹騎Lv80★3，共九個distinct SkillID／八族。586原有序向量為7026→7028→1003→7013→7029→2200；各587為945→2207→7023→2200。四個587不能以CardID合併成同一物件。

「NPC9」未對到獨立實體，暫按九技集合解讀，屬待驗證推論。XML的AI原欄7、敵BP gate7，與我方Strategy11的PrototypeStrategy9是三個不同用途；不虛構NPCID9或SkillID0。

## 九技規格

| SkillID／族 | 來源效果與主要限制 |
| --- | --- |
| 7026／341 噬魂 | type16死亡listener：死者Player不同、上游沒有因死者NoPassive略過派發、owner仍state2且active，queued exec才使儲存AT以W32加10000、負結果夾0。不是一次性AT；resetAttribute(true)才回基底，不能把所有復活路徑一概而論。 |
| 7028／63 緩步 | 普通非Summon magic active路由；仍耗一個signed RNG byte。選敵手牌最小remaining wait，同值按deque第一張；通過負值magic gate後W32加5、負值夾0。沒有五回合status，也不保證恰延五個UI回合。 |
| 1003／340 魔軀 | initSkills把百分比basis設7000並置property flag；不是一般物攻7000 cap。百分比入口逐步f32(P/100)×basis、FCVTZS；execute及控制3／4／5／8另有property consumer。送還仍分p4與magic gate，不能稱無條件免疫一切送還。 |
| 7013／342 頑守 | 今日參數[100,90]。type17同步成功先攔牆、wall return−1且不扣牆；稍後owner仍在場才將保存D依分開f32 FMUL／FADD換成約10%D，對owner走divine。不是原D全額、不是所有整數域都等於D/10；同步攔截與queued承擔不能合併。 |
| 7029／204 獠牙 | 物理normal type3的反擊；記錄attacker、active與gate，queued時以當時getAttack×50%換算divine，NoPassive／昏迷／繳械等原gate保留。C95／334的ignore-defense旗標不等於+0x26 ignore-counter，不能互換。 |
| 2200／240 豪氣 | 沿用已接受240精確選定規格；負值控制gate與同步抗性判定、後續queue更新分開。不能把文字列表當任意正值傷害免疫，NoPassive、bypass及原caller條件仍需分支處理。兩種敵卡共用此SkillID。 |
| 945／4 衝鋒 | Summon1代表普通入場active queue，不代表造新卡；入場先按原目標／RNG／magic條件造成1000法傷，回傳非負才嘗試Affliction5、value1。傷害回傳、實際扣HP、昏迷是否成功分域；不把普通active的NoMagic gate直接搬到此入場路。 |
| 2207／340 天罡 | 與1003相同直接property consumer，但百分比basis為2000；mask和送還分支不能因文字多列／少列而另造程式分支。一般normal／divine並無因此新增2000 cap。 |
| 7023／221 分擔 | normal D經上游處理後，在同步onTrigger挑最多5個其他state2友卡；每名都耗RNG，按場位排序。s=FCVTZS(f32(20/100)×f32(D))，q=SDIV(W32(D−s),N)。先逐友divine(q,null)，再自身s>0的divine；餘數不補。回傳是多卡aggregate，不能當原王或被打587淨HP；未啟動回原D直扣。 |

完整觸發、條件、目標、逐步取整、到期、互動與真caller指標均在[機器規格](../models/guild-boss1101-mechanism-spec-0433-v1.json)逐條保留；原人讀004全文也存入來源gzip。今日敵方沒有207的1000物傷上限；340只替換百分比basis。原王可收到正常直擊、221隊友分攤divine、342代牆divine，三路不可混成同一個倍率。

## 共用出牌與召喚節奏

每次execTurn先把phase取為nextPhase，再依新造牌通知、被動FIFO、暫存傷害、移動、入場active FIFO處理；尚有工作就返回。一次exec不等於一回合。普通六phase依序為抽牌→就緒手牌出場→兵法pre→必要時兵法→逐卡技能／普攻／收尾→end與換邊；內部turn在draw增加，UI為ceil(turn/2)，max80對應UI40。

抽牌先tick舊手牌：signed W32 wait−1，結果非負才寫；0維持0。手牌少於5且牌庫非空才抽前端一張，reset(false)後state1，新牌本次不tick。滿手或空牌庫也tick舊手。出場掃完整個hand，wait≤0且field少於5就state2、排位置並移入場上；較早未就緒卡不阻擋後方就緒卡。同call可出多張，掃完才回queue排程。

每卡保留自己的skill／attack／cleanup phase與cursor；只有原return完成才換下一卡。昏迷5在本卡phase0可跳到cleanup，依本卡清理點消失，不是全域每UI回合減值。普攻先嘲諷、trigger7替代、對位，空對位才打牆；牆路沒有doAttackCard專屬的onAttackedCard／type5 tail，不能自動算入打卡後吸血／追擊。cleanup清one-turn AT，不清儲存AT。

敵BP5／Lv60／StrategyPrototype6是對當時場上隊友平加900 one-turn AT，不是900%；CD>1減1且未ready、1→0ready、0ready，負值先重設且未ready。非command且gate7啟用時另檢UI半回合閾值。我方BP11／StrategyPrototype9選最多5張有狀態友卡，原RNG通過後解除狀態但保留increaseDamage；不是補血。

原訓練先手動，首個down nextPhase3停住、完整比較後才Auto；外部控制只改來源允許的控制bytes，不寫HP、技能或RNG。新牌組若Auto-from-start，必須另列control假設，不能硬填舊5／2／3控制窗。牌空、牆HP或其他結算可早於UI40終局；setup HP clamp與終局trackedHP拷貝不是傷害。

## 特殊卡與造牌邊界

九技自己的效果沒有createCard／conjure；945是入場排程。這不排除第三方入場、傷害或死亡鏈造牌。舊來源新諸葛亮10是我方徐庶61／2784(P94)候選：參數[100,10,5,70,41,0]，實際makeInfo的level取owner.level而非P4；容量及helper計數放行後才耗RNG。helper完整篩選仍Unknown。新卡走onGotoFieldWithoutSummonSkill，不能自動重播普通Summon1。

我方左慈64之2869(P346)可建立臨時2886(P100)，不是臨時2868。mode1複製把current AT／HP設1，但原587的ATBase400、HPBase／maxHP300000保留。舊down額外587只在steps753–759以HP1／state2可見，760消失原因未知；不能稱永久可補滿30萬。召喚物死亡走state4與專用dying deque，不能套普通grave3或泛稱永遠不能復活。原真caller、完整出生後技能與最終消失原因要靠觀測另驗。

## 未執行差分與計量

逐九技各有保持完整配置的差分計畫、觀測點及未觸發判據；另保留17個scheduler／造牌案例與D18生命週期。不得為了觸發而改原seed、牌序或HP救失敗；人工fixture另標。來源完整不能替代真caller與效果驗收，未觸發須記上游gate、owner／target狀態、queue和RNG。

原王須依初始物件／穩定alias識別，不能把我方複製586也算原王。每事件分請求、回傳、實際HP扣損、回復、net、wall及全敵aggregate，同一HP store只記一次。shared HP差144051、個人2116分只屬舊實測訓練點；不能當gross或通用折分倍率。新UI的每100傷害1分、蜀／群每張+3%是Reported文字，計數、聚合與取整仍Unknown。

來源封裝見[可逆gzip](../evidence/guild-boss1101-mechanism-public-sources-20261101.json.gz)。原master完整來源100函式、當前九技直接71函式引用與24個具名scheduler完整body分開計數；重疊按VA與body SHA合併。封裝只到這批直接support文件與disassembly，不追無限DAG，不包含私圖／私journal／原opaque capture或ELF。GitHub保存與實際效果接受由後續收據另記。

本頁來源規格的0新VM屬候選建立時點；後續[實際基準／同輸入重播](guild-boss1101-native-baseline.md)已另核422項，包含兩我方造牌真caller與九技自然consumer。舊來源Unknown及計畫留作歷史，實際觀測按另頁範圍接受，不回標全分支。
