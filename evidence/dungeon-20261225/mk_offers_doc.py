"""把今天的實機 CardPool.xml／Inscription.xml 整理成 docs/dungeon-offers-20261225.md。"""
import collections, re, opencc
import rogsim as R
T = lambda s: opencc.OpenCC('s2tw').convert(s or '').replace('纹', '紋')
RK = {4: 'S', 3: 'A', 2: 'B', 1: 'C', 0: 'D'}
DESC = {}
for l in open(R.HERE.parent / 'dungeon-20261212/inscriptions.txt', encoding='utf-8'):
    p = l.rstrip('\n').split(' ', 3)
    if len(p) == 4: DESC[p[2]] = p[3]
def names(ids): return '、'.join(T(R.NAME[i]) for i in ids)
def by_rank(t):
    g = collections.OrderedDict((k, []) for k in 'SABCD')
    for i in R.POOL[t]: g[RK[int(R._card[i]['Rare'])]].append(i)
    return {k: v for k, v in g.items() if v}
band = {0: '開局 20 選 8，過第 5、10、15 關後', 1: '過第 20、25、…、45 關後', 2: '過第 50、55、…、95 關後', 3: '過第 100、105、…、295 關後', 4: '過第 300 關後'}
o = ['# 探地牢：每一段會出現哪些卡和銘文（2026-12-25）', '',
     '來源：今天從實機抓的 `CardPool.xml`、`Inscription.xml`、`RogInfo.xml`（0.43.3.26）。', '',
     '- **已確認：** 每個卡池的名單、每階銘文的名單、每段的敵陣名單。',
     '- **已確認（2026-12-27，用這週整輪的紀錄核對）：** 每次選卡的候選都在下面寫的那個卡池裡，已經有的卡從沒再出現。池 4 從過第 300 關後開始：第 301 關前第一次看到關平、曹植，之前第 101～296 關前的 40 次 5 選 1 都沒出現過池 4 多的 4 張（關平、黃舞蝶、曹植、魔孟獲）。',
     '- **出現機率：** 設定檔的池子只有名單，沒有權重。第 101～296 關前實際開出 S 級 183 張、A 級 12 張，照平均抽應該是 184.7 和 10.3，看起來就是從還沒有的卡裡平均抽。', '',
     '## 時間表', '',
     '| 時機 | 拿到什麼 |', '|---|---|',
     '| 開局 | 20 張選 8 張 |', '| 過 5 的倍數關（100 關以前） | 8 張卡選 2 張 |', '| 過 5 的倍數關（100 關以後） | 5 張卡選 1 張 |',
     '| 其他每一關 | 5 個銘文選 1 個，裝給一張卡（一張卡只有一格，新的會蓋掉舊的） |', '', '## 卡池', '']
for t in range(5):
    g = by_rank(t)
    o += ['### 池 %d：%s（%d 張）' % (t, band[t], len(R.POOL[t])), '']
    o += ['- **%s（%d）：** %s' % (k, len(v), names(v)) for k, v in g.items()] + ['']
o += ['## 銘文', '', '四階 48 個、五階 68 個、六階 35 個。第 1～20 關是四階，第 21～50 關是五階，50 關以後五、六階混出（活動說明原文；這週第 2～20 關前的 80 個全是四階、第 21～50 關前的 120 個全是五階）。', '',
      '**第 200 關後還會出「#」級（設定檔的第 7 級，20 個）**：活動說明沒有寫，2026-12-26 第 202 關前的 5 選 1 第一次看到「女緣#」。以前以為「#」只有敵方有。統率多 3 點（五、六階多 2 點，`CommonConfig.xml` 的 `InscriptionCost`）。', '',
      '**出現機率**：第 52～201 關的 120 次 5 選 1 共 600 個，五階每種平均出現 5.90 次、六階 5.69 次，看起來是整池平均抽。照這樣算，第 200 關後池子有 123 種，每次 5 選 1 平均會有 0.8 個「#」。第 202～400 關的 800 個：五階 457、六階 217、「#」126，照平均抽應該是 442、228、130，相符。', '',
      '**第 400 關後再換一次池子（2026-12-27 第 402～410 關前，8 次共 40 個）**：五階不再出現，改成六階 18 個、「#」19 個、「*」3 個（絕刃*、激勵*、天機*）。「*」是設定檔的第 8 級，共 11 個，統率也是多 3 點；活動說明沒有寫。只看過 3 種，各種機率是否相同還不知道。', '']
for tier in (4, 5, 6, 7, 8):
    o += ['### %s' % ('「#」級（第 200 關後）' if tier == 7 else '「*」級（第 400 關後）' if tier == 8 else '%d 階' % tier), '', '| 銘文 | 效果 |', '|---|---|']
    for i, r in R.INS.items():
        if r == tier and i in R.INAME: o.append('| %s | %s |' % (T(R.INAME[i]), T(re.sub(r'\s+', ' ', DESC.get(R.INAME[i], '（設定檔無說明）')))))
    o.append('')
(R.HERE.parents[1] / 'docs/dungeon-offers-20261225.md').write_text('\n'.join(o), encoding='utf-8', newline='\n')
print(len(o), '行'); print('\n'.join(o[:22])[:1800])
