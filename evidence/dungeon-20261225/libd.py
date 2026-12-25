"""背景陣容庫：針對目前持牌，輪流替接下來會遇到的每組敵陣找最佳隊，存 WORK/lib.d/<敵陣>-<part>.json。
推關程式拿它當種子、挑銘文時也用它評估。用法：python libd.py <part> <parts> <最長秒數> [每組秒數]"""
import json, os, sys, time
import rogsim as R, opt, brain as B

D = R.WORK / 'lib.d'; D.mkdir(exist_ok=True)


def stage_now(d): return 1 + max([e['stage'] for e in d['log'] if e.get('win')], default=0)


def hard(st):
    """眼前這段已接近全勝時，用來分高下的較難關卡（下一段敵陣）。"""
    return 45 if st <= 24 else 66 if st <= 54 else 126 if 100 <= st <= 119 else None


def rows(lid):
    """某敵陣的陣容庫：[[卡名順序, 兵法, 勝率, 評估關數]]，新的在前。"""
    p = D / ('%d.json' % lid)
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return []


def seeds(o, lid, k=12):
    pos = {}
    for i, (n, x) in enumerate(o.owned): pos.setdefault(n, []).append(i)
    out = []
    for names, sid, p, T in rows(lid)[:k]:
        t = tuple(pos[n][0] for n in names if n in pos)
        while len(t) > 1 and not o.ok(t): t = t[:-1]
        out.append((t, sid, 0))
    return [c for c in dict.fromkeys(out) if o.ok(c[0])]


if __name__ == '__main__':
    part, parts, limit = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); secs = float(sys.argv[4]) if len(sys.argv) > 4 else 7
    t0 = time.time(); done = {}
    while time.time() - t0 < limit:
        f = R.WORK / 'busy'
        while f.exists() and time.time() - f.stat().st_mtime < 420: time.sleep(1)
        d = B.load(); st = stage_now(d); T = st + 2; key = json.dumps(d['owned'])
        ids = R.level_ids(T)[part::parts]; H = hard(st)
        if H: ids = ids + [l for l in R.level_ids(H)[part::parts] if l not in ids]      # 同時準備下一段
        ids.sort(key=lambda l: (lambda z: (z[0] * (.35 + z[2]), z[1]))(done.get((l, key), (0, 0, 0))))      # 勝率低的多排幾輪
        l = ids[0]; TT = T if l in R.level_ids(T) else H
        o = opt.Opt([tuple(x) for x in d['owned']], TT, [l], tag='lib%d' % part)
        r = o.search(seeds=seeds(o, l), iters=7, wide=220 if (l, key) not in done else 120, per0=8, secs=secs, final=240, quiet=True)
        new = [[[o.owned[i][0] for i in c[0]], c[1], round(p, 3), TT] for p, c in r]
        old = [x for x in rows(l) if [x[0], x[1]] not in [[y[0], y[1]] for y in new]]
        tmp = D / ('%d.tmp%d' % (l, part)); tmp.write_text(json.dumps(new + old[:16], ensure_ascii=False), encoding='utf-8'); os.replace(tmp, D / ('%d.json' % l))
        done[(l, key)] = (done.get((l, key), (0, 0, 0))[0] + 1, time.time(), r[0][0])
        with open(R.WORK / 'lib.log', 'a', encoding='utf-8') as fh: fh.write('%s %d %d %s %.3f %s\n' % (time.strftime('%H:%M:%S'), TT, l, R.ROG[l].get('name'), r[0][0], o.text(r[0][1])))
