"""選卡時要不要把「池子變小」算進去（2026-12-28 使用者的想法：前面打得過的話，多選 S 和稀有 A）。
第 51 關後的卡池只剩 S 和少數 A，已經有的不會再跳出來。所以前面每多拿一張後段卡池裡的卡，就算自己用不到，後面的池子也少一張，真正要的那十幾張會早一點出現。
用法：
  python thintest.py pc [幾輪]        只用價值表走很多輪（不打仗、不連手機）：量「少一張」值多少、比幾種選法
  python thintest.py phone <秒數> [每批幾輪]   同一批候選、同一組敵陣，新舊兩種選法拿到的牌各找最好的隊打；結果累加在 WORK/thintest.jsonl
  python thintest.py show            整理手機那份結果
手機那份會讓路：探地牢助手（8777）一打開就停下來等，電量低於 40% 就收工。"""
import bisect, collections, json, math, random, socket, sys, time
import rogsim as R, brain as B, know, names as N, offer, picks
from know import use
from picks import thin                                      # 第 s 關前，後段卡池少一張值幾次：這支的 pc 量出來的，寫在 picks.py

F = R.WORK / 'thintest.jsonl'; END = 400; XS = sorted(picks.TAB); AT = (25, 35, 45, 75, 110, 140, 175, 215, 260, 310, 360)
POOL = {k: [R.NAME[i] for i in P] for k, P in R.POOL.items()}; LATE = frozenset(POOL[3]); CARDS = sorted({R.NAME[i] for i in R.POOL_IDS})
MORE = {'魔*孟获': .15, '关平': .03, '曹植': .02, '黄舞蝶': .01}      # 第 301 關後才進卡池的四張，價值表沒量過：魔*孟獲當成和諸葛果同級，其他粗估
SEG = ((1, 50), (51, 100), (101, 200), (201, 300), (301, 400))
KEY = ['诸葛果', '于吉', '周处', '伏皇后', '左慈', '凌操', '沙摩柯', '卑弥呼', '曹彰', '贺齐', '吕绮玲', '朱然', '魔*孟获']


def v(c, x):
    """第 x 關附近每遇到一次敵陣，手上有這張平均省幾次（價值表，兩個代表關數之間內插）。"""
    if c in MORE: return MORE[c] if x >= 301 else 0.
    i = min(bisect.bisect_left(XS, x), len(XS) - 1)
    if i == 0 or XS[i] <= x: return picks.TAB[XS[i]].get(c, 0)
    a, b = XS[i - 1], XS[i]; q = (x - a) / (b - a); return (1 - q) * picks.TAB[a].get(c, 0) + q * picks.TAB[b].get(c, 0)


CUM = {}
for _c in CARDS:
    _L = CUM[_c] = [0.] * (END + 2)
    for _x in range(END, 0, -1): _L[_x] = _L[_x + 1] + v(_c, _x)


def seg(c, s, a, b): a = max(a, s); return CUM[c][a] - CUM[c][b + 1] if a <= b else 0.
def worth(c, s): H = 10 if s == 1 else picks.horizon(s, True); return seg(c, s, s, min(END, s + H - 1)) + picks.later(c, s, H)      # 現在助手的算法（眼前那段用價值表代替實打）


def draft(seed, bonus=lambda c, s: 0., gone=None, ins=False, at=()):
    """照規則走一輪，選「worth＋bonus」最高的。同一個 seed 的洗牌順序都一樣。gone＝(第幾關, 幾張)：到那一關時從後段卡池拿掉幾張自己沒用的。回傳 ({卡: 第幾關拿到}, {第幾關: 持牌含銘文})。"""
    rng = random.Random(seed); mix = lambda P: rng.sample(P, len(P)); got, own, out, G = {}, {}, {}, set()
    for s in range(1, END + 1):
        if s == 1 or (s - 1) % 5 == 0:
            if gone and gone[0] == s: G = set(random.Random(seed + 1).sample([c for c in sorted(LATE) if c not in got and CUM[c][1] < .3], gone[1]))
            P = mix(POOL[R.poolno(s - 1)] if s > 1 else POOL[0]); k, m = (20, 8) if s == 1 else (8, 2) if s <= 100 else (5, 1); O = [c for c in P if c not in got and c not in G][:k]
            for c in sorted(O, key=lambda c: -(worth(c, s) + bonus(c, s)))[:m]: got[c] = s; own[c] = ''
        elif ins:
            import table
            O = mix(sorted(offer.off_names(s).values()))[:5]; Q = [((table.fit(c, i) - table.fit(c, own[c])) * (.02 + v(c, s + 20)), c, i) for i in O for c in own if R.IID[i] not in B.C[R.CID[c]] and i != own[c]]
            if Q and max(Q)[0] > 0: _, c, i = max(Q); own[c] = i
        if s in at: out[s] = dict(own)
    return got, out


def total(got): return [sum(seg(c, s, a, b) for c, s in got.items()) for a, b in SEG]


def pc(n):
    Z = [draft(x)[0] for x in range(n)]; T = [total(g) for g in Z]

    def show(name, G):
        D = [total(g) for g in G]; f = lambda d: '%+.2f±%.2f' % (sum(d) / n, (sum((x - sum(d) / n) ** 2 for x in d) / n / n) ** .5)
        print('%-22s %s  合計 %s；前 50 關拿的 26 張有 %.1f 張後段卡池也有；重點卡平均第 %.0f 關拿到' % (name, '  '.join('%d-%d %s' % (*SEG[j], f([b[j] - a[j] for a, b in zip(T, D)])) for j in range(len(SEG))), f([sum(b) - sum(a) for a, b in zip(T, D)]), sum(sum(1 for c, s in g.items() if s <= 46 and c in LATE) for g in G) / n, sum(g.get(c, 401) for g in G for c in KEY) / n / len(KEY)), flush=True)
    show('現在的算法', Z)
    for s in (6, 26, 46, 76, 101, 151, 201, 251, 301, 351): show('第 %d 關起少 1 張' % s, [draft(x, gone=(s, 1))[0] for x in range(n)])
    late = lambda c, s: thin(s) if c in LATE else 0.
    for k in (.25, .5, 1, 2): show('算進池子變小 ×%.2f' % k, [draft(x, lambda c, s: k * late(c, s))[0] for x in range(n)])
    show('前 50 關一律 S、稀有 A', [draft(x, lambda c, s: 99 * (c in LATE and s <= 46))[0] for x in range(n)]); show('同上，鮑三娘例外照拿', [draft(x, lambda c, s: 99 * ((c in LATE or c == '鲍三娘') and s <= 46))[0] for x in range(n)])


def busy():
    """使用者開著探地牢助手嗎？"""
    try: socket.create_connection(('127.0.0.1', 8777), .3).close(); return True
    except OSError: return False


def phone(limit, n=3):
    import table
    K = know.Know(); K.F = R.WORK / 'know-table.json'; t0 = time.time(); say = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
    while time.time() - t0 < limit:
        if busy(): say('探地牢助手開著，先讓出手機'); time.sleep(20); continue
        lv = table.cores()
        if lv < 40: say('手機 %d%%，收工' % lv); break
        t1 = time.time(); W = []
        for _ in range(n):
            sd = random.SystemRandom().randrange(10 ** 9); a, z = draft(sd, ins=True, at=AT)[1], draft(sd, lambda c, s: thin(s) if c in LATE else 0., ins=True, at=AT)[1]; W += [(sd, X, random.Random(sd + X).choice(R.level_ids(X)), a[X], z[X]) for X in AT]
        U = lambda o, X: collections.Counter({c: .05 + v(c, X) for c in o}); same = [w for w in W if w[3] == w[4]]; W = [w for w in W if w[3] != w[4]]; names = lambda o, k: [(tuple(o.owned[i] for i in c[0]), c[1]) for c in o.top(k)]
        O = table.sweep(K, [(o, (l, X), (), U(o, X)) for _, X, l, a, z in W for o in (a, z)], 9, 70, 110)
        if busy(): continue
        S = [names(O[2 * i], 6) + names(O[2 * i + 1], 6) for i in range(len(W))]      # 兩邊找到的好隊互相借：對方沒有的卡拿掉、銘文換成自己的，再各找幾輪。差別才會是牌的差別，不是搜尋的運氣
        O = table.sweep(K, [(o, (w[2], w[1]), [(tuple((c, o[c]) for c, _ in t if c in o), sid) for t, sid in s], U(o, w[1])) for w, s in zip(W, S) for o in (w[3], w[4])], 5, 60, 20); J, key = [], []
        for i, w in enumerate(W):
            for t, sid in dict.fromkeys(names(O[2 * i], 4) + names(O[2 * i + 1], 4)): J.append((tuple(map(know.enc, t)), sid, 0, w[1], w[2])); key.append((i, t))
        r = R.run(J, 600, seed0=2500 + random.randrange(400), tag='tb'); P = [[0., 0.] for _ in W]      # 決賽：兩邊的前幾名用同一批沒用過的亂數打；誰的牌組得出來就算誰的
        for (i, t), x in zip(key, r):
            for k in (0, 1):
                if all(W[i][3 + k].get(c) == y for c, y in t): P[i][k] = max(P[i][k], x['win'] / x['n'])
        with open(F, 'a', encoding='utf-8') as f:
            for w, p in zip(W, P): f.write(json.dumps(dict(seed=w[0], X=w[1], l=w[2], old=round(p[0], 4), new=round(p[1], 4), dif=len(set(w[4]) - set(w[3])), key=[sum(c in w[k] for c in KEY) for k in (3, 4)])) + '\n')
            for w in same: f.write(json.dumps(dict(seed=w[0], X=w[1], l=w[2], old=None, new=None, dif=0, key=[sum(c in w[3] for c in KEY)] * 2)) + '\n')
        say('這批 %d 輪 %d 組 %.0f 秒，手機 %d%%' % (n, len(W), time.time() - t1, lv))
    show()


def show():
    L = [json.loads(x) for x in open(F, encoding='utf-8')]; g = {}
    f = lambda d: (sum(d) / len(d), (sum((x - sum(d) / len(d)) ** 2 for x in d) / max(1, len(d) - 1) / len(d)) ** .5)
    for X in AT:
        S = [r for r in L if r['X'] == X]
        if not S: continue
        d = [use(r['old']) - use(r['new']) if r['dif'] or r['old'] is not None else 0. for r in S]; Q = [r for r in S if r['old'] is not None]; m, e = g[X] = f(d)
        print('第 %d 關（%d 輪）：平均勝率 現在 %.1f%%、算進池子變小 %.1f%%；每遇到一次少用 %+.3f±%.3f 次；牌差 %.1f 張，重點卡 %.1f → %.1f 張' % (X, len(S), 100 * sum(r['old'] for r in Q) / max(1, len(Q)), 100 * sum(r['new'] for r in Q) / max(1, len(Q)), m, e, sum(r['dif'] for r in S) / len(S), sum(r['key'][0] for r in S) / len(S), sum(r['key'][1] for r in S) / len(S)))
    for name, Y in (('前 50 關', (25, 35, 45)), ('第 51～100 關', (75,)), ('第 101～200 關', (110, 140, 175)), ('第 201～400 關', (215, 260, 310, 360)), ('第 101～400 關', (110, 140, 175, 215, 260, 310, 360))):
        by = collections.defaultdict(list); [by[r['seed']].append(use(r['old']) - use(r['new']) if r['old'] is not None else 0.) for r in L if r['X'] in Y]; m, e = f([sum(x) / len(x) for x in by.values()]); print('%s：每關少用 %+.4f±%.4f 次（%d 輪）' % (name, m, e, len(by)))


if __name__ == '__main__':
    a = sys.argv[1:] or ['show']
    if a[0] == 'pc': pc(int(a[1]) if len(a) > 1 else 1000)
    elif a[0] == 'phone': phone(float(a[1]), int(a[2]) if len(a) > 2 else 3)
    else: show()
