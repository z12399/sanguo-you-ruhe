"""省電核心上的搜尋員（取代 plansearch.py 的隨機搜尋，2026-12-26 18:20）：以全局計畫的配置為底，替每組敵陣換不同的起點往上爬。
起點從「全部敵陣的好隊」裡挑：先看哪幾隊直接拿來打這組就不錯，跳過和用過的起點只差兩張卡以內的（那會爬回同一個地方）。
動到別組很靠的銘文要扣分（plan.soft）。找到的隊都記到 WORK/plan-found.jsonl：比現在好的 plan.py 會收，其他的留給 assign.py 當候選。
用法：SG_CORES=little SG_BG=1 python softclimb.py <總秒數>"""
import collections, json, sys, time
import rogsim as R, draft, plan, plansearch, polish, climb

UF = R.WORK / 'soft-used.json'; say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)


def bank(s, l):
    """[((卡, 銘文), …), 兵法]：各敵陣在計畫裡的前三隊，加上放開爬找到的隊。備案（l＋1000）只留現在有的卡。"""
    pool = {n for n in s.a if l < plan.H or n in s.now}; out = [(tuple((n, s.a[n]) for n in x[1]), x[2]) for q in s.p for x in s.p[q][:3]]
    try: out += [(tuple(map(tuple, x[2])), x[3]) for x in map(json.loads, open(R.WORK / 'free.jsonl', encoding='utf-8')) if x[1] >= .5]
    except OSError: pass
    try: out += [(tuple((n, x[4].get(n, s.a[n])) for n in x[2]), x[3]) for x in map(json.loads, open(R.WORK / 'plan-found.jsonl', encoding='utf-8')) if x[0] % plan.H == l % plan.H and all(n in s.a for n in x[2])][-60:]      # 這組以前找到過的好隊（帶它當時要換的銘文）
    except OSError: pass
    return [x for x in dict.fromkeys(out) if all(n in pool for n, _ in x[0]) and sum(R.cost([polish.enc(y)]) for y in x[0]) <= s.cap]


def main(limit):
    t0 = time.time()
    while time.time() - t0 < limit:
        climb.idle(); t1 = time.time(); s = plansearch.load(); s.tag = 'so'; o = s.cur(); H = plan.H
        try: used = json.load(open(UF, encoding='utf-8'))
        except Exception: used = {}
        same = lambda l: l in o and l + H in o and o[l][1:] == o[l + H][1:]; W = lambda l: 0 if l not in o or l >= H and same(l - H) else s.full(l) if same(l) else s.wt[l]
        l = max(s.wt, key=lambda l: W(l) * min(1.1, draft.use(o[l][0]) if l in o else 0) / (1 + len(used.get(str(l), []))) ** 1.1); X = bank(s, l); e = l % H; U = [set(x) for x in used.get(str(l), [])]
        X = [x for x in X if all(len({n for n, _ in x[0]} - u) >= 3 for u in U)] or X; z = polish.rate(X, e, 16, 31); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * y[1][1]))[:40]]
        z = polish.rate(X, e, 120, 32); dep = s.deps(); hurt = {n: sum(v for q, v in d.items() if q % H != e) for n, d in dep.items()}; w = s.full(l); pen = lambda t: sum(hurt.get(n, 0) + plan.LI + s.rare(n, i) for n, i in t if i != s.a[n])
        X = [x for x, _ in sorted(zip(X, z), key=lambda y: w * draft.use(max(y[1][0], .003 * max(0, 10 + y[1][1]))) + min(.4, .1 * pen(y[0][0])))]; b = o[l][0]; used.setdefault(str(l), []).append([n for n, _ in X[0][0]]); UF.write_text(json.dumps(used, ensure_ascii=False), encoding='utf-8'); r = plan.soft(s, l, 0, say, starts=X[:1], lams=(.1, .2, .35, .6, 1.) if pen(X[0][0]) > .5 else (1.,))
        for p, t, sid, ch in r:
            if p >= .4:
                with open(R.WORK / 'plan-found.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps([e, round(p, 3), list(t), sid, ch], ensure_ascii=False) + '\n')
            say('%s 第%d個起點 %.0f%%（現在 %.0f%%）換 %d 個銘文，%.0f 秒' % (plan.name(l), len(used[str(l)]), 100 * p, 100 * b, len(ch), time.time() - t1))


if __name__ == '__main__': main(float(sys.argv[1]))
