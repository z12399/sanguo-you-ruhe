# 闖天關金券階梯重算（2026-12-30）

報告：docs/smash-ladder-20261230.md；隊伍表：docs/smash-ladder-teams-20261230.md。手機離線模擬，未實戰；0.43.3，持卡 evidence/roster-20261226（沙摩柯 77 級），統率 166。

- `summary.json`：報告引用的數字（兩次複驗平均後換算）
- `site-teams.json`：這次換上網站的隊，tools/build_smash_matchup.py 會讀
- `tools/lad.py`：每個持有假設用同樣場數、同一批種子重選整隊（第 180／230 關）；`lads.py` 七階／符文／卡的原位粗篩；`ladm.py` 魔\*孟獲重選；`ladf.py` 共用隊形池選隊並用全新種子複驗；`ladmf.py` 魔\*孟獲複驗；`mkladder.py` 產生總表與隊伍表
- `ladf.json`、`ladf2.json`：兩次複驗（種子 1_390_000_000、1_392_000_000，每格 500 場）。**裡面的「網站現用」有 6 組敵陣（207、308、309、310、315、316）讀到的是搜尋起點，不是網站的隊，不要引用**；`ladw.json` 的對照隊同樣受影響
- `ladw3.json`：改用網站真正的 26 隊重比（換隊以這份為準）；`ladw2.json` 第 149 關前；`ladw4.json` 換隊前後的到達關
- `logs/`：執行輸出。共用程式（eng、core2、up、ladder2、legal）在 smash-timing-20261229、smash-invest-20261228/tools、smash-ladder-20261228、smash-deep-20261228。手機序號已移除
