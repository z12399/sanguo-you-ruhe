# 今日張遼邪神：離線基準與完整同輸入重播

2026-11-01，Google國際Android0.43.3／102、凍結31ee原生庫。以已保存訓練輸入執行本地原程式，沒有新增登入、試打、挑戰或次數消耗。這批推進今日1101的D／E／F／G觀測與H度量子域；焦點輸入0／14、可換陣容正式CLI0／1、C10／125、A–H0／8及server積分Unknown保持。

固定586 Lv80五星＋587 Lv80三星×4、mode8來源上下文、牆500M、max native80。T=131274920為這筆保存案例的來源推導，原raw response tuple仍未知。先完整比較第一次手動停點，再套保存的Auto控制；不以舊5／2／3阻擋任意新陣容。此頁初稿時新持有分支尚待原生測試；後續[兩卡格式案例](guild-boss1101-conditional-input.md)已獨立590核過，正式一指令CLI整合仍待完成。

| 核對項 | 本次結果與範圍 |
| --- | --- |
| 原生完整終局 | main1＋完整冷配置CP1，各778次exec、779個完整視圖 |
| 第一次可比較停點 | step23、turn5／phase2／next3，原state、metadata、base wait、boss flags及controls全等；第一個可比偏差為null |
| 重播 | 兩份完整解壓語義及gzip bytes全等；不宣稱所有guest終局memory逐byte已比 |
| 終局 | native32／UI16，我方死亡、非超時、我方敗北；這是離線結果，舊UI沒有保存可比終局 |
| HP基準 | prestart500000000→setup T131274920→終值131130869；戰鬥net144051；setup差額不算傷害 |
| 新觀測完整性 | 每場3297事件、870對API、505對skill，400個HP stores，0未閉frame／store |
| 預算事件 | 每場新3297＋內建911，兩場合計8416；不能把8416冒成新observer單場數 |
| 審核 | 422項完整raw／來源／配對核對通過；原生新增由root執行，審核者0新VM |

同一主王有67筆base呼叫，正回傳與store-settled可用HP候選皆144051；護衛216筆回傳325455、敵牆12筆回傳34400。這三項與請求、raw signed store、net及完整gross分欄。通用gross仍null，負HP／保命修正與同目標重入不能用瞬態store總和補成gross。

原王候選量的已解來源為：normal鏈73307、護衛221分攤53498、342代牆1054、其他已解析divine4614；原metrics的Unknown11578保留不改。獨立補註再分出4次百分比20%×basis7000＝5600，以及7次receiveMagicDamage原callsite各854＝5978。魔法外層有135／P2 context，但不能只靠outer stack冒作直接caller。全部六項相加144051；此分拆是保存訓練場觀測，不是全技能分支或未見實服驗收。

逐回合資料見[曲線CSV](../evidence/guild-boss1101-baseline-curve-20261101.csv)；欄名保留candidate，按事件所屬UI回合累積，不假稱每回合結束HP或certified gross。

## 九技與造牌的實際觀測

945普通入場exec4次；7026主王死亡增攻onTrigger／exec各5；7028主王exec11；7029反擊onTrigger／exec各11；7013代牆各2；7023護衛分攤各42；2200豪氣各13。其他實例也可能使用同ID，這裡按原敵方alias計數。1003／2207不靠exec入口驗收：原consumer在20%路徑分別4次要求1400、16次要求400，對應basis7000／2000，不能說無exec即無效果。

上述是自然觸發的選定分支；尚有精確API對照、反向條件、取整及NoPassive等分支待差分，不宣告九技全分支驗收。人讀全規格、55條敵方規格與14條共用排程見[機制表](guild-boss1101-mechanisms.md)。

這場兩次造牌均在我方：step57的徐庶Card61／2784(P94)造諸葛亮10；step753的左慈64／2869(P346)→2886(P100)造587複製卡。真producer返回64位X0並與owner、zone交叉對照。後者當下AT／HP1、maxHP300000，source當時已在grave3；普通945並未因此多一次exec。它不是敵方追加護衛。召喚物最後消失的完整原因及專用dying deque範圍仍Unknown。

## 積分與後續缺口

舊實測個人+2116與共享net144051只作訓練來源；新原生沒有server結算。三個gross積分假說仍null，現有request逐call取整假說5006不等於2116；沒有倒算倍率、挑target、套3%或以184000硬配。新UI每100傷1分及蜀／群每張3%文字另有唯讀證據，計數、聚合、取整、伺服器調整與gross關係保持Unknown。

剩餘工作：任意338持有輸入的實際原生終局／CP與正式一指令入口、九技的預定API差分，以及伺服器計分所需的最小實戰校準。活動開放不妨礙前兩項。新增實戰仍先固定預測及具體缺口，再等使用者同意；本批未提出或消耗新次數。

完整[獨立收據](../evidence/guild-boss1101-native-baseline-independent-20261101.json)、[安全結果](../evidence/guild-boss1101-native-baseline-observation-20261101.json)、[原始raw及別名](../evidence/guild-boss1101-native-baseline-preservation-20261101.json)與[84份後端來源全文](../evidence/guild-boss1101-native-backend-sources-20261101.json.gz)均可追溯。正式已存code／XML／模型的116 pins另隨plan保存；原始33MB主場／CP與81MB journal以gzip完整保留，沒有截圖或帳號識別。
