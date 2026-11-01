# 加攻／加生命：已驗分支與完整族缺口

Google國際Android 0.43.3／102，原庫SHA256 `31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a`。兩份凍結配置各有277個P43定義、九種參數形態。這批已完成兩版有界原生對照及獨立審核，**完整C43仍未接受，完整可讀規格保持11／125**。正式焦點輸入0／14、條件可模擬14／14及A–H整體0／8不變。

全程離線：直接讀保存配置，於CPU模擬器執行原始戰鬥函式，不需要Computer Use、登入、開放時段或挑戰次數。沒有改卡牌、銘文或帳號資源。原生能執行和完整理解全族分開驗收。

## 人讀機制

P43先檢查原有序Condition，再決定加成數額及受者。`p2=0`採固定量；`p2=1`採施術者AttackBase或HPBase的比例，以float32除100、乘基礎值，再向零轉成signed32。ConditionStar啟用時，在轉整數之後才作W32星數乘法。不能把當前攻擊或最大生命當成比例基數，也不能把Python任意精度整數當作原生溢位規則。

`p3=0`寫storedAT；`p3=1`同額改currentHP及maxHP，HPBase保持原值。後者直接改屬性，沒有呼叫一般治療API。`p5=0/1/2`分別選自己、場上Count名、場上最高總AT者；最高者helper用嚴格較大比較，平手保留先遇到者。Count抽選與場上最高者是兩條不同路徑，不能共用同一個隨機抽樣假設。

Condition是有順序、共享見證實例集合的逐條檢查。直接匹配可跨條件重用同一實例；卡名條件只取第一個同CardID者。P500／501可讓候選滿足勢力／性別匹配，但沒有改寫角色真正的勢力或性別。P502補位讀完整技能向量的第一個P502；已用見證可能立即失敗，非施術者且p1=1則可提前使餘下條件通過。不能改寫成一般AND／OR、全域配對或「失敗就另找下一張」。

五個a77／ConditionStar定義3256–3260在直接匹配Card77時只取第一個77的星數；缺77時仍可走P502補位，實際乘數取原條件helper累積的星數。009已有無77、由Card160補位後3256實增300的案例。Summon旗標表示入場排程，不代表P43會召喚卡牌。普通與入場caller、NoMagic等共用gate及重設流程仍各自保留；這批不宣稱成長跨死亡、復活、複製及任意reset永久保存。

完整逐參數資料見[來源規格候選](../models/prototype43-readable-source-0433-draft-v2.json)、[Condition規格](../evidence/prototype43-bounded-20261102/condition-grammar-source.json)及兩版[literal原包映射](../evidence/prototype43-bounded-20261102/literal-map-packaged.json)／[快取映射](../evidence/prototype43-bounded-20261102/literal-map-runtime.json)。每版277列完整enriched原文由[可逆壓縮資料](../evidence/prototype43-bounded-20261102/complete-enriched-rows.json)保存；原始10欄沒有縮成描述文字。

## 實際完成範圍

| 批次 | 每版實際範圍 | 接受邊界 |
| --- | --- | --- |
| 008 | 每pass277個原factory建構／刪除、58項API案例、1個完整自然終局；main與整份cold CP各一次 | 每版61組保存gzip、解壓bytes及完整物件全等；不是全部guest RAM比較 |
| 009 | 每pass另12項P500／501／502條件API案例；main與整批cold CP各一次 | 每版13對保存結果全等；沒有重跑008，也沒有新增整場終局 |

008的完整自然案例將Card49放在普通牌庫，原等待值2，依原抽牌／等待／入場caller在UI第3回合入場；1631原生入場技能一次使三位受者各增currentHP／maxHP 1400。3256另有四次自身各增300的實際觸發。全部原出生技能保留；原先initial extra入口沒有排入該入場技，兩個入口不混同。

009分別檢查勢力與性別的匹配／不匹配、502普通補位、補位不足、非owner提前成功、owner不能走該捷徑、第一個502的雙向順序，以及碰到已用第一位即失敗而不救用後方未用者。每版各自核對自己的原始資料，沒有用另一版結果代替。[runtime審核](../evidence/prototype43-bounded-20261102/runtime009-independent-actual.json)861項與[原包審核](../evidence/prototype43-bounded-20261102/packaged009-independent-actual.json)918項均零失敗；數量是該批檢查數，不能加成技能覆蓋率。

[008根採納](../evidence/prototype43-bounded-20261102/parent008-root-adoption.json)、[009根採納](../evidence/prototype43-bounded-20261102/condition009-root-adoption.json)及[現行有界接受層](../models/prototype43-bounded-acceptance-20261102-v1.json)分開保留。原source稿、runner結果中的draft／pending是當時狀態，沒有回寫；published exact alias與壓縮來源可核原bytes。

## 沒有以正常小數值代替的大值分支

真來源Card567的HPBase為1,000,000,000，Skill1268取250%，float32結果為2,500,000,000，已超過signed32正範圍。這不是任意捏造的畸形server值。目前該轉換點的W20、FPCR／FPSR及後續writer行為尚未實測，**保持Unknown**；不能由host `int()`或未確認的飽和值補入。

[四項數值控制來源](../evidence/prototype43-bounded-20261102/numeric-controls-unexecuted-source.json)已保存，候選runner未執行。依監工#11，本批不再開C43 native epoch；完整十二項來源／動態聯審及其他未觸極值／生命週期域也不冒充通過。後續工作回到持有卡高覆蓋P61、P346、P250與14個既有基準的終局瓶頸。

006的host檢查誤把88B請求與96B配置extent混同；007原案例則用了不派發active Summon的initial extra入口。兩次失敗、審核器的原排序誤判及metadata修正均保存，沒有把partial／posthoc改稱完整成功。詳見[原始檔與失敗保存](../evidence/prototype43-bounded-20261102/local-preservation.json)及[來源閉包索引](../evidence/prototype43-bounded-20261102/source-closure-index.json)。大raw／journal及可逆ZIP留本機，Git只存小型來源、接受與索引。

本批推進C／D／E／F的明確子域，完整C分子不增加；玩家合法性、server輸入、gross及積分公式保持原缺口。不由這些API案例產生配隊強度排名。
