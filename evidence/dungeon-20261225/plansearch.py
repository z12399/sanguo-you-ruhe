"""省電核心上的搜尋員：以全局計畫（plan.json）的配置為底，輪流替各敵陣找更好的隊（可換銘文、可用沒拿到的卡），找到的記到 WORK/plan-found.jsonl，
由大核心上的 plan.py 統一判斷要不要收。用法：SG_CORES=little SG_BG=1 python plansearch.py <總秒數> [每組秒數]"""
import collections, json, sys, time
import rogsim as R, brain as B, draft, target, libd, climb, plan


def load():
    d, own, st = plan.mine(); s = plan.Plan(own, draft.pool({n for n, _ in own}), st, tag='ps'); q = json.load(open(plan.F, encoding='utf-8'))
    s.a.update({n: i for n, i in q['a'].items() if n in s.a})
    for l, v in q['sh'].items():
        for t, sid in v:
            if all(n in s.a for n in t): s.add(int(l), t, sid)
    s.p = {int(l): v for l, V in ({**q['top'], **q.get('toph', {})} if q.get('top') else {l: [x] for l, x in q['p'].items()}).items() for v in [[(x[0], tuple(x[1]), x[2]) for x in V if all(n in s.a for n in x[1])]] if v}; s.dep = {n: {int(l): x for l, x in v.items()} for n, v in q.get('dep', {}).items()}; return s


def main(limit, secs):
    t0 = time.time(); it = 0; seen = plan.seen0('plansearch'); lw = target.liked()
    while time.time() - t0 < limit:
        climb.idle(); it += 1; s = load(); L = [l for l in s.wt if s.p.get(l) and .05 <= s.p[l][0][0] < .97]
        l = max(L, key=lambda l: s.wt[l] * min(1.1, draft.use(s.p[l][0][0])) / (1 + seen[l]) ** 1.2); seen[l] += 1; plan.seen1('plansearch', seen); b = s.p[l][0][0]; t1 = time.time(); lk = s.lock(l); r = plan.search(s, l, secs, lw, lock=lk, free=2 if it % 3 == 0 else 9); g = [x for x in r if x[0] > b + .03][:3]
        print(time.strftime('%H:%M:%S'), '%s %.0f%% → %s，鎖 %d 張，搜 %.0f 秒' % (plan.name(l), 100 * b, ' '.join('%.0f（換%d）' % (100 * p, len(ch)) for p, _, _, ch in r[:4]), len(lk), time.time() - t1), flush=True)
        if g:
            with open(R.WORK / 'plan-found.jsonl', 'a', encoding='utf-8') as f:
                for p, t, sid, ch in g: f.write(json.dumps([l, round(p, 3), list(t), sid, ch], ensure_ascii=False) + '\n')


if __name__ == '__main__': main(float(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 100)
