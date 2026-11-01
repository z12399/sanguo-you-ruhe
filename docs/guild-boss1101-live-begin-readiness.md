# 新實戰 F(Begin) 的可執行介面：目前缺口與最小閉合

目前**尚不能**把新Begin的完整觀測餵進正式CLI，並稱為同輸入重播。本頁盤點三個實作邊界：新的觀測輸入命名空間、八欄時鐘／原wire Guild入口、真正的Begin–End關聯收集。這是實作前的來源設計；新F入口與收集程式仍未完成，沒有為本次盤點登入或開打。

現有兩種 CLI 輸入各有明確用途。conditional schema2 從凍結的 338 張持有資料組成自己的 Card14，敵卡／位置／第三參數等也有限定；recorded 則只收舊 11 卡、舊來源 pin 和 manual5/2/3→Auto。兩者都不能改個來源路徑，就裝成新的完整 Begin。

舊公開訓練資料的原 tuple 仍為 null，131274920 是來源推導；八個時鐘欄位全部是當時觀測到的零。舊結果時間是 UTC 05:02:50／台北 13:02:50，監工沿用「13:13」標籤，兩者原樣保留。2116 與共享 HP 差 144051 不是新的保留驗證，也不能導出個人 gross 或 server 計分公式。

| 輸入 | 現在能做到 | 新 F 必須補上的部分 |
| --- | --- | --- |
| 完整有序 Card14、裝備、兩方 BP／兵法 | 原 JSON parser 可表示，原 Guild API 可消費 | 新 observed namespace 接收當次完整觀測；不能拿舊 338 值替代。每個 UID 引用保持一致，另證預鎖隊伍與新實例的連結。 |
| 原 tuple、模式、maxTurn | 原 Guild initializer 已能消費 | 直接綁成功 Begin／原 callback；Replay 本身不含 tuple 和 maxTurn。UI HP 或執行後 HP 不是 raw tuple。 |
| RNG | 保存整條 tape，原 setter 會重置原生位置為 0 | 同時保留來源 position 與原 reset 語義。超出現支援的 1..100 不改值、不補帶；中途 position 不冒 resume。 |
| 八個 signed16 時鐘欄位 | JSON 只有六欄，現 Guild 外層嚴拒最後兩欄非零 | 新入口用原 `readDateTime` 解析完整 16B，或原 bareReplay codec。不能算星期／年日，不能拿 End 更新後的時鐘代 Begin。 |
| Card+3a、BP+60、Dialog／特殊表／命令 | 原 wire codec 能表示，現 Guild JSON 路徑只收受限零／空值 | 非零／非空必須保全；需要完整 wire Guild 入口或明確停止，不能 drop。Card+3c..3f 未序列化尾端仍不冒全局無效或 live64B 相等。 |
| 初始控制及手動操作 | 已有 Auto-from-ctor 與舊單場 manual profile | 新場要預鎖實際 controller program 並觀測相符。舊兩個 byte 的窄投影例外沒有自動授權新場；不能一律改成 Auto。 |

`native_wire_replay` 已有可保留上述欄位的純 typed 轉換及原完整 parser。但它的建構器目前會直接寫 opaque／時鐘欄，初始化也只允一般戰鬥；所以不能直接拿來宣告 Guild F 完成。`clock-interface001.public.json` 已保存完整原函式來源及最小八欄方案：先走原 JSON parser，再把來源 16B 交原 `SocketPackageIn::readDateTime`，逐欄回讀，其他值不變；若新場還有非零 opaque，應另做完整 bareReplay parser→Guild 的版本，而非補零。

原收集程式只讀目前 Replay 和戰場，完整 joint fence 證明觀測期間穩定；其本機 `pair_id` 並不是 server transaction ID。程式也明說 tuple 未知、跨視圖實例未閉合、association=false。它沒有收 Begin／End 事件，因而不能作新實戰關聯器。

後續收集應從真正成功 `onWebGuildBossStart` 來源，綁同 callback 的我方最終 deck／BP、敵方 BP、原 tuple、原 `initPlayers→initPlayerInfos→Rand→start`、Replay 寫入與同一 logic generation；再綁該 logic 發出的 End request 和其 response。靜態 VA、原指標用途與完整來源已列在機讀報告。原指標和 UID 只在本機保持關係，公開只用一致別名。若只能取得「最新 Replay＋時間相近的 End」，就保 Unknown，不能把 uuid 或時間戳當唯一證明。若沒有可讀事件 cache，O_RDONLY 輪詢無法保證抓到短暫的 Response 物件，需先評審最小事件觀測設計，這批不自動注入或抓網路。

預鎖流程可以明確落地：開打前固定 F、來源／模型／觀測器、有限積分假說、陣容和控制程式；Begin 後只讓 F 程序接觸完整匿名 Begin。F 保存輸入、原生 raw、整場 CP、D(t) 與預測回執後，另一階段才讀 End 分數。End 即使已封存，也不能流入 F。卡牌／裝備／版本／模式不符、關聯不唯一或缺原始輸入，就保留第一差異並停止，不換 seed、隊伍或模型救結果。

這輪交付的是可實作的來源與介面契約，**不是已完成的新 F**。沒有建立會丟欄的假 normalizer，也沒有改 worker。下一批可按 `interface-contract001.public.json` 做新 namespace、原 8short／wire Guild API 和關聯器，先通純負例與一個離線 main＋完整 CP，才進入實戰許可階段。gross、server 公式、合法性及新同輸入驗收均未升格。


完整來源、clock-interface及End補充見[本批保存索引](../evidence/guild-boss1101-mechanism-followup-preservation-20261101.json)。這是實作前的來源閉合設計，不是新實戰入口已完成；[實戰缺口提案](guild-boss1101-live-gaps.md)仍未執行，沒有額外許可請求或挑戰。
