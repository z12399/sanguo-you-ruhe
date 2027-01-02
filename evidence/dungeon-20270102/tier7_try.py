"""只試機制上說得通、或上一輪後段常用的七階裝法，看第 202～261 關少用幾次重置或刷新（2027-01-02，第 182 關的 63 張牌）。
用法：python -X utf8 evidence/dungeon-20270102/tier7_try.py <有 page.json 和 know.json 的資料夾，請用複本>。真的用手機，約一分鐘，順位排在助手後面。"""
import json, os, sys, time, types
from pathlib import Path
W = sys.argv[1]; os.environ.update(SG_WORK=W, SG_NICE='10'); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import job, know, names as N, picks, rogsim as R
P = json.load(open(W + '/page.json', encoding='utf-8')); own = {c: i for c, i in P['owned']}; K = know.Know(); job.TL.bg = True; t0 = time.time(); X = 202
I = {N.i(R.INAME[i]): R.INAME[i] for i, r in R.INS.items() if r == 7 and R.INAME[i] in R.IID}; C = {N.c(c): c for c in own}
W1 = [('司命#', '于吉 南華 董襲 張溫 左慈'), ('金蟾#', '卑彌呼 甄姬 沙摩柯'), ('合道#', '辛憲英 孫權 王越'), ('刻死#', '呂綺玲 曹彰'), ('星祈#', '呂綺玲 小喬'), ('渾沌#', '朱然 沙摩柯 卑彌呼'), ('饕餮#', '左慈 董白 沙摩柯'), ('極武#', '賀齊 朱然'), ('誓仇#', '曹彰 卑彌呼'), ('妖智#', '王越 諸葛果'), ('狂刺#', '董白 曹彰'), ('飛軍#', '張溫 賈詡'), ('檮杌#', '賈詡 諸葛果'), ('蝟甲#', '沙摩柯 曹彰'), ('玄甲#', '沙摩柯 于吉')]
only = {(I[i], C[c]) for i, L in W1 for c in L.split() if c in C}; miss = [c for _, L in W1 for c in L.split() if c not in C]
pts = picks.slim(know.points(X, picks.horizon(X))); print('關', P['stage'], '牌', len(own), '要試', len(only), '沒有的卡', miss, '評估點', len(pts), '現有平均 %.3f' % picks.avg(K, pts, own), '總共預期 %.2f 次' % K.spend(pts, K.base(pts, own)), flush=True)
r = picks.pick_ins(types.SimpleNamespace(step=lambda *a: None, want=False, best=''), K, own, list(I.values()), X, scan=dict(only=only, stop=lambda: time.time() - t0 > 540))
print('花 %.0f 秒，%.0f 萬場' % (time.time() - t0, job.BG['fights'] / 1e4), '停掉了' if r is None else '')
for (i, c), g in sorted((r or {}).items(), key=lambda x: -x[1]): print('%s → %s%s｜少用 %.2f 次＝眼前 %.2f＋後段 %.2f' % (N.i(i), N.c(c), '（蓋掉%s）' % N.i(own[c]) if own[c] else '', g, g - picks.late_gain((i, c), own, X), picks.late_gain((i, c), own, X)))
print('看不出好處的', [N.i(i) + '→' + N.c(c) for i, c in only if (i, c) not in (r or {})])
