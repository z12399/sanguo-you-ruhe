# 1005六卡對照：加攻與借攻沒有接成循環

2026-11-02，Google國際客戶端0.43.3／102、原生庫31ee、runtime-cache固定來源。這是持有卡完整隊的條件比較，目標為原王本體累積已知傷害。兩個新增情境均由正常CLI完成main及完整cold checkpoint重播，通過原始串流、輸入與報表的獨立核對；全程離線，沒有登入、Computer Use或消耗挑戰次數。

本次假說是：甄姬借取友軍攻擊輸出，配合貂蟬的主動群體加攻，讓加攻經後繼借攻傳到敵方。366／P43的Summon欄為空，並非入場技；371／P94才是另列的入場召喚。固定隊伍內，貂蟬確實對五張友卡各加480，但時間落在甄姬最後一次借攻之後，沒有後繼輸出。機制及傷害提升兩類條件都未達，不將此組合列為已成立循環或推薦。

## 原隊與對照

| 情境 | 原持有alias，順序固定 | 成本 | 原王已知候選傷害 | 終局UI回合 | 條件估分 |
| --- | --- | ---: | ---: | ---: | ---: |
| B0，沿用已存基準，沒有重跑 | card47、card260、card192、card194、card190、card214 | 123 | 8653 | 14 | 85–86 |
| B1，B0第二槽換甄姬 | card47、card212、card192、card194、card190、card214 | 123 | 3266 | 12 | 32–32 |
| A，B1第五槽再換貂蟬 | card47、card212、card192、card194、card60、card214 | 120 | 866 | 10 | 8–8 |

alias是匿名持有實例，不能當作CardID。B0為孫尚香／諸葛果／呂布／董白／王越／龐德；card212為甄姬、card60為貂蟬。三隊沿用同一card192呂布：CardID25、Lv70、一星、原銘文2241、rune0。原卡其餘14欄與配裝保持事前來源，不新增或改動既有銘文。

這是整張卡替換的比較：技能、等待、入場占位、召喚、治療、控制與亂數消耗會一起改變。A比B0少7787、比B1少2400，差額不能解釋成P43單技能的純收益，更不是VIP或稀有卡投資結論。初始亂數帶相同不表示後續消耗位置相同。

## 可檢驗的機制斷點

事前判準M1要求加攻後有同一存活物件被後繼1108借攻讀用；M1_primary進一步要求傷害到原王；M2要求跨至少兩個UI窗口重複接起。這些判準沒有在看到結果後改寫。

| A的保存順序 | 已核對事件 | 結果 |
| --- | --- | --- |
| 最後一次1108／P97 | event448、step160、UI7 | 後繼direct Divine449→BASE450命中原隨從Card136，請求3412；不是原王592。 |
| 唯一366／P43 | event498、step176、UI7 | entry499、501、503、505、507對五張友卡各寫入storedAT +480。 |
| 之後直到終局 | step355、UI10 | 沒有後繼1108，也沒有第二個366窗口。 |

因此M1、M1_primary及M2均不成立。這個先後證據不需要猜測借攻到底選了哪個donor。直接getAttack的物件／回傳與早期queued wall的producer在本epoch沒有專用tap，根採納層均保持Unknown；分析作者的來源縮約另行保留，不冒充直接觀測。

P43的實際五筆變化為孫尚香930→1410、甄姬866→1346、呂布1950→2430、董白1920→2400、貂蟬663→1143；基礎與暫時攻擊欄不變。366原參數為`[480,0,0,5,1]`，不是480%；完整原技能與呂布條件保留。API是void，增攻量由同一物件前後欄位讀回確認，不以W0當增量。

原2253／P344的raw40與latch保留，沒有改用文字45%或假設無限幾何成長。其存在沒有讓本次貂蟬再施放366。P97的Divine呼叫也不能解釋為全域無視一切減傷或不觸發任何間接反應。

## 傷害曲線與整隊差異

A的D(t)在UI0–6為0，UI7增加866，直到UI10不再增加。B1同樣UI7先得866，UI8另增2400，到UI12為3266。B1多出的兩筆原王BASE為1400與1000，分別有332／P60百分比路由及龐德普通攻擊的保存父鏈；不能全部歸因為少放一張加攻卡。

A在UI7先讓貂蟬占場，龐德仍在手牌；B1相同位置先上龐德。兩隊的終局也不同：A牌庫／手牌／場上皆空而城牆仍有16384，B1城牆為0而場上仍有一張。兩隊都沒有打滿40回合，入場與生存條件比紙面倍率先限制了這條鏈。

表中傷害只在原王物件身分成立時，採用保存的內層BASE已知settled candidate；不把外層Divine、隨從、召喚物或未知wall歸因重複相加。A的王HP整段淨減為−1534、B1為866，均不等於上述傷害。回血、修正與同段加血使HP淨差不能直接代替攻擊累積量。

條件估分沿用報表明示的目標範圍、取整與加成假說，尚未校準；server gross及積分公式仍為null。這兩個條件案例不增加14目標分母，也不使完整可讀技能族、正式輸入或A–H通過數升格。

## 查詢、重跑與證據

目前保存的兩份完整小結果包包含原summary、完整逐UI曲線／CSV、估分、假設、effective scenario、prepare／actual request及native result，並逐份保留原bytes／SHA；不依賴查詢時讀取ignored原始輸出。原大串流、主CP、分析版本及失敗讀稿留在本機，公開索引提供精確位置與雜湊。

- [根採納與機制判準](../models/saturday1005-growth-export-acceptance-20261102-v1.json)、[事前計畫](../models/saturday1005-growth-export-preregistration-20261102-v1.json)、[獨立接受](../evidence/saturday1005-growth-export-20261102/independent-acceptance.json)。
- [A結果與曲線](../evidence/saturday1005-growth-export-20261102/A-result.json)、[B1結果與曲線](../evidence/saturday1005-growth-export-20261102/B1-result.json)、[原B0](../evidence/boss-target-native-20261102/special1005-result.json)。
- [正常離線CLI](boss-rotation-offline.md)、[target查詢](boss-target-query.md)。原兩場的執行epoch為boss-v8，日後入口版本另列，不能回寫原始請求。

```powershell
$env:PYTHONPATH = 'src;outputs/native-oracle-deps'
$env:PYTHONIOENCODING = 'utf-8'
python -m sanguo.query target 1005
python -m sanguo.guild_boss run --scenario models/boss-rotation-special1005-scenario-20261102-v2.json --lineup card47 card212 card192 card194 card60 card214 --library E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so --out outputs/local-growth-A-new
```

重跑指令產生新的本機離線執行，輸出目錄須未存在；不登入、不花挑戰次數。原兩場仍各有一個main及一個完整coldCP，重跑不是本批已執行次數。未知server輸入、全分支、完整P43／P97／P344與其他牌序、養成及敵人不由這兩場推廣。本線依事前條件結案為負結果，不追加改seed、刪技能或改裝備救線。
