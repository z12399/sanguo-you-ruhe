"""探地牢決策：持牌狀態、找陣容、挑銘文、挑卡。全部靠離線模擬，只讀畫面上看得到的資訊。
狀態檔 WORK/run.json：{'owned': [[卡名, 銘文名], ...], 'log': [...]}"""
import collections, itertools, json, os, sys, time
import rogsim as R, opt

RUN = R.WORK / 'run.json'
C = R.conflicts()


PLUS = [c for c in os.environ.get('ROG_PLUS', '').split(',') if c]      # 假設已經拿到的卡（只給背景搜尋提前算用，不會寫進紀錄）


def load():
    d = json.load(open(RUN, encoding='utf-8')) if RUN.exists() else dict(owned=[], log=[]); have = {n for n, _ in d['owned']}
    d['owned'] += [[c, ''] for c in PLUS if c not in have]; return d


def save(d):
    if PLUS: raise SystemExit('假設持牌的程式不可以改紀錄')
    json.dump(d, open(RUN, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


ALLOW = [lambda op, n: True]          # 能不能把銘文 op 裝到卡 n（出戰中的卡加統率會超上限就不能選）


def limit(d, stage):
    """依上一場出戰的陣容設定限制：上陣的卡換銘文後總統率不可超過目前上限。"""
    e = next((x for x in d['log'][::-1] if 'deck' in x), None)
    if not e: ALLOW[0] = lambda op, n: True; return
    have = dict(d['owned']); c = R.cost(R.deck([(n, have[n]) for n in e['deck']])); room = R.cap(max(1, stage - 1)) - c
    ALLOW[0] = lambda op, n: n not in e['deck'] or R.cost(R.deck([(n, op)])) - R.cost(R.deck([(n, have[n])])) <= room
    return room


def pool(stage): return R.level_ids(stage)


def rates(cands, stage, lids, n, tag, seed0=1):
    """cands＝[(deck, sid, gate)]；回傳 [ [每個敵陣勝率] ]。"""
    J = [(d, s, g, stage, l) for d, s, g in cands for l in lids]
    r = R.run(J, n, seed0=seed0, tag=tag); m = len(lids)
    return [[x['win'] / x['n'] for x in r[i * m:(i + 1) * m]] for i in range(len(cands))]


def bases(owned, stage, secs, tag, k=10):
    """對該關全部敵陣的固定隊前 k 名。"""
    o = opt.Opt(owned, stage, pool(stage), tag=tag)
    o.search(iters=9, wide=160, per0=1, secs=secs, final=200, quiet=True)
    return o, o.top(k)


def choose_ins(owned, options, stage, secs=12, tag='ci'):
    """五選一銘文：在往後的關卡上，哪個銘文裝給哪張卡最好。回傳 [(平均勝率, 銘文, 卡, 原銘文)] 由高到低。"""
    T = stage + (16 if stage < 8 else 12 if stage < 30 else 10); lids = pool(T); cap = R.cap(T)
    o, tops = bases(owned, T, secs, tag, 8)
    have = dict(owned); items = []
    for op in options:
        for n, old in owned:
            if R.IID[op] in C[R.CID[n]] or op == old or not ALLOW[0](op, n): continue
            for t, s, g in tops:
                ns = [o.owned[i] for i in t]
                if n not in [x[0] for x in ns]: continue
                d = R.deck([(a, op if a == n else b) for a, b in ns])
                if R.cost(d) > cap:                          # 超統率就拿掉一張最便宜的別張
                    d = min((d[:i] + d[i + 1:] for i in range(len(d)) if d[i][0] != R.CID[n] and R.cost(d[:i] + d[i + 1:]) <= cap), key=lambda e: -R.cost(e), default=None)
                    if d is None: continue
                items.append(((op, n), (d, s, g)))
    base = [('-', '-')] * len(tops); items += [(b, (R.deck([o.owned[i] for i in t]), s, g)) for b, (t, s, g) in zip(base, tops)]
    per = max(4, int(60 / len(lids)))
    r = rates([c for _, c in items], T, lids, per, tag)
    score = collections.defaultdict(list)
    for (key, _), v in zip(items, r): score[key].append(sum(v) / len(v))
    rank = sorted(((sum(sorted(v, reverse=True)[:3]) / min(3, len(v)), k) for k, v in score.items()), reverse=True)
    # 前 6 名與基準再打多場
    keep = {k for _, k in rank[:7]} | {('-', '-')}
    it2 = [x for x in items if x[0] in keep]; r2 = rates([c for _, c in it2], T, lids, per * 5, tag, seed0=77)
    sc2 = collections.defaultdict(list)
    for (key, _), v in zip(it2, r2): sc2[key].append(sum(v) / len(v))
    return T, sorted(((sum(sorted(v, reverse=True)[:3]) / min(3, len(v)), k[0], k[1], have.get(k[1], '')) for k, v in sc2.items()), reverse=True)


def choose_ins_lib(owned, options, stage, tag='cl', per=8, lineups=4):
    """用陣容庫挑銘文：每組敵陣取前幾隊，看換上新銘文後「各組最佳勝率的平均」。
    眼前這段（第 stage+6 關）與下一段較難的關卡各佔一半。"""
    import libd
    have = dict(owned); H = libd.hard(stage); G = [(stage + 6, l) for l in pool(stage + 6)] + ([(H, l) for l in pool(H) if l not in pool(stage + 6)] if H else [])
    L = {}
    for T, l in G:
        x = [r for r in libd.rows(l) if all(n in have for n in r[0])]
        L[l] = sorted(x[:12], key=lambda r: (-r[3], -r[2]) if False else -r[2])[:lineups]
    if sum(1 for _, l in G if L[l]) < len(G) * .75: return None
    G = [(T, l) for T, l in G if L[l]]; wt = {l: 1 / sum(1 for t, _ in G if t == T) for T, l in G}; Z = sum(wt.values())
    cand = [(op, n) for op in options for n in have if R.IID[op] not in C[R.CID[n]] and op != have[n] and ALLOW[0](op, n) and any(n in r[0] for _, l in G for r in L[l])]

    def run(keys, k, seed0):
        J, own = [], []
        for key in keys:
            op, n = key
            for T, l in G:
                for q, r in enumerate(L[l]):
                    if n is not None and n not in r[0]: continue
                    dk = R.deck([(a, op if a == n else have[a]) for a in r[0]])
                    while R.cost(dk) > R.cap(T) and len(dk) > 1: dk = dk[:-1]
                    J.append((dk, r[1], 0, T, l)); own.append((key, l, q))
        res = R.run(J, k, seed0=seed0, tag=tag); P = {}
        for o, x in zip(own, res): P[o] = x['win'] / x['n']
        return P

    def score(keys, k, seed0):
        P = run([(None, None)] + keys, k, seed0); out = []
        for key in [(None, None)] + keys:
            v = 0
            for T, l in G:
                # 換了銘文的卡，舊版陣容就不存在了：含這張卡的隊只能用新版勝率
                v += wt[l] * max(P[(key, l, q)] if (key, l, q) in P else P[((None, None), l, q)] for q in range(len(L[l])))
            out.append((v / Z, key))
        return out[0][0], sorted(out[1:], key=lambda z: -z[0])
    b, r = score(cand, per, 1)
    b, r = score([k for _, k in r[:12]], per * 8, 55)
    return stage + 6, [(p, k[0], k[1], have[k[1]]) for p, k in r] + [(b, '-', '-', '')]


if __name__ == '__main__':
    d = load()
    if sys.argv[1] == 'init':
        d['owned'] = [[n, ''] for n in sys.argv[2].split()]; save(d)
    elif sys.argv[1] == 'ins':
        t = time.time(); T, r = choose_ins([tuple(x) for x in d['owned']], sys.argv[3].split(), int(sys.argv[2]))
        print('以第 %d 關評估，%.0f 秒' % (T, time.time() - t))
        for p, i, n, old in r: print('  %.1f%%  %s → %s（原 %s）' % (100 * p, i, n, old or '無'))
