# 三國又如何：戰鬥與卡牌模型

2026-11-02新增[半上限扣血反制的來源模型](docs/guild-boss1100-percent-cost-countermeasures.md)：已核同一持續有效禁法、phase或穩定空對位不能只停7025而保留7024；選定百分比直進BASE，不經普通／魔法專用防護。P340等自身保護與原韓當的外授路徑分開；賈詡2053讀補師攻擊，韓當偷攻不直接增加該治療。這批收斂下一個機制問題，沒有新反制對局，不宣稱所有反制皆不可能；完整C11／125、條件3／14、正式0／14及A–H0／8不升格。

2026-11-02已完成[賈詡支援的三卡固定對照](docs/guild-boss1100-jiaxu-support.md)：原韓當／孫權加入持有賈詡，成本64、261exec／UI10、王本體已知扣血9341，main與完整coldCP整份gzip相同。入場增加1400生命上限與當前生命、首次實療636，讓韓當通過原1250致死窗口，首次實現王儲存攻擊1350→1511的複製；下一筆半上限3975仍使韓當離場，沒有第二次偷攻。九筆生命寫入已逐筆閉合，這是整卡／裝備／時序條件對照，尚非穩定循環或單技能收益。[P43人讀來源表](docs/native-prototype43-powerup-source.md)覆蓋277列／9種參數形態、持有61實例；仍有未測分支，完整族接受維持C11／125。條件可模擬3／14、正式0／14及A–H0／8不變；85–93分僅無加成100傷1分假說，server積分未知。全程離線，沒有登入、ADB、Computer Use或新實戰。

2026-11-01已完成[韓當／孫權攻擊資源鏈的固定啟動實驗](docs/guild-boss1100-attack-feedback.md)：成本43、194exec／UI9、王已知7520，main＋完整coldCP整份gzip相同。真正2971偷150成立，但反彈後韓當僅剩264HP，後續1250魔法分派使其離場，沒有王複攻或再偷攻；最外Strategy1只保來源支持歸因。卡內position與field容器index分開，未hook中間值不補猜。作者與審者曾混用分析目錄，已保原並撤回錯稱的獨審1336；隔離後fresh直接獨審1716項通過、非盲審且明示曝光，沒有重跑戰鬥。[機讀案例](models/guild-boss1100-attack-feedback-mechanism-case-20261101-v1.json)保留D1／C1／D2與每個斷點。條件3／14、正式0／14、C11／125與A–H0／8不變，分數72–75僅無加成100假說，server未知。全程無登入／ADB／Computer Use／實戰／既有裝備或真金改動。

2026-11-01機制批：已接受[懼魔P235的完整選定規格](docs/native-prototype235-magic-vulnerability.md)，兩版4／5個精確定義、12項完整語義獨審；**C11／125**，原包307／快取310、跨版聯集311個可查SkillID。共用查詢改為readable-v10／immutable-v11 delta／玩家輸入v6，正常魔王CLI來源為boss-v6；舊C10／v5等結果保留各自歷史時期。另以[六卡王越換法正](docs/guild-boss1100-fazheng-mechanism-chain.md)檢查魔傷增幅→自發群療：王體已知34347→46893、成本123→121，各main＋完整coldCP一致；UI7首次群補全溢出，孫尚香此前已被反死，沒有形成永動。屬整卡／裝備／時序的條件對照，不是單技能收益或最佳隊。**條件可模擬3／14、正式輸入0／14、A–H0／8**不變，server gross／積分仍Unknown；無登入、ADB、Computer Use、新實戰或帳號改動。

2026-11-01輪替批已把[軍團董白1100與週六曹植1015](docs/boss-rotation-offline.md)接入同一離線CLI，各1main＋完整coldCP、gzip全bytes相同：373exec／UI12／王已知34347，447exec／UI13／王已知8082。**條件可模擬3／14，正式輸入接受仍0／14**；server分數未校準，兩例只用明示無加成100傷1分假說。全程不登入、不啟動Android模擬器、不使用Computer Use或挑戰次數。[338持有與焦點111族覆蓋表](docs/boss-focus-prototype-coverage.md)區分完整C10與selected條款；下一族選P235，原始大raw留本機，Git採每批2MiB上限。

2026-11-01已接入[逐筆原王HP量測](docs/guild-boss1101-primary-hp-measurement.md)：固定六卡情境的186筆原生實扣合計385004；v4與v4b各main＋完整coldCP，與既存戰鬥整份gzip相同。七筆初始化寫入另列，源／實際獨立審核與完整raw已納入保存模型；這是指定正生命範圍的原王生命扣除量，server gross／積分公式仍Unknown。正常CLI可選`--experimental-primary-hp-v1`；全程離線，沒有新增實戰或Computer Use。

2026-11-01已補[三隊實際機制歸因](docs/guild-boss1101-mainline-mechanisms.md)與[諸葛果吸收量化規格](docs/guild-boss1101-card155-absorb.md)：生命成長真來自3394；董白／王越及鞠義在各該場未上場。吸收成功擋整筆，20%依來襲值增storedAT；少兩次成功仍可因吸到更多1900攻擊而增攻較多。新[抗緩步單卡對照](docs/guild-boss1101-no-slow.md)在手牌原3378同步擋下7028、UI9補第五場位，但原王已知小計385004→350204，負結果照存；不當單技能收益或最佳隊。新Begin仍缺[版本化輸入／8short／事件關聯](docs/guild-boss1101-live-begin-readiness.md)，沒有因此新增實戰。

2026-11-01已修復[多卡CLI與條件估分](docs/guild-boss1101-lineup-and-score.md)，53項正常測試與成本166六卡原生終局通過；全程離線、不需Computer Use。[三個預固定機制方案](docs/guild-boss1101-mainline-comparison.md)都完成UI40及完整coldCP，原王已知候選為370558／385004／379810；前期方案UI30仍領先，同成本替換版UI33起超過，條件原王估分分列，未稱實服分數或最佳陣容。[伺服器觀測缺口](docs/guild-boss1101-live-gaps.md)另列最多1次校準＋可選1次保留驗證的提案，未執行。

2026-11-01已接受[共享HP的schema2離線入口](docs/guild-boss1101-T-parameters.md)1／1：只改明示T與獨立歸因；兩個預先固定假設131274920／131274919，各main＋coldCP共4終局，首次reset精確保留1HP差、各324exec／UI12，王已知候選均4498，末T131270422／131270421。Control142／odd141獨立核對，1417個完整差異逐項有源歸因、0未解。原v1六模型／接受／raw不回寫，新binding保原75個外部來源；0只是明示輸入邊界，未驗自然終局，全部T／338／14關與gross／server公式仍未閉合。

2026-11-01已補[完整死亡派發對照](docs/guild-boss1101-death-dispatch.md)：三組×兩cold共6片段，310步／2372事件、獨立507核過。我方Card62死亡讓王7026攻擊1000→11000；護衛死亡則王active0仍queued／exec且AT保持1000，同時我方呂布25／1721合法加200至5470。同Player指戰鬥同邊，與魏蜀吳群國別分開。原API批D06 Unknown保留，新證據只接受選定條款；完整C10／125、焦點0／14與A–H0／8不變。[免反擊來源候選](docs/guild-boss1101-counter-source.md)另排出三個目前未持有且不可取得的直接卡源，factory／reset／實際抑制仍未驗，不當成持有卡方案。

2026-11-01已保存[今日邪神API差分](docs/guild-boss1101-api-differentials.md)：10個原API變體＋1control，159步／585事件，7個選定端點吻合、3個Unknown，1037獨立核對。舊training另見五次噬魂各加10000儲存攻擊、11次按當前攻擊一半的反擊，以及緩步wait+5；我方召喚物死亡也可餵王加攻。這些是D／E／F的有界觀測，不是九技完整分支或新實服驗收。[計分來源](docs/guild-boss1101-score-producer.md)另有23完整函式、357獨立來源核對：F32逐次加成helper已讀懂，真正caller與server公式仍Unknown。今日CLI及後端各1／1，焦點0／14、C10／125與A–H0／8不變。

以可追溯資料、可重播運算和獨立審核建立模型。使用者2026-11-01將主線收斂為魔王與軍團邪神，量測足夠即可進行持有卡條件配隊。私人儲存庫：[z12399/sanguo-you-ruhe](https://github.com/z12399/sanguo-you-ruhe)，主分支 `main`。更新：2026-11-02（Asia/Taipei）。

## 目前進度

**1101張遼既存證據（保留原來源範圍）。** [唯一實測與既存原生對照](docs/guild-boss-live-training-result.md)已納入正式證據：個人+2116分、共享HP淨減144051分域保存，公式仍Unknown。已保存[九技人讀規格](docs/guild-boss1101-mechanisms.md)與[新基準／同輸入原生重播](docs/guild-boss1101-native-baseline.md)：各778步、step23可比停點全等、終局UI16與王體net144051；曲線及53498護衛分攤來源已分列。[兩卡持有輸入分支](docs/guild-boss1101-conditional-input.md)已main＋CP各324步、獨立590核過，依原Auto自然終局，未套舊停點；今日條件後端另計1／1，[正式離線指令](docs/guild-boss1101-cli.md)已接受1／1，兩profile共4個終局與原raw逐byte相同；可輸入持有alias、產生曲線／條件估分／假設。九技API差分與計分來源已分別保存，見頁首新增證據。使用者已重新授權登入，改以原生配置／離線程式及ADB唯讀採集；[新頁面](evidence/guild-boss1101-adb-readonly-observation-20261101.json)確認40回合及蜀／群每張3%積分文字，沒有新增挑戰。輪替已按新指示擴至1100與1015，HP轉攻線仍暫停、不再新epoch。見[有效排序v4](models/active-research-priority-20261101-v4.json)與[HP收尾](docs/hp-engine-startup4-replay.md)。

已整理使用者指定的[V6四卡機制與限制](docs/vip6-four-card-mechanisms.md)：朱然的物攻自療光環、郝昭的自身HP與承牆、程昱的臨時攻擊乘算／受法增HP，以及張溫的有時限降攻。全部星槽與helper按原配置綁定，取得卡魂與整卡分開；這批是來源規格，尚未建立四卡的邊際王傷或升VIP收益。

**最新分析目標：王本體累積傷害最大化。** 依使用者本次修正，改以[機制鏈、資源循環與逐回合傷害曲線](docs/boss-mechanism-engines.md)探索長戰成長、生存／輸出的邊界及短戰爆發；停止以盲目擴大排列作主線。[首次HP轉攻回補試驗](docs/hp-engine-first-natural-test.md)已完成兩條件＋完整CP：數值32／32相符，供血者UI6先離場、吸血群療UI7才來，循環未閉合；接續找啟動前提。早先使用者自行遊戲期間曾限制登入；後續已重新授權登入，現行採集與挑戰邊界以上方v3為準，舊離線戰鬥證據保持原時點。機器約束見[搜尋契約](models/boss-mechanism-search-contract-20261101-v1.json)。

張飛四卡的[首個主場觀測](docs/hp-engine-startup4-first-main.md)已保存：UI5兩次複製生命與祭舞局部重入成立，但供血者UI6死、沒有實療回流。原王低階實扣15,717、HP成長1400、淨差14,317分列；它是1main／0CP的失敗批次，host oracle把onTrigger當exec。後繼另修正尾呼叫reset漏驗，保留原輸入並先固定[同輸入重播預測](models/hp-engine-startup4-native-predictions-20261101-v2.json)，不把這場當40回合穩態或最優配隊。

已加入使用者提供的[個人取得分級](docs/user-card-access.md)：7張一級、4張二級、2張三級稀有；圖鑑張仲景158至魔*孟獲142的32項目前不可取得。使用者已確認V6四卡為**朱然163／郝昭168／程昱166／張溫173**，與舊快取差集分開。已有155／157實例與追加養成難度分域，未因稀有而排除持有卡，未計算出V6升級收益。

取得層已有[可供分析器呼叫的純查詢介面](src/sanguo/user_card_access.py)：精確綁六份正式來源，普通／三級稀有／不可得／VIP情境及已有實例分列；確認程昱後，v2的19項正式測試、fresh八答案與四次CLI通過。不構造新Card14，不把取得層當實服合法性。

**現行焦點：魔王12來源＋UI軍團邪神2來源，輸入接受0／14；傷害→積分公式Unknown。** 一般Story／legacy新採集、群推廣及地牢新工依使用者指示暫緩，原3／972保留。338持有卡與敵方相關技能優先，全部125族／972關不再是條件分析的前置。詳見[有效範圍](models/active-boss-research-scope-20261101-v1.json)與[目前儀表](docs/full-game-model.md)。V6活動包為**2888元寶（使用者提供）**；先前4888已確認誤記，即時活動供貨另待實查。

**已接通原生戰鬥核心，243張圖鑑卡均完成一場原生運算，尚未完成全遊戲建模。** 目前主要後端在隔離的AArch64 CPU模擬器內執行凍結客戶端的原始戰鬥程式，涵蓋卡牌初始化、出場、攻擊、技能與狀態、目標、召喚、複製、死亡／墓地、復活、兵法和判勝。尚待閉合關卡生成、魔王覆寫、帳號實卡合法性與實服校準。詳見[完整模型進度與使用入口](docs/full-game-model.md)。

[一般關卡來源驗收](docs/native-story34-source-acceptance.md)已完成三個指定runtime關卡：Story2／3／4，逐關3／972；魔王0／20、群推廣0及完整A–H0／8保持。新兩關各8卡42技能槽與整份配置重播吻合，完整戰鬥與G另計。

2026-11-01新增使用者指定的[週六魔王條件整理](docs/saturday-boss-evaluation.md)：44個單槽替換條件加2個原始回歸，識別V6／2888快取方案相對勢力卡池的四張差集卡，並依固定隊伍評級。兩勢力包139個整卡ID與40個共用卡魂已分域列出；2888當次無顯示商品列，日期過窗是依採集日曆推導；四卡另有金券卡池，只能排除V6獨占，免費可得與真金付費專屬性仍未知。[幻境當期來源v8](docs/saturday-phantom-vault.md)已正常入庫採到：王越65／宋朝70各10魂、南華75／程昱166各6魂，與普通商店整卡分開。使用者2026-11-01後續已確認「寶庫」就是幻境寶庫，完整未來池仍Unknown；這份有界比較不等於全遊戲最佳配隊。A–H完整門檻目前0／8，逐族完整可讀規格驗收10／125，詳見全模型開頭儀表。

完整選定族現有[40暴擊／無劍](docs/native-prototype40-critical.md)、[55修復城牆](docs/native-prototype55-wall-repair.md)、[62神速](docs/native-prototype62-haste.md)、[64屬性複製](docs/native-prototype64-attribute-copy.md)、[206格擋](docs/native-prototype206-block.md)、[207物理傷害上限](docs/native-prototype207-physical-cap.md)、[240豪氣](docs/native-prototype240-hao-qi.md)、[334忽略防禦](docs/native-prototype334-ignore-defenses.md)、[95忽略防禦與條件攻擊加值](docs/native-prototype95-ignore-defense-bonus.md)及[203閃避](docs/native-prototype203-dodge.md)，各經12項獨立完整語義審核。豪氣的抵抗在同步onTrigger即生效，簡短延後exec更新顯示；NoPassive、非負傷害、明示bypass及不同版本原caller分開。這個10／125不等於全遊戲C或實服完成；[底帳](models/prototype-readable-acceptance-20261101.json)保留其他115族的整體驗收缺口。

[FirstBattle來源](docs/native-firstbattle-source.md)已接通固定原XML的真正Card producer與明示條件出生，保留原load回0；[軍團副本六個context](docs/native-guild-instance.md)已接通request／callback兩時間ID、config回合上限與必填完整response。新增可攜5＋12項純回歸，沒有為移位重跑native。這些只閉合指定來源／接收端，972個legacy及20個boss／mode的server生成、合法性與完整實服仍未完成。

[升階238／239來源](docs/native-card-evolve.md)已接通原生body codec、收到Card的evolve／MaxLevel與60B含`+3a`邊界；client不自行算evolve+1，也不要求request／response UID相等。兩版4組人工來源、1次CP與20負例通過，正式9項可攜純測試通過；沒有實際升階、庫存更新或server合法性結論。

[統一查詢已接入十族完整可讀規格](docs/evidence-query.md)：`prototype 40/55/62/64/95/203/206/207/240/334`與精確SkillID可查原包303／快取305、聯集306個已接受定義，其他115族不自動升格。203原包28／快取27；6300原包為已接受203，快取為未接受93，保留Unknown／null。readable binding-v9綁immutable-v10，最外玩家輸入binding-v5保持338成本來源；共用registry依manifest核驗完整ID域及分流，同版本重複歸屬仍拒絕。取得v8／9項原生子條款／29正式Unknown保持，查詢整合不新增原生對局或帳號操作。

新增[統一查詢入口](docs/evidence-query.md)：`python -m sanguo.query`可連查精確CardID、各星技能、匿名持有快照、敵方raw覆寫與Card／CardPiece取得來源。正式29項規則保持Unknown，旁列9個版本化`native_confirmed`子條款；例如內部turn11→UI6、牌空與判勝順序已有有界證據，不再只留下未知問題。未綁狀態、同族其他技能及整體規則仍不自動升格。

先前已取得327張持有卡的完整匿名實例，全部通過原生14欄解析及普通出生數值回查；477張Card／4332個唯一Skill的已載入選定欄位也與候選配置全量吻合。兩場受控魔王試打已完成條件對照，第二場在恢復自動戰鬥前固定預測並同步GitHub：第19回合、雙方城牆0／9960329、六次兵法與可見卡牌AT／HP吻合。這仍不是所有模式、逐事件或伺服端積分公式的整體驗收。見[實例模型](docs/owned-roster.md)及[試打校準](docs/live-boss-calibration.md)。

新增[當次338卡輸入模型](docs/player-current-input-model.md)：共同12欄的固定profile出生結果來源綁定338，含327原完整14欄相同輸入沿用與11新原生出生／CP；舊327未保存的ATBase／HPBase不補。338成本原API及整份338 CP全等，同窗48B成本／166、8、7普通UI限制與111非零ID銘文記錄分域。`python -m sanguo.query player_constraints standard`可查限制，卡牌查詢旁列`observed_current_cost`，原327來源與既有規格不重標；完整合法性仍未閉合。

- 243／243圖鑑卡跑到原生終局，0執行失敗，觀測到103種技能exec入口。每張只有明示人工測試條件，不等於所有技能分支、合法養成及實服結果均已驗證。
- 八份必要配置逐列回查；未知import、錯誤輸入、未初始化或超預算均失敗，不回傳可用戰果。7組整合案例的完整狀態與觀測可由checkpoint一致重播。
- 勝負包括牌庫／手牌／場上全空、城牆生命、超時及特殊條件；墓地不計牌空。UI回合為 `ceil(nativeTurn/2)`，原生預設80對應UI40回合。
- 敵方1012個encounter保持關卡及卡位身分；575張預置特殊卡已綁定，20關可在顯式補齊玩家等輸入後啟動。972個legacy關卡與20個boss／mode輸入仍有阻擋，不能按同名套玩家卡數值。
- 獨立程式審核已促成原生依賴、數值、失敗恢復及執行邊界修正；軟體測試和實服校準分開判定。條件分析逐項附輸入與未知，尚不提供全域最佳配隊、勝率或未校準的伺服器積分。
- 新增[豪氣／異常互動差分](docs/native-interactions-affliction.md)：兩配置共180個路由格、8次完整原生運行及7項測試通過；直接API介入與真正技能caller分開，未外推所有抗性或E／F整體驗收。
- [神速入場](docs/native-haste.md)與[物理傷害／吸血／治療](docs/native-damage-heal.md)已有獨立時序及數值回歸；包含等待歸零即入場、滿場與機率分支，以及227→90→56的兩階段取整，沒有改寫原生效果。
- [法術／免疫／反彈](docs/native-magic-damage.md)新增4項測試、12次原生終局及6次分層API差分：免疫擋下與減至零的callback不同，400法傷可產生180反彈。真配置divine只對實裝230／232驗過，233繞過僅有靜態路徑支持；指定分支通過不等於完整抗性或E／F驗收。
- [復活／複製](docs/native-revive-copy.md)補上同一實例回手／牌庫與新模板重建的差異；[地牢狀態](docs/native-rog-state.md)可原生接收、保存、置換及查詢六種response，探索轉移、模式HP／統率與實服跨層仍待驗。Replay時間另已[更正為八個原生short](docs/live-replay-snapshot.md)，原JSON只表達其中六欄，舊證據未回填。
- [第一場地牢事後校準](docs/live-rog-stage001-posthoc.md)取得實際7對8的初始Replay，582步原生結果與UI13敗北、城牆0／7584及六張場上卡值／位置吻合。原定手動保留流程未成立，沒有事前預測；場面讀取失敗、回合上限與結算後探索狀態仍分開處理。

新一批[地牢實服來源](docs/live-rog-calibration.md)已接到二十候選、八張初選卡包及七卡保存編隊。原生空槽0補證後，獨立[快照v2](docs/live-rog-snapshot-v2.md)保留八格原向量，原getter解析成七張卡、無兵法；真來源離線bridge的原生成本119與UI119/124吻合。這批截止於前戰輸入，沒有地牢對局或跨層驗收，完整模式仍未完成。模式level／HP／統率的[原生context](docs/native-rog-context.md)仍屬綁定v1來源的條件子域，不自動接受v2；完整Common Load、實機RoleExp等價及server轉移未驗。另以稍後第二場Replay完成990B[裸wire codec](docs/native-wire-replay.md)往返，只有編解碼，沒有初始化／run或改寫舊預測。

舊版15模板／65技能的Python模型與720牌序結果保留為[歷史局部實驗](docs/executable-model.md)。它的城牆判勝不足以代表完整原生規則，排名不能作現在的推薦。

接續已增加[魔王response覆寫](docs/native-boss-initialization.md)與[玩家養成／裝備限制](docs/native-loadout-legality.md)。前者完成8個原生人工案例及重播，XML缺失的response值仍阻擋；後者保留evolve、滿星、裝備類別／稀有度及兩個不同的衝突getter，沒有把結構通過當玩家持有或實服可用。

[原生關卡生成helper](docs/native-encounters.md)也已完成972關／7137個descriptor回查及4類明示實驗對局。真正client/server最終Card producer與未被legacy loader讀取的rune仍有缺口，972關不因此自動標為完整可執行。

[全配置能力查詢](docs/native-capabilities.md)再覆蓋477模板的2134個配置星域、4332次factory、365個裝備／造型及31組召喚候選；建立與引用閉包和效果覆蓋分開，2個499 null及213個閉包外ID不補noop。新[Def Replay](docs/native-def-replay.md)與[Expedition Replay](docs/native-expedition-replay.md)分別保留false／true原生出生路由及完整Card；後者已核current AT／HP從birth到首次draw保留，maxHP不套raw HP。非空初始extra技能仍有[明確阻擋](docs/native-extra-skill-block.md)。

補充[兩個Prototype499的用途審計](docs/native-null-skill-499.md)：原生銘文候選載入器明確排除ID1145／1146，兩份52表卻都缺相應Inscription條目；工廠null與候選排除已證，真正producer仍Unknown，沒有補noop或宣告契約C通過。這批只有靜態來源審核，沒有新增VM／實場效果覆蓋。

新增[第二場地牢條件預測](docs/live-rog-stage002-conditional.md)：預測先推送後，實際UI12勝利、城牆16843／2130、四場位AT／HP與四次兵法序列吻合。遊戲自然停在首個兵法點後才按Auto，字面不中斷政策未成立；max80未成功實讀、完整G仍未通過。成功後觀察到進度0→1及下一關銘文popup，尚未選取銘文。

新增[一般關卡context綁定](docs/ordinary-context.md)：以真正開戰的Story ID與Difficulty零基索引，嚴格對回兩份配置各552個既有encounter來源及原XML片段。10項純測試與1104個來源身分回查通過；這只閉合來源身分，XML到最終敵Card、rune、初始化抽樣及server response關聯仍未知，972個legacy關卡未因此解除阻擋。

新增[地牢銘文候選模型](docs/live-rog-inscription-choice.md)：唯讀取得五個Inscription ID並由原生consumer接回名稱與技能配置；首份torn保留、第二份穩定。第一項修葺4顯示1040，尚未確認或賦予，未操作主帳既有銘文；1618／1620／1621的候選與模式池路徑仍與server產生器及實際效果驗收分開。

2026-11-01已補[地牢2063實際賦予](docs/live-rog-inscription-choice.md)：模式卡49銘文0→2063，當時主帳327卡／110筆銘文庫存0變動；舊候選原文保留歷史時點。後續幻境抽取增至338卡另計，原327卡完整64B及既有正ID銘文數量未改，不代表server永久隔離。[B閉合總表](docs/native-encounter-producer-closure.md)保留當時server軸0／972、0／20，給定response的6／20接收端與FirstBattle另分域；統一查詢持有來源仍是其明示舊快照。

[玩家普通牌組限制](docs/player-ui-limits.md)已有單次唯讀來源：cost166、解鎖8個牌組槽、繼續升階UI閾值7。三欄分清用途，12region全部二讀，正式callback與11項可攜純回歸已保存；初始化不代替登入／有效配置／所有權／裝備或server合法性，`player_legal`維持null。該B批未改當時四族查詢或29正式Unknown；後續五族查詢另記來源時期。

新增[持有快照內16組週六條件比較](docs/owned338-saturday-comparison.md)：從338卡快照取25個實例組成候選，保留原養成與裝備，32條件＋2控制＋1CP已完成並經獨立審核。關索36／諸葛果155加入原六卡後成本165，兩帶主王淨HP減少比同帶控制增加1,080／24,315；完整合法性與積分仍Unknown，未宣稱最優。

## 資料範圍

| 快照 | Card配置 | 原始Skill節點／唯一ID | Prototype | 圖鑑列名 |
| --- | ---: | ---: | ---: | ---: |
| Google APK0.43.3／102，52表 | 472 | 4261／4261 | 125 | 241 |
| 2026-10-31本機更新快取候選：28表覆蓋＋24份基底引用 | 477 | 4333／4332 | 126 | 243 |

卡牌配置包括敵方、召喚、同名變體與占位，不是玩家可用武將數。快取有重複SkillID900，原生載入器採第一筆，保留被遮蔽原節點；不靜默去重。已對照實際載入的Card／Skill運算欄位，全部一致；未擴稱全部52表搜尋路徑或伺服器等價。來源、雜湊及限制見[來源索引](docs/sources.md)、[全模型文件](docs/full-game-model.md)。

可解釋的Python IR另有34族的部分參數域：快取1034 supported、626 partial、2673 unsupported（按原始節點計）。這是轉譯覆蓋率；未轉譯族仍可由原生後端執行，不能把兩者混成效果驗證率。

正式人工整理的資料仍為129來源、226欄位斷言（196 Reported、30 Unknown）、29項Unknown規則及6項戰鬥觀測；原始配置／原生證據另存，不把新收據自動升為實服Verified。觀測為2份完整普通劇情、1份完整魔王正式挑戰與3份部分試打。

## 本機執行

資料檢查需要Python3.12以上標準函式庫。原生後端另需固定版本 `unicorn==2.1.4`、`pyelftools==0.32`（`native` optional dependencies）及符合凍結SHA的本機 `libMyGame.so`；二進位不提交Git。

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
$env:PYTHONIOENCODING = 'utf-8'
# SANGUO_NATIVE_LIBRARY 指向本機凍結的libMyGame.so。
python -m sanguo native-run --scenario models/native-core-example-v1.json --output outputs/native-example.json
python -m sanguo.game_catalog --manifest evidence/client-resources/runtime-cache-google-20261031/manifest.json summary
python -m sanguo validate
python -m sanguo readiness
python -m sanguo build-db --output outputs/game.sqlite
python -m unittest discover -s tests -v
```

輸出路徑須尚未存在；每次結果保留輸入、來源、程式指紋、原生狀態及失敗原因。例子是人工假設對局，沒有宣稱帳號已持有或養成合法。舊 `model-run`／`model-search`／`model-compare` 保留作局部IR研究；正式 `simulate` 仍受實服Verified適配器門檻阻擋。

## 文件入口

| 目的 | 文件 |
| --- | --- |
| 目前模型、缺口與運行證據 | [全遊戲模型](docs/full-game-model.md)、[驗收契約](docs/full-model-contract.md) |
| 原生執行、必要依賴與機制 | [核心接口](docs/engine.md)、[機制](docs/native-mechanics-complete.md)、[依賴審核](docs/native-dependencies.md)、[判勝／回合](docs/native-victory.md) |
| 版本、來源與正式資料 | [來源](docs/sources.md)、[規則](docs/rules.md)、[資料模型](docs/data-model.md) |
| 魔王與帳號資料 | [魔王總覽](docs/boss.md)、[案例模型](docs/boss-model.md)、[研究授權界線](docs/account-research-scope.md) |
| 完整玩家輸入與實服校準 | [持有實例](docs/owned-roster.md)、[玩家JSON](docs/native-player-initialization.md)、[response producer](docs/native-response-producer.md)、[完整Replay](docs/native-replay.md)、[牌組限制](docs/native-deck-constraints.md)、[魔王對照](docs/live-boss-calibration.md) |
| 地牢來源、條件context與初選 | [RogInfo](docs/native-rog-state.md)、[唯讀cache](docs/live-rog-snapshot.md)、[初選popup](docs/live-rog-card-choice.md)、[條件context](docs/native-rog-context.md)、[實服投影](docs/live-rog-calibration.md) |
| 歷史與採集 | [舊局部模型](docs/executable-model.md)、[國際服採集](docs/international-session-20261031.md)、[圖鑑查核](evidence/catalog-model-check-20261031.json)、[本機採集](docs/local-capture.md) |
| 下一步與完成標準 | [roadmap](docs/roadmap.md) |

卡牌資料優先由「首頁→菜單→卡牌圖鑑」及可追溯配置取得；國際服免姓名／身分號驗證。本機更新快取已另行凍結，不能再以早期「未提取熱更新」描述目前進度。中國渠道、來源未知22級角色及舊快照的歷史證據均保留，不歸入目前帳號。

## 持續接續

依使用者最新指示，已刪除每30分鐘的heartbeat，改成本對話的持續執行目標，連續實作、驗證及獨立審核。完整模型尚未驗收，不因完成單批工作或全圖鑑單例運算就停止，也不提前轉入配隊推薦。歷史收據中的automation-8狀態只記錄建立當時，不代表排程仍存在。

此前兩場魔王試打使用國際28區，兩個確認窗均0元寶；前後元寶8075、正式次數10不變，試打標籤20→18。研究模擬器目前保持運行供接續驗證。卡牌分解／熔煉、既有銘文改動及真金付款仍禁止。憑證、帳號識別、完整APK／ELF與原始媒體留本機，成果集中提交GitHub並回讀確認。

每次接續先讀最新 `main`、[AGENTS.md](AGENTS.md)、[規則](docs/rules.md)、[來源](docs/sources.md)及[全模型進度](docs/full-game-model.md)。


新增[B可觀測關卡驗收](docs/native-encounter-blackbox.md)：逐關來源預測、群規則推廣、原server內部軸與接收端分開，不再把缺server原始碼作唯一終點。runtime972＋20與原包939＋20分版本，25來源語法群尚無群規則通過；Story0訓練及1／2 producer保留已事前固定，舊UI／leveling暴露明列。72個提出樣本不是開戰授權，本契約快照在開戰前只查到training0的3AP／10次報價，後續實際採集另批記錄。各新驗收分子仍0，C6／125及A–H0／8維持。

新增[Story訓練來源與凍結規則](docs/native-story-pilot-rule.md)：Story0真實Replay／context／初始場面已實讀，原生初始化恰一步及整份config CP的已解state、7卡39個有序技能與raw勢力吻合。先前缺匿名歸屬flag的原失敗另留，沒有重寫規則／期待。Story1、2完整期待先正式固定，尚未新增保留開戰；訓練擬合不算B逐關通過或G，所有B分子仍0、C7／125及A–H0／8保持。

[Story1來源與原UI初始化](docs/native-story-ui-initialization.md)新增25項事前raw預測全等與保留的原一步失敗；原UI會先循環處理入場直到Extra旗標成立。依原caller補充的v3在兩次exec後，全state／10卡48技能與整CP吻合，但只列事後校準、不回標原保留成功。Story2尚未Start，必須先發布v3再採；B各完整主分子仍0、C7／125與A–H0／8不升。

[首個逐關來源驗收：桃園結義](docs/native-story2-source-acceptance.md)已由獨立審核接受，B黑箱逐關1／972、boss／mode0／20。預先發布規則及原UI入場循環對上12項raw、13卡61技能與整份CP；群推廣與完整G尚未通過。機器[接受底帳](models/encounter-blackbox-acceptance-20261101-v1.json)保留外生輸入範圍及舊失敗，不把一關成功推成全遊戲完成。

[忽略防禦334完整規格](docs/native-prototype334-ignore-defenses.md)與正式八族查詢已整合：C8／125、原包253／快取256個選定SkillID。真盾仍先吸收，不把無劍當全面真傷。41正式回歸、兩fresh及13CLI通過；測試曾錯期待缺Unknown欄的失敗保留，修測試而未改原API。整體建模仍0／8，B逐關1／972，未進全局最優配隊。

[卡包與卡魂比較範圍](docs/saturday-card-souls.md)已依使用者補充合併「寶庫＝幻境寶庫」；一般450與勢力500共用40魂目標，V6活動2888為另一組14種。指定免費來源、金券排除、整卡四張差集與卡魂效用缺口分開，原四卡條件評級及v8量化來源不改。

[203物理閃避完整規格](docs/native-prototype203-dodge.md)及九族查詢已整合：C9／125、281／283與聯集284分版。已修共用registry的跨版本ID域判別，6300原包203／快取93分開；80項current回歸、兩fresh及13CLI保存結果通過獨立審核，原host彙整錯誤與失敗時期保留。這批不增加B或完整0／8。

[Story3／4兩個新接受案例](docs/native-story34-source-acceptance.md)已按事前發布算法完成38raw、原UI初始化／8卡42技能與整CP；逐關底帳v2為3／972，未推廣整群或完整G。兩場實際次數各耗1；體力淨值含被動恢復，實扣保持未知。

[魔王當頁來源](docs/native-daily-boss-cache-source.md)補到cached1000／40與normal12列各40；當頁未開放試打／挑戰，沒有新戰或支出。cache可能是下一期，未升active／callback／server，80只作條件推導；B3／972、boss0／20及完整0／8保持。

[軍團邪神當頁來源](docs/native-guild-boss-cache-source.md)另取得cached1101／40與guild1100／1101各40。它的UI設定來源與戰鬥callback的normal來源分開；沒有由cache推active／callback／server或80，boss主分子仍0／20。
