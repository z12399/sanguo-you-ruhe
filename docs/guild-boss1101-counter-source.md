# 今日張遼：免反擊來源候選與取得邊界

只讀既存反組譯與正式配置／取得查詢，0 VM、ELF及遊戲操作。

7029既有來源條款檢查攻擊者+0x26；完整PassiveSkillAttackIgnoreRevengeCounter建構函式在0xa0315c將owner+0x26寫1，並把自身Prototype設349。快取Skill6005是349，CardBaseInfo直接引用者為賀齊165、魔*關羽141、黃舞蝶315，皆在1至5星組出現。這是免反擊來源的條件連結，尚未獨立閉合factory case到該C1，也沒有新增真實反擊抑制試驗；不把C95／334無視防禦當成同一旗標。

精確取得查詢顯示：三者都不在凍結338持有快照，且屬使用者提供的目前不可取得區間，亦非已確認V6四卡。因而這三個直接起手來源暫不作持有卡方案。這不排除其他臨時／生成／繼承／裝備路徑，不推論server永久不可得，不改卡牌或銘文。

完整函式文字、原XML節點及三份完整有源取得答案見[來源候選](../models/guild-boss1101-counter-source-candidate-20261101.json)。來源連結與取得剪枝已由[獨立24項核對](../evidence/guild-boss1101-counter-source-review-20261101.json)通過；原候選全文保留。factory到C1、旗標經reset保留、實際反擊抑制及所有間接來源仍Unknown，不升為效果驗收。Git確認另留收據。
