"""「同一種銘文轉給別人、原本那張改裝別的」兩步一起算，比一步一步算最多多省幾次（上限）。
做法：最難的 10 組敵陣各拿現在最好的一隊，隊裡每張有銘文的卡 A 換成 X：(甲) 直接換，原本的銘文 h 沒了；(乙) 同時把 h 裝給同隊最適合的人。
每組敵陣只算有變好的、接手的人可以每組不同，所以是上限。加總時不同的改法可能幫到同一組敵陣，會重複算，所以加總更是寬鬆的上限。
用法：python -X utf8 two_step.py <放了 page.json、know.json 的複本資料夾>。用真的手機，順位排在助手後面；不寫回任何檔。"""
import json, os, pathlib, sys, time, collections
W = sys.argv[1]; os.environ.update(SG_WORK=W, SG_NICE='10'); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import job, know, names as N, offer, picks, rogsim as R
from picks import B as BR
P = json.load(open(W + '/page.json', encoding='utf-8')); st = P['stage']; own = {c: i for c, i in P['owned']}; X0 = st + ((st - 1) % 5 == 0); K = know.Know(); job.TL.bg = True; t0 = time.time(); use = know.use
pts = picks.slim(know.points(X0, picks.horizon(X0))); say = lambda *a: print('%4.0f 秒' % (time.time() - t0), *a, flush=True); full = [0]
bad = lambda i, c: R.IID[i] in BR.C[R.CID[c]]; cost = lambda t: sum(map(know.cost, t)); sc = lambda v: v[0] + .02 * max(-1, min(1, v[1] / 3))
def rate(X, n):
    X = list(dict.fromkeys(X)); m = max(20, 9000 // n); out = {}; sd = K.turn()
    for a in range(0, len(X), m): out.update(zip(X[a:a + m], K.rate(X[a:a + m], n, sd, 'ch', keep=False))); full[0] += n * len(X[a:a + m]); time.sleep(1)
    return out
def put(t, ch, cap, keep):
    u = tuple((c, ch.get(c, i)) for c, i in t)
    while cost(u) > cap:
        L = [k for k in range(len(u)) if u[k][0] not in keep]
        if not L or len(u) < 7: return None
        k = min(L, key=lambda k: know.cost(u[k])); u = u[:k] + u[k + 1:]
    return u
def best(V, r, most, key):
    by = collections.defaultdict(list); [by[key(k)].append((sc(r[v]), k)) for k, v in V.items()]; return {k: V[k] for L in by.values() for _, k in sorted(L, reverse=True)[:most]}
base = K.base(pts, own); tot = K.spend(pts, base); near = sorted((p for p in pts if base[p][1]), key=lambda p: -pts[p] * use(base[p][0]))[:10]; part = sum(pts[p] * use(base[p][0]) for p in near)
say('第', st, '關，', len(own), '張；看後面', picks.horizon(X0), '關，預期用掉 %.2f 次，最難的 %d 組佔 %.2f 次' % (tot, len(near), part))
V = {}
for p in near:
    t, sid = base[p][1:3]
    for A, h in t:
        for C, b in t:
            if h and C != A and not bad(h, C) and b != h:
                u = put(t, {A: '', C: h}, R.cap(p[1]), {A, C})
                if u: V[(p, A, C)] = (p, u, sid)
V = best(V, rate(V.values(), 16), 2, lambda k: k[:2]); V = best(V, rate(V.values(), 64), 1, lambda k: k[:2]); G = collections.Counter(); [G.update({i: picks.late_ins(c, i) for i in v}) for c, v in picks.LINS.items()]
IN = [i for i in dict.fromkeys([*offer.off_names(X0).values(), *(offer.off_names(202).values() if X0 > 180 else ())]) if i in R.IID]; gen = [i for i, _ in G.most_common() if i in IN][:18]; Y = {}
for p, A, C in V:
    t, sid = base[p][1:3]; h = dict(t)[A]; mine = [i for i, _ in sorted(picks.LINS.get(A, {}).items(), key=lambda x: -x[1]) if i in IN][:8]
    for x in dict.fromkeys(mine + gen):
        if x == h or bad(x, A): continue
        for m, ch in (('甲', {A: x}), ('乙', {A: x, C: h})):
            u = put(t, ch, R.cap(p[1]), {A, C})
            if u: Y[(p, A, x, m, C)] = (p, u, sid)
say('要試', len(Y))
for n, most in ((12, 5), (48, 2)): Y = best(Y, rate(Y.values(), n), most, lambda k: (*k[:2], k[3]))
F = {k[:3] + (k[4],) for k in Y}; T = {}
for p, A, x, C in F:
    t, sid = base[p][1:3]; h = dict(t)[A]; T[(p, A, x)] = [v and (p, v, sid) for v in (put(t, {A: x}, R.cap(p[1]), {A, C}), put(t, {A: x, C: h}, R.cap(p[1]), {A, C}))] + [C]
r = rate([v for L in T.values() for v in L[:2] if v] + [(p, *base[p][1:3]) for p in near], 200); g1, g2 = collections.Counter(), collections.Counter(); who = collections.defaultdict(list)
for (p, A, x), (a, b, C) in T.items():
    o = r[(p, *base[p][1:3])][0]; pa = r[a][0] if a else 0; pb = r[b][0] if b else 0; d1 = pts[p] * max(0, use(o) - use(know.shrink(pa, o, 200))); d2 = pts[p] * max(0, use(o) - use(know.shrink(max(pa, pb), o, 200))); g1[(A, x)] += d1; g2[(A, x)] += d2
    if d2 > d1 + .005: who[(A, x)].append('%s 原本%.0f%%、直接換%.0f%%、轉給%s再換%.0f%%' % (N.foe(p[0]), 100 * o, 100 * pa, N.c(C), 100 * pb))
say('一步就有的好處（只看這幾組，上限）：', '、'.join('%s→%s %.2f' % (N.i(x), N.c(A), v) for (A, x), v in g1.most_common(6)))
D = collections.Counter({k: g2[k] - g1[k] for k in g2}); bestA = {}
for (A, x), d in D.most_common():
    if A not in bestA and d > 0: bestA[A] = d
say('兩步才有的好處（上限）：', '、'.join('%s 轉給別人、%s 換 %s 多 %.2f（一步 %.2f）' % (N.i(own[A]), N.c(A), N.i(x), d, g1[(A, x)]) for (A, x), d in D.most_common(6)))
for (A, x), d in D.most_common(4): print('     ', N.c(A), N.i(x), '；'.join(who[(A, x)]))
say('每張卡各取最好的一種，兩步才有的好處加總上限 %.2f 次，佔 %.2f 次的 %.0f%%；%.0f 萬場' % (sum(bestA.values()), part, 100 * sum(bestA.values()) / part, full[0] / 1e4))
