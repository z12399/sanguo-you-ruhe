"""背景深搜：只用現有持牌，對後段最耗次數的敵陣（draft.use × 還會遇到幾次）從 3 個起點各搜一段時間，好隊存進規劃隊庫。
推關程式在算的時候（busy 檔）讓它先跑；電量低於 30% 就停，只用推關剩下的電（libd.power）。用法：SG_CORES=little python deepown.py <總秒數上限> <每組秒數> [每組之後休息秒數] [敵陣範圍 300-328]（只用省電核心，邊算邊充，可以整天跑）"""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R, brain as B, libd, draft, fast, cross, climb


def idle():
    """只用省電核心（SG_CORES=little）時邊算邊充，不必讓路：推關程式停下來充電、或電量低於 21% 才等。用大核心時讓推關程式先算，電量門檻看 libd.reserve。"""
    if R.CORES == 'little':
        while (R.WORK / 'charging').exists() or not libd.power(21, 24, '-bg'): time.sleep(15)
        return
    b = R.WORK / 'busy'
    while (b.exists() and time.time() - b.stat().st_mtime < 420) or not libd.power(*libd.reserve(), '-bg2'): time.sleep(5)


def one(own, l, T, secs, k, X, ban):
    """三個起點：現有種子／別組敵陣好隊互試出來的（cross.py）／同樣用互試的隊但不准用目前最好那隊的兵法。"""
    o = fast.Fast(own, T, [l], tag='do%d' % k); o.rng.seed(time.time_ns() + k); pos = {n: i for i, (n, _) in enumerate(own)}
    s = [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(own, l, 16)] + libd.seeds(o, l, 10) if k == 0 else [(tuple(pos[n] for n in t), sid, 0) for _, t, sid in X if k == 1 or sid != ban]
    if k == 2 and ban: fast.other(o, ban)
    r = o.search(seeds=[c for c in dict.fromkeys(s) if o.ok(c[0])], wide=120, secs=secs, final=500); return [(p, [list(o.owned[i]) for i in c[0]], c[1], o.text(c)) for p, c in r[:5]]


def hope(p):
    """再搜下去大概還能省多少次：50% 以上照 (1-p)/p；低於 50% 一律 0.8（爬坡常能整組解開，例如伏皇后隊 0→95%），搜過幾次還沒進展就靠 (1+次數)^1.5 往後排。"""
    return (1 - p) / p if p >= .55 else .8 if p >= .04 else .15                              # 接近 0% 的（賀齊、孟達）早上爬坡試過很多次，交給 target.py 找缺什麼


def main(limit, secs, rest, lo=200, hi=999):
    t0 = time.time(); last = None; bs = None; F = R.WORK / ('deepown-seen%s.json' % ('' if lo == 200 else lo))                 # 每組搜過幾次，重開程式也記得
    try: seen = collections.Counter({int(k): v for k, v in json.load(open(F, encoding='utf-8')).items()})
    except Exception: seen = collections.Counter()
    while time.time() - t0 < limit:
        idle(); d = B.load(); own = [tuple(x) for x in d['owned']]; st = libd.stage_now(d); wt = {l: w for l, w in draft.weights(st).items() if lo <= l <= hi}
        if R.reload_levels(): last = None                    # 敵方等級公式被實測更正過：全部重評
        if bs is None or sorted(own) != last: bs = dict(draft.bases(own, 'dob')); last = sorted(own); seen = collections.Counter({k: v * .6 for k, v in seen.items()})
        l = max((l for l in wt if wt[l] > .05), key=lambda l: wt[l] * (max(hope(bs[l]), 3 * (1 - bs[l]) if .04 <= bs[l] < .5 else .5 if bs[l] < .97 else 0) if not seen[l] else hope(bs[l])) / (1 + seen[l]) ** 1.5); seen[l] += 1; T = draft.TL(l); a = bs[l]; json.dump(seen, open(F, 'w', encoding='utf-8'))
        if a < .6 or a < .93 and seen[l] % 2 >= 1:          # 難隊都用爬坡，其他隊和直接搜尋輪流：從低關數一路爬上來（climb.py）
            o = climb.climb(own, l, secs * .6, say=lambda *x, **k: None, extra=draft.own_teams(own, l, 6)); q = [x for x in o if x[0] == T] or [(T, 0., [], 0)]; bs[l] = max(a, q[0][1] - .01)
            print(time.strftime('%H:%M:%S'), '%s%d 爬坡 %s｜第%d關 %.0f%% → %.0f%%' % (R.ROG[l].get('name'), l, ' '.join('%d:%.0f' % (x[0], 100 * x[1]) for x in o), T, 100 * a, 100 * q[0][1]), '兵法%d ' % q[0][3] + '、'.join(n + ('[%s]' % i if i else '') for n, i in q[0][2]), flush=True); continue
        ban = next((r[1] for r in draft.own_rows(own, l, 1)), None); X = cross.cross(own, T, l, tag='dox', keep=24)
        with ThreadPoolExecutor(3) as ex: V = list(ex.map(lambda k: one(own, l, T, secs, k, X, ban), range(3)))
        r = sorted((x for v in V for x in v), key=lambda z: -z[0]); bs[l] = max(a, r[0][0] - .01)
        with open(R.WORK / 'draft-9.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(l=l, T=T, A=[], teams=[[t, sid, round(p, 3)] for p, t, sid, _ in r[:8]]), ensure_ascii=False) + '\n')
        print(time.strftime('%H:%M:%S'), '%s%d 第%d關 %.0f%% → %.0f%%（各起點 %s）' % (R.ROG[l].get('name'), l, T, 100 * a, 100 * r[0][0], '/'.join('%.0f' % (100 * v[0][0]) for v in V)), r[0][3], flush=True); time.sleep(rest)


if __name__ == '__main__': main(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0, *(map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else ()))
