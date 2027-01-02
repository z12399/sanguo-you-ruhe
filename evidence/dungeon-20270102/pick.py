"""選銘文（2027-01-02 這輪，第 207 關前起）：後段計畫（late.py 算的 plan/plan.json）在等的，加上助手那張「現在用得到」的表，兩邊加起來比。
分數＝少用幾次重置或刷新：計畫的值 × .85 × 「這次不拿會損失幾成」（wait：後面還很可能再出現，就不必為它犧牲眼前）− 近處會多用的次數。
近處＝接下來 60 關（至少看到第 300 關），用助手隊庫裡現在湊得齊的好隊，換上新銘文、同一批亂數成對比；重新找隊以後通常能補回一些，所以變差的部分打七折。
助手的程式不動。自己試：python pick.py <關數> <銘文> [<銘文>…]（讀 plan/run.json 的持牌）"""
import collections, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; OLD = HERE.parent / 'dungeon-20261225'
if str(OLD) not in sys.path: sys.path.insert(0, str(OLD)); os.chdir(OLD)
import rogsim as R, brain as B

PW = Path(os.environ.get('LATE_WORK') or 'E:/sanguo-you-ruhe/outputs/phone-native/rog-0102/plan'); KNOW = Path('E:/sanguo-you-ruhe/outputs/phone-native/dungeon/know.json')
PD, MIN, OVER, PMIN = .85, .03, .02, .01                   # 計畫的值打八五折；至少省幾次才裝；蓋掉還在用的舊銘文要多省一點；計畫最後就是要這樣裝的，只要算起來不虧就裝（蓋掉的代價在近處已經打過了，不再另外扣）
cost = lambda c, i: R.cost(R.deck([(c, i)]))


def use(p): return min((1 - p) / max(p, 1e-3), 1.2) + .02 * (1 - p) + .4 * max(0, .45 - p)      # 和 draft.use 同式
def shrink(new, old, n): d = new - old; v = max(.02, old * (1 - old)) * 1.3 / n; return old + d * d * d / (d * d + v) if d else old


def read(f):
    for k in range(5):
        try: return json.load(open(f, encoding='utf-8'))
        except (OSError, ValueError): time.sleep(.3)
    return None


def plan(own):
    """(在等的 {(銘文, 卡): 值幾次}, 已經裝對、別蓋掉的 {卡: 值幾次}, 想要的卡 {卡: 值幾次})；計畫還沒算好回 None。"""
    d = read(PW / 'plan.json')
    if not d or not d.get('ready'): return None
    N = d.get('need') or []; return {(op, n): v for k, op, n, v, _ in N if k == '銘' and v > 0 and n in own and own[n] != op}, {n: v[1] for n, v in (d.get('keep') or {}).items() if own.get(n) == v[0]}, {op: v for k, op, n, v, _ in N if k == '卡' and v > 0 and op not in own}


def near(own, stage, pairs, H=60, q=100, most=300):
    """每個 (銘文, 卡) 裝上去以後，接下來 H 關一共會多用幾次（負的＝變好）。
    先看隊庫：這張卡的隊整個不能用也差不了多少的敵陣就不打；要打的每組最多兩隊，照影響大小排，總共最多 most 支。"""
    T = {tuple(map(int, k.split(','))): v for k, v in (read(KNOW) or {}).get('T', {}).items()}; at = collections.defaultdict(list); w = collections.defaultdict(float); L = {}
    for (l, t), v in T.items():
        if t >= stage - 3: at[l].append(t)
    for x in range(stage, min(401, stage + H)):
        ids = R.level_ids(x)
        for l in ids:
            if at[l]: w[(l, min((t for t in at[l] if t >= x), default=max(at[l])))] += 1 / len(ids)
    for p in w: L[p] = sorted(((v[2] / v[3] - .5 / v[3] ** .5 * (v[3] < 400), tuple(map(tuple, v[0])), v[1]) for v in T[p] if v[3] >= 40 and all(own.get(c) == i for c, i in v[0])), key=lambda x: -x[0])
    C, lost = [], {k: 0. for k in pairs}
    for op, c in pairs:
        for p in w:
            v = L[p]
            if not v: continue
            A = [x for x in v if any(a == c for a, _ in x[1]) and x[0] > v[0][0] - .1][:2]; o = next((x for x in v if all(a != c for a, _ in x[1])), None); b = use(v[0][0]); worst = w[p] * (use(o[0] if o else 0.) - b); lost[(op, c)] += worst
            if A: C.append((worst + .5 * w[p] * b, op, c, p, A, o))      # 可能虧多少＋可能賺多少
    J, M = {}, {}
    for v, op, c, p, A, o in sorted(C, key=lambda x: -x[0]):
        if v < .004 or len(J) >= most: break
        M[(op, c, p)] = (A, o)
        for x in A:
            t = [(a, op if a == c else i) for a, i in x[1]]
            while sum(cost(*y) for y in t) > R.cap(p[1]): t = t[:-1]
            J[(op, c, p, x[1:])] = (R.deck(t), x[2], 0, p[1], p[0]); J[(None, None, p, x[1:])] = (R.deck(x[1]), x[2], 0, p[1], p[0])
        if o: J[(None, None, p, o[1:])] = (R.deck(o[1]), o[2], 0, p[1], p[0])
    near.n = len(J); z = dict(zip(J, (r['win'] / r['n'] for r in R.run(list(J.values()), q, seed0=77, tag='pk')))) if J else {}; out = {}
    for op, c in pairs:
        s = 0.
        for v, op1, c1, p, A, o in C:
            if (op1, c1) != (op, c): continue
            if (op, c, p) not in M: s += max(0, v) * .5; continue      # 沒打的：影響都很小，當作虧一半
            old = [z[(None, None, p, x[1:])] for x in A]; alt = z[(None, None, p, o[1:])] if o else 0.; new = [shrink(z[(op, c, p, x[1:])], y, q) for x, y in zip(A, old)]; s += w[p] * (use(max(new + [alt])) - use(max(old + [alt])))
        out[(op, c)] = s
    return out


def wait(stage, k=1, p=.03):
    """這次不拿、等它再出現 k 次（同一種有 k 張卡在等），計畫的值會損失幾成。計畫的值都在第 301～400 關，越後面越難、算越重（和 plan.weights 同一條曲線）。
    p＝每次選銘文出現某一種、而且沒被更想要的搶走的機會（五選一、123 種＝4.1%，打七折）。"""
    w = lambda x: max(0, x - 280) ** 2 if x > 300 else 0; f = {401: 0.}
    for x in range(400, 0, -1): f[x] = f[x + 1] + w(x)
    D = [1.] + [0.] * (k - 1); got = 0.
    for x in range(stage + 1, 401):
        if (x - 1) % 5 == 0: continue                       # 這關前是選卡
        got += D[-1] * p * f[x]; D = [D[0] * (1 - p)] + [D[j] * (1 - p) + D[j - 1] * p for j in range(1, k)]
    return 1 - got / max(f[stage], 1e-9)


def gains(own):
    """whatif.py 在手機上實際打過的：現在就換上去，第 301～400 關一共少用幾次（計畫的隊也一起比）。{(銘文, 卡): 次數}；那張卡的銘文後來換過的不算。"""
    G = collections.defaultdict(list)
    for r in ((read(PW / 'whatif.json') or {}) if (PW / 'whatif.json').exists() else {}).values():
        for k, (v, i) in r.items():
            if own.get(k.split('|')[1]) == i: G[tuple(k.split('|'))].append(v)
    return {k: 100 * sum(v) / len(v) for k, v in G.items()}


def blocked(own, stage, team):
    room = R.cap(max(1, stage - 1)) - sum(cost(c, own[c]) for c in team if c in own); return lambda i, c: own[c] == i or R.IID[i] in B.C[R.CID[c]] or c in team and cost(c, i) - cost(c, own[c]) > room


def choose(own, stage, opts, rows, team=()):
    """rows＝助手表上有的 [[銘文, 卡, 少用幾次, 原本的, 其中後段]]；team＝上一場出戰的卡。回傳 (銘文, 卡, 說明)，不選＝(None, None, 說明)；計畫還沒好回 None。"""
    P = plan(own)
    if P is None: return None
    need, keep, _ = P; G = gains(own); no = blocked(own, stage, team); S = {}; left = collections.Counter(i for i, _ in need); cut = lambda d: d if d < 0 else .7 * d; A = {k: v for k, v in need.items() if k[0] in opts and not no(*k)}
    # 要蓋掉舊銘文的才需要試打近處會虧多少（十幾秒）；現在拿只省不到 0.08 次的不值得試，看助手的表就好；本來就空著的直接算 0
    A = {k: v for k, v in A.items() if not own[k[1]] or max(PD * v, .5 * (PD * v + G.get(k, 0))) * wait(stage, left[k[0]]) >= .08}; T = sorted((k for k in A if own[k[1]]), key=lambda k: -A[k])[:8]; D = {**{k: 0. for k in A if not own[k[1]]}, **(near(own, stage, [k for k in T if k not in G], H=max(60, 301 - stage)) if any(k not in G for k in T) else {}), **{k: 0. for k in T if k in G}, **(near(own, stage, [k for k in T if k in G], H=301 - stage) if stage < 301 and any(k in G for k in T) else {})}
    for k, d in D.items():
        m = wait(stage, left[k[0]]); g = G.get(k)
        if g is None: v = PD * A[k] * m                                      # 沒實際打過：照計畫的值
        else: v = .5 * m * PD * A[k] + .5 * g * (m if g > 0 else 1)            # 打過：計畫湊齊後的值和現在就換的值各半；現在換會虧的，虧的部分不打折（不拿就不會虧）
        S[k] = (v - cut(d) + MIN - PMIN, '計畫 %.2f×%.2f%s、近處 %+.2f' % (A[k], m, '' if g is None else '、現在就換 %+.2f' % g, -d))
    for i, c, g, _, late, *_ in rows:
        k = (i, c)
        if i in opts and k not in S and not no(i, c): v = g - late - PD * keep.get(c, 0) * max(.5, wait(stage)) - OVER * bool(own[c]); S[k] = (v, '助手近處 %.2f、計畫別蓋掉 %.2f' % (g - late, keep.get(c, 0)))
    X = sorted(S, key=lambda k: -S[k][0]); why = '；'.join('%s→%s %.2f（%s）' % (*k, S[k][0] - (MIN - PMIN) * (k in D), S[k][1]) for k in X[:3]) or '計畫和現在都用不到'
    return (*X[0], why) if X and S[X[0]][0] >= MIN else (None, None, why)


if __name__ == '__main__':
    d = read(PW / 'run.json'); own = dict(map(tuple, d['owned'])); t = time.time(); print(choose(own, int(sys.argv[1]), sys.argv[2:], []), '%.1f 秒' % (time.time() - t))
