"""把後段計畫找到的隊（plan.json 和搜尋時留下的隊）、hard.py 替弱敵陣找到的隊用現在的銘文打過，好的放進助手的隊庫（know.json），第 301 關以後助手才有好的起點。
助手要先關掉再跑（它會自己存隊庫）；跑完重開助手。用法：python seed.py [評估關數…，預設 320 355 390]。SG_WORK＝助手的工作資料夾（試跑時指到複製的資料夾）。"""
import collections, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; ENG = HERE.parents[1] / 'tools' / 'dungeon' / 'engine'; sys.path.insert(0, str(ENG))
import rogsim as R, know

P = Path('E:/sanguo-you-ruhe/outputs/phone-native/rog-0102/plan'); A = [int(x) for x in sys.argv[1:]] or [320, 355, 390]; lines = lambda f: [json.loads(x) for x in open(P / f, encoding='utf-8') if x.endswith('\n')] if (P / f).exists() else []
t0 = time.time(); S = json.loads((R.WORK / 'page.json').read_text(encoding='utf-8')); own = {c: i for c, i in S['owned']}; K = know.Know(); T = collections.defaultdict(dict); d = json.loads((P / 'plan.json').read_text(encoding='utf-8'))
for l, v in d['sh'].items(): [T[int(l) % 1000].setdefault((tuple(t), sid)) for t, sid in v]
for k in ('top', 'toph'): [T[int(l) % 1000].setdefault((tuple(x[1]), x[2])) for l, v in d.get(k, {}).items() for x in v]
for l, _, t, sid, *_ in lines('plan-found.jsonl')[-400:]: T[l % 1000].setdefault((tuple(t), sid))
for l, v in lines('pickteams.jsonl')[-700:]: [T[l % 1000].setdefault((tuple(t), sid)) for t, sid in v]
for f in P.glob('hard-*.json'): [T[int(k.split(',')[0]) % 1000].setdefault((tuple(c for c, _ in x[0]), x[1])) for k, v in json.loads(f.read_text(encoding='utf-8'))['T'].items() for x in v]      # hard.py 找到的
print('計畫裡現在湊得齊的隊：', sum(all(c in own for c in t) for v in T.values() for t, _ in v), '（全部 %d）' % sum(map(len, T.values())))
for a in A:
    ids = R.level_ids(a); X = list(dict.fromkeys(((l, a), K.fit([(c, own[c]) for c in t], a), sid) for l in ids for t, sid in T.get(l, {}) if all(c in own for c in t))); X = [x for x in X if (x[1], x[2]) not in K.T[x[0]]]; b0 = {l: K.best((l, a), own)[0] for l in ids}
    for q, m in ((16, 20), (80, 6)):
        z = K.rate(X, q, 40 + q, 'sd', keep=False); by = collections.defaultdict(list); [by[x[0]].append((w + .02 * g, x)) for x, (w, g) in zip(X, z)]; X = [x for v in by.values() for _, x in sorted(v, key=lambda y: -y[0])[:m]]
    K.rate(X, 200, None, 'sd'); b = {l: K.best((l, a), own)[0] for l in ids}; o = sorted(ids, key=lambda l: b[l])
    print('第 %d 關：放進 %d 隊，平均 %.1f%% → %.1f%%；最弱 %s' % (a, len(X), 100 * sum(b0.values()) / len(ids), 100 * sum(b.values()) / len(ids), ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * b[l]) for l in o[:14])), '%.0f 秒' % (time.time() - t0), flush=True)
K.save(True)
