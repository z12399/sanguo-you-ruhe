"""現在這副牌如果把某張卡的銘文換成後段計畫要的那一種，第 301 關以後平均一關會少用（正）或多用（負）幾次重置、刷新。
為什麼要算：pick.py 的「近處」只拿現有的好隊換上新銘文去打，看不到「有了這個銘文才湊得出來的計畫隊」，會一直偏向不換；這裡把計畫的隊也放進來一起比。
做法：每組敵陣的候選隊＝助手隊庫的好隊＋後段計畫的隊＋hard.py 找到的隊，只留卡都有的；先用現在的銘文打一輪，再一樣一樣換上計畫要的銘文，重打有那張卡的隊（場數分三輪加，亂數相同）。
用法：python whatif.py [評估關數…，預設 320 355]　｜　python whatif.py loop（持牌變了就重算）　｜　python whatif.py drop 370（反過來：第 200 關後拿的東西少了哪一樣差最多）。結果寫到 plan/whatif.json：{"320": {"銘文|卡": [一關少用幾次, 算的時候原本的銘文]}}"""
import collections, json, sys, time
from pathlib import Path

import late                                                  # 換成這一輪的資料夾、溫度和電量的警戒
import rogsim as R, brain as B, pick

OUT = late.W / 'whatif.json'; use, cost = pick.use, pick.cost; lines = lambda f: [json.loads(x) for x in open(late.W / f, encoding='utf-8') if x.endswith('\n')] if (late.W / f).exists() else []


def teams(own, most=60):
    """{敵陣: [(卡名順序, 兵法)]}，只留卡都有的；助手隊庫照勝率取前 24 隊，其餘給計畫的隊。"""
    T = collections.defaultdict(dict); K = collections.defaultdict(dict); d = pick.read(late.W / 'plan.json')
    for k, v in (pick.read(pick.KNOW) or {}).get('T', {}).items():
        l, a = map(int, k.split(','))
        if l >= 300 and a >= 318:
            for r in v:
                t = (tuple(c for c, _ in r[0]), r[1])
                if r[3] >= 40 and all(c in own for c in t[0]): K[l][t] = max(K[l].get(t, 0), r[2] / r[3] * (1 if all(own[c] == i for c, i in r[0]) else .6))
    for l, v in d['sh'].items(): [T[int(l) % 1000].setdefault((tuple(t), s)) for t, s in v]
    for k in ('top', 'toph'): [T[int(l) % 1000].setdefault((tuple(x[1]), x[2])) for l, v in d.get(k, {}).items() for x in v]
    for f in late.W.glob('hard-*.json'): [T[int(k.split(',')[0])].setdefault((tuple(c for c, _ in x[0]), x[1])) for k, v in json.loads(f.read_text(encoding='utf-8'))['T'].items() for x in v]
    for l, _, t, s, *_ in lines('plan-found.jsonl')[-400:]: T[l % 1000].setdefault((tuple(t), s))
    for l, v in lines('pickteams.jsonl')[-700:]: [T[l % 1000].setdefault((tuple(t), s)) for t, s in v]
    return {l: list(dict.fromkeys(sorted(K[l], key=lambda t: -K[l][t])[:24] + [t for t in T.get(l, {}) if all(c in own for c in t[0])]))[:most] for l in R.level_ids(320)}


def cut1(t, O, A):
    """帶上銘文，超過統率上限就從最後面減。"""
    t = [(c, O[c]) for c in t]
    while sum(cost(*x) for x in t) > R.cap(A): t = t[:-1]
    return t


def fit(t, O, A): return R.deck(cut1(t, O, A))


def rate(J, n, seed):
    """[(隊, 兵法, 銘文表, 敵陣, 關數)] 各打 n 場，回傳 [(勝場, 場數, 排序用的分數)]。分批跑，中間讓路。"""
    out = []
    for k in range(0, len(J), 900):
        late.idle(); z = R.run([(fit(t, O, A), s, 0, A, l) for t, s, O, l, A in J[k:k + 900]], n, seed0=seed, tag='wi'); out += [(r['win'], r['n'], r['win'] / r['n'] + .0002 * (r['left_up'] - r['left_down'])) for r in z]
    return out


def race(G, O, A, R3=((10, 6), (40, 2), (160, 1))):
    """G＝{鍵: [(隊, 兵法, 銘文表, 敵陣)]}；三輪淘汰，回傳 {鍵: [(勝率, 隊, 兵法, 勝場, 場數)] 好到差}。最後一輪用新的亂數，勝率只看最後兩輪。"""
    S = {k: [(t, s, o, l, [0, 0]) for t, s, o, l in v] for k, v in G.items() if v}
    for q, (n, m) in enumerate(R3):
        J = [(k, x) for k, v in S.items() for x in v]; z = rate([(x[0], x[1], x[2], x[3], A) for _, x in J], n, 501 + q); by = collections.defaultdict(list)
        for (k, x), (w, g, f) in zip(J, z):
            if q: x[4][0] += w; x[4][1] += g
            by[k].append((x[4][0] / x[4][1] if q else f, x))
        S = {k: [x for _, x in sorted(v, key=lambda y: -y[0])[:m if q < len(R3) - 1 else 9]] for k, v in by.items()}
    return {k: sorted(((x[4][0] / x[4][1], x[0], x[1], *x[4]) for x in v), key=lambda y: -y[0]) for k, v in S.items()}


def main(A, own, need, say=print):
    """一個評估關數。回傳 {"銘文|卡": [一關少用幾次, 原本的銘文]}。"""
    t0 = time.time(); ids = R.level_ids(A); T = teams(own); N = len(ids); X = [(i, c) for (i, c), _ in sorted(need.items(), key=lambda z: -z[1]) if R.IID[i] not in B.C[R.CID[c]]]; C = list(dict.fromkeys(c for _, c in X))
    base = race({**{(l, None): [(t, s, own, l) for t, s in T[l]] for l in ids}}, own, A); b = {l: base[(l, None)][0] for l in ids if (l, None) in base}
    fit1 = lambda t: [list(x) for x in cut1(t, own, A)]; (late.W / ('hard-w%d.json' % A)).write_text(json.dumps(dict(T={'%d,%d' % (l, A): [[fit1(t), q, w, n] for _, t, q, w, n in base[(l, None)] if w][:3] for l in b}), ensure_ascii=False), encoding='utf-8')      # 現在打得最好的隊留給 seed.py 併進助手的隊庫
    alt = race({(l, c): [(t, s, own, l) for t, s in T[l] if c not in t][:30] for l in b for c in C if c in b[l][1]}, own, A); g = {l: (b[l][0] if (l, c) not in alt else alt[(l, c)][0][0]) for l in b for c in C[:1]}
    say('第 %d 關：現在平均 %.1f%%，一關約用 %.2f 次；%.0f 秒' % (A, 100 * sum(v[0] for v in b.values()) / N, sum(use(b[l][0]) if l in b else 1.2 for l in ids) / N, time.time() - t0), flush=True); G = {}; out = {}
    rest = lambda l, c: (alt[(l, c)][0][0] if (l, c) in alt else 0.) if c in b[l][1] else b[l][0]      # 不用這張卡最好多少
    for i, c in X:
        O = {**own, c: i}
        for l in b:
            if rest(l, c) < .97: G[(l, i, c)] = [(t, s, O, l) for t, s in T[l] if c in t]
    z = race(G, own, A)
    for i, c in X:
        d = {l: use(b[l][0]) - use(max(rest(l, c), z[(l, i, c)][0][0] if (l, i, c) in z else 0.)) for l in b}; out['%s|%s' % (i, c)] = [round(sum(d.values()) / N, 4), own[c]]; o = sorted(d, key=lambda l: -abs(d[l]))[:5]
        say('  %+.3f／關 %s[%s]（原本 %s） %s' % (sum(d.values()) / N, c, i, own[c] or '無', ' '.join('%s%+.2f' % (R.ROG[l].get('name'), d[l]) for l in o if abs(d[l]) > .02)), flush=True)
    say('第 %d 關算完，%.0f 秒' % (A, time.time() - t0), flush=True); return out


def once(P):
    own = dict(map(tuple, pick.read(late.W / 'run.json')['owned'])); q = pick.plan(own)
    for A in P: r = main(A, own, {k: v for k, v in q[0].items() if v >= .15}); d = pick.read(OUT) if OUT.exists() else {}; d = d or {}; d[str(A)] = r; t = OUT.with_suffix('.tmp'); t.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8'); t.replace(OUT)
    return own


def drop(A, since=200):
    """反過來算：第 since 關後拿到的卡拿掉、裝上的銘文換回原本的，第 301 關以後平均一關會多用幾次。只用找過的隊、沒有重新找，所以數字偏大，看大小順序就好。"""
    own = dict(map(tuple, pick.read(late.W / 'run.json')['owned'])); L = pick.read(late.W.parent.parent / 'dungeon' / 'page.json')['log']; ids = R.level_ids(A); T = teams(own); new = [x['cards'][0] for x in L if x['kind'] == 'card' and x['stage'] > since]
    ins = {}; [ins.setdefault(x['to'], x['old']) for x in L if x['kind'] == 'ins' and x['ins'] and x['stage'] > since]; ins = {c: o or '' for c, o in ins.items() if c in own and own[c] and (o or '') != own[c]}; C = list(dict.fromkeys(new + list(ins)))
    b = {l: v[0] for l, v in race({l: [(t, s, own, l) for t, s in T[l]] for l in ids}, own, A).items()}; print('第 %d 關：現在平均 %.1f%%' % (A, 100 * sum(v[0] for v in b.values()) / len(ids)), flush=True)
    no = race({(l, c): [(t, s, own, l) for t, s in T[l] if c not in t][:30] for l in b for c in C if c in b[l][1]}, own, A); rest = lambda l, c: (no[(l, c)][0][0] if (l, c) in no else 0.) if c in b[l][1] else b[l][0]
    z = race({(l, c): [(t, s, {**own, c: o}, l) for t, s in T[l] if c in t] for c, o in ins.items() for l in b if rest(l, c) < .99}, own, A); out = []
    for kind, c in [('卡', c) for c in new] + [('銘文', c) for c in ins]:
        d = {l: use(max(rest(l, c), z[(l, c)][0][0] if kind == '銘文' and (l, c) in z else 0.)) - use(b[l][0]) for l in b}; o = sorted(d, key=lambda l: -d[l])[:4]
        out.append((sum(d.values()) / len(ids), c if kind == '卡' else '%s[%s]（換回 %s）' % (c, own[c], ins[c] or '無'), ' '.join('%s%+.2f' % (R.ROG[l].get('name'), d[l]) for l in o if d[l] > .02)))
    for v, w, o in sorted(out, key=lambda x: -x[0]): print('  沒有 %s：一關多用 %.3f 次　%s' % (w, v, o), flush=True)


def sets(A, core=('魔*孟获', '伏皇后'), since=200):
    """一次拿掉一整批：第 since 關後裝的銘文全部換回原本的、第 since 關後拿的卡只留 core，平均勝率剩多少。一樣只用找過的隊，所以是下限。"""
    own = dict(map(tuple, pick.read(late.W / 'run.json')['owned'])); L = pick.read(late.W.parent.parent / 'dungeon' / 'page.json')['log']; ids = R.level_ids(A); T = teams(own, 120); new = {x['cards'][0] for x in L if x['kind'] == 'card' and x['stage'] > since}
    ins = {}; [ins.setdefault(x['to'], x['old']) for x in L if x['kind'] == 'ins' and x['ins'] and x['stage'] > since]; back = {c: (ins[c] or '') if c in ins else i for c, i in own.items()}; few = lambda O, keep=core: {c: i for c, i in O.items() if c not in new or c in keep}
    for w, O in (('現在', own), ('銘文都沒裝', back), ('新卡只留 %s' % '、'.join(core), few(own)), ('兩樣一起', few(back)), ('銘文沒裝、也沒有 魔*孟获', {c: i for c, i in back.items() if c != '魔*孟获'}), ('第 %d 關時的牌' % since, few(back, ()))):
        b = {l: v[0] for l, v in race({l: [(t, s, O, l) for t, s in T[l] if all(c in O for c in t)] for l in ids}, O, A).items()}; o = sorted(ids, key=lambda l: b[l][0] if l in b else 0)
        print('第 %d 關　%s：平均 %.1f%%，一關約用 %.3f 次；最弱 %s' % (A, w, 100 * sum(v[0] for v in b.values()) / len(ids), sum(use(b[l][0]) if l in b else 1.2 for l in ids) / len(ids), ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * (b[l][0] if l in b else 0)) for l in o[:8])), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; old = None
    if a[:1] == ['sets']: [sets(int(x)) for x in a[1:]]; raise SystemExit
    if a[:1] == ['drop']: drop(int(a[1])); raise SystemExit
    if a[:1] != ['loop']: once([int(x) for x in a] or [320, 355]); raise SystemExit
    while True:
        o = dict(map(tuple, pick.read(late.W / 'run.json')['owned']))
        if o == old: time.sleep(10); continue
        print(time.strftime('%H:%M:%S'), '持牌', len(o), '張', flush=True); old = once((320, 355))
