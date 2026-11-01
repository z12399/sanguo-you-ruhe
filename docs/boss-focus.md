# 魔王與軍團邪神：目前研究入口

最新目標是**王本體總傷害最大化**。依使用者修正，改以[機制鏈與資源循環](boss-mechanism-engines.md)探索長戰成長、生存／輸出邊界及短戰爆發，先驗因果與回本時間，再比較傷害曲線。單槽替換與牌序留作特定機制的控制；本階段使用者自行登入遊戲，研究端只做離線模擬，不登入、重連或使用挑戰次數。

依使用者2026-11-01 11:55指示，主線為魔王（含週六）與UI「軍團邪神」。來源各分12個SpecialBoss＋2個GuildBoss；另6個GuildInstance是不同入口，即使同為1100／1101也不混算。完整[來源分類](../models/boss-focus-cohorts-20261101-v1.json)、[技能優先索引](../models/boss-owned-priority-families-20261101-v1.json)與[canonical fullref對照](../models/boss-focus-canonical-source-aliases-20261101-v1.json)可查，原來源／builder與獨立審核另保於sourcearchive。

焦點輸入接受0／14、群規則推廣0／14。這個分子要求事前固定規則與真實最終敵Card／技能、覆寫、實際callback回合上限、特殊卡及召喚逐項核對。XML引用圖、當頁快取與給定response的接收端都不能增加分子。UI軍團邪神讀guild表，但戰鬥callback的normal selector需另驗；顯示40回合不自動當actual80。

338持有快照有1320有序出生技能槽、767唯一SkillID、102族；加上候選敵方聯集111族。327相同輸入沿用與11新增原生出生分列，這是凍結profile的出生來源，沒有宣稱338 fresh重跑、當前完整effective技能或server配裝合法。卡746的XML★5／配置只有★1–3、三個未有同profile getter的pool、runtime Card70空SkillID仍保留。

軍團邪神的client原文與實頁規則均報每100傷害1分、每輪10次。此次張遼實頁顯示HP500000000／500000000、40回合，蜀國／群雄每張積分+3%；這些屬當頁來源。完整取整、傷害聚合、治療與過量傷害處理、加分順序及server積分對照仍Unknown，不能直接用HP差／100宣稱實得積分。讀頁沒有消耗次數。

後續先固定預測，再做一次有界training採集；原GuildStart tuple未證前保null，不用已覆寫的current tracked HP或任意正值補它。相關技能、入場／目標／狀態／抗性／傷害與玩家成本同步建模。量測足夠即可針對持有卡做條件配隊，逐項報傷害、可驗積分、輸入版本、假設與未知，不必等待全部125族／972關。

一般Story／legacy新採集、群推廣與地牢新工作依指示暫緩；原3／972保留，不算失敗。V6活動包為2888元寶（使用者提供），4888已更正；可購時段、抽樣與原[週六四卡條件評級](saturday-boss-evaluation.md)各有來源，不從價格更正推強度或獨占。

已完成[持有快照內16組週六比較](owned338-saturday-comparison.md)：32條件、2必要控制與1CP，限定原養成／裝備及兩條探索帶。成本165的關索36／諸葛果155組在兩帶均高於成本133原六卡控制；未升格完整模式合法性、server積分或最優。
