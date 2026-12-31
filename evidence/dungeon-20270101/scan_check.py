"""查「用得到的銘文」這張表準不準：拿一份助手紀錄的副本，照背景的做法把全部銘文試一遍，再把表上每一種裝法用全新的亂數、很多場重打一次。
用法：python -X utf8 evidence/dungeon-20270101/scan_check.py <有 page.json 和 know.json 的資料夾> [重打場數]。只讀那個資料夾，不會改到；真的用手機，大約三分鐘。"""
import json, os, shutil, sys, tempfile, time, types
from pathlib import Path
src = Path(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 500; W = Path(tempfile.mkdtemp(prefix='sg-scan-')); [shutil.copy(src / f, W) for f in ('conflict.json', 'fp125ins.json', 'late.json', 'know.json', 'page.json')]
os.environ.update(SG_WORK=str(W)); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import bg, job, know, names as N, picks
P = json.load(open(W / 'page.json', encoding='utf-8')); own = {c: i for c, i in P['owned']}; st = P['stage']; K = know.Know(); K.scan = None; b = bg.Bg(K, lambda: (own, st)); job.TL.bg = True; t0 = time.time()
while b.scan(own, st): print('%4.0f 秒 %s' % (time.time() - t0, b.doing), flush=True)
L = {(i, c): g for i, c, g in K.scan['gain'] if g - picks.OVER * bool(own[c]) >= picks.SKIP}; print('第 %d 關、%d 張卡：整輪 %.0f 秒，%.0f 萬場，表上 %d 種' % (st, len(own), time.time() - t0, job.BG['fights'] / 1e4, len(L)))
picks.SCAN_RUN = dict(rounds=((200, -99, 99),), fair=(n,), far=(200, n)); picks.SKIP = -99      # 挑選 200 場、打分數另外 n 場，全部都回報，不篩
r = picks.pick_ins(types.SimpleNamespace(step=lambda *a: None, want=False, best=''), K, own, list(dict.fromkeys(i for i, _ in L)), st, scan=dict(only=set(L), stop=lambda: False)) if L else {}
late = lambda k: picks.late_gain(k, own, st)               # 後段的分數是查表來的，兩邊一樣；要核對的是「眼前」那部分
print('銘文→卡｜後段｜眼前：表上｜眼前：重打 %d 場' % n); [print('%s→%s%s｜%.2f｜%.2f｜%.2f' % (N.i(k[0]), N.c(k[1]), '（蓋掉%s）' % N.i(own[k[1]]) if own[k[1]] else '', late(k), g - late(k), r.get(k, 0) - late(k))) for k, g in sorted(L.items(), key=lambda x: -x[1])]; shutil.rmtree(W)
