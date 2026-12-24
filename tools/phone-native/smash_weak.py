"""弱點敵陣重新組隊。敗因幾乎都是我方城牆被打穿，所以只換入有明確用途的卡：
護牆（李儒遷都、董襲死戰、城主、城衛）、禁復活（冥陣）、拖延與收割。用法：smash_weak.py 組號 [關] [2]，第三個參數 2＝以上一輪結果（隊＋兵法＋回合）為底再換一輪"""
import json, sys
import smash_matchup as M
gid = int(sys.argv[1]); fl = int(sys.argv[2]) if len(sys.argv) > 2 else 110
ROLE = ['card111', 'card109', 'card82', 'card220', 'card321', 'card175', 'card232', 'card298', 'card39', 'card211', 'card94', 'card152', 'card150', 'card122']
OUT = M.WORK / f'weak-{gid}.json'; seen = {}; seed = gid * 2_000_000


def ok(t):
    ids = [M.CARDS[k]['card']['id'] for k in t]
    return len(set(ids)) == len(ids) <= 8 and sum(M.CARDS[k]['cost'] for k in t) <= 166


def swaps(t):
    out = []
    for c in ROLE:
        if c in t: continue
        for i in range(len(t)): out.append(t[:i] + [c] + t[i + 1:])
        out += [t[:i] + [c] + t[i:] for i in (0, 2, len(t))]
    return [x for x in out if ok(x)]


def run(name, J, n, keep):
    global seed
    seed += 10_000; u = []
    for j in J:
        if j not in u: u.append(j)
    R = M.batch([(*j, gid, fl) for j in u], n, seed); loss = list(M.LOSS)
    o = sorted(range(len(u)), key=lambda i: -R[i][0])
    print(name, len(u), '種；', flush=True)
    for i in o[:4]: print(f'  {100*R[i][0]/n:.1f}% {u[i][1]}/{u[i][2]} 牆破{loss[i][0]}', '、'.join(M.CARDS[k]['name'] + ('!' if k == 'card224' else '') for k in u[i][0]), flush=True)
    return [u[i] for i in o[:keep]], [R[i][0] for i in o[:keep]]


r = json.load(open('evidence/smash-matchup-20261223/result.json'))[str(gid)]
fix = lambda t: ['card298' if x == 'card317' else x for x in t]
base = []
for t, s, w in r['strategies']:
    if fix(t) not in [b[0] for b in base]: base.append((fix(t), s, 3))
base = base[:3]
if len(sys.argv) > 3:
    OLD = json.loads(OUT.read_text(encoding='utf-8')); base = [tuple(x) for x in OLD]; OUT = M.WORK / f'weak-{gid}-r{sys.argv[3]}.json'; seed += 1_000_000
sids = list(dict.fromkeys([b[1] for b in base]))
run('原隊', base, 200, 3)
a, _ = run('換一張', base + [(x, s, g) for t, s, g in base for x in swaps(t)], 60, 6)
b, _ = run('再換一張', a + [(x, s, g) for t, s, g in a[:4] for x in swaps(t)], 60, 10)
b, _ = run('複選', b, 200, 3)
mv = [(t[:i] + t[i + 1:], t[i], s, g) for t, s, g in b for i in range(len(t))]
c, _ = run('調順序', b + [(q[:k] + [x] + q[k:], s, g) for q, x, s, g in mv for k in range(len(q) + 1)], 60, 8)
c, _ = run('複選', c, 200, 3)
d, _ = run('兵法', [(t, s, g) for t, _, _ in c for s in M.SIDS for g in (3, 4, 5)], 80, 8)
d, _ = run('複選', d + base[:1], 300, 3)
OUT.write_text(json.dumps(d), encoding='utf-8')
F = [80, 90, 100, 110, 120, 130, 140, 150]; J = [(*x, gid, f) for x in d + base[:1] for f in F]
R = M.batch(J, 500, seed + 500_000)
for i, x in enumerate(d + base[:1]): print('驗證', x[1:], [round(R[i * 8 + k][0] / 5, 1) for k in range(8)], '、'.join(M.CARDS[k]['name'] for k in x[0]), x[0], flush=True)
