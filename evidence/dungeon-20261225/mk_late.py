"""合併長期價值 → late.json：clate.py（照實際選卡方式抽樣的持牌）、condlate.json（隨機補牌抽樣）、fp125share.json（全卡池打第 120 關以後敵陣的好陣容占比）"""
import collections, glob, json, shutil
import rogsim as R
W = R.WORK; old = W / 'late_old.json'
if not old.exists(): shutil.copy(W / 'late.json', old)
S = [json.loads(x) for g in glob.glob(str(W / 'clate-*.jsonl')) for x in open(g, encoding='utf-8')]; S = S[-70:]
u, n = collections.Counter(), collections.Counter()
for s in S:
    w = .2 + s['p']; c = collections.Counter(x[0] for t in s['teams'] for x in t[0])
    for x, _ in s['ext']: n[x] += w; u[x] += w * c[x] / len(s['teams'])
a, b, c = (json.load(open(p, encoding='utf-8')) for p in (W / 'condlate.json', W / 'fp125share.json', old))
prior = {x: .5 * a.get(x, .05) + .4 * b.get(x, 0) + .1 * c.get(x, .1) if x in a else .5 * b.get(x, 0) + .5 * c.get(x, .1) for x in set(a) | set(b) | set(c)}
v = {x: (u[x] + 2.5 * prior.get(x, .1)) / (n[x] + 2.5) for x in set(prior) | set(n)}                 # 抽樣少的靠先驗
cl = collections.Counter(); m = 0                                                                  # ceiling.py：卡全開放時打各組呂綺玲的好隊占比
for g in glob.glob(str(W / 'ceil-3*.json')):
    for l, q in json.load(open(g, encoding='utf-8')).items():
        m += 1
        for p, c in q['good']:
            for x in c[0]: cl[R.NAME[x[0]]] += 1 / len(q['good'])
for x in cl: v[x] = v.get(x, .1) + .2 * cl[x] / m                                                  # 呂綺玲占第 120 關後難隊的三成左右，且要湊齊幾張才有效
json.dump(v, open(W / 'late.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(S), '組；長期價值前 45：', ' '.join('%s%.0f' % (x, 100 * v[x]) for x in sorted(v, key=lambda x: -v[x])[:45]))
