# -*- coding: utf-8 -*-
"""趣味寶箱 type 300 / 302 期望值、浮存與斷券機率（精確 DP + 蒙地卡羅交叉）。
來源：evidence/client-resources/runtime-cache-google-20261201/assets/config/RandomBox.xml 443~535 行。
開箱成本未知：type 300 依使用者說法假設 1 金券／次（另可加銀禮券成本做敏感度）。
"""
import sys, random
from fractions import Fraction as F
sys.stdout.reconfigure(encoding='utf-8')

# type 300: (gold, silver, yuanbao, weight)
T300 = [(2, 0, 0, 6), (4, 0, 0, 2), (8, 0, 0, 1), (0, 20, 0, 10), (0, 0, 1000, 10)]
W = sum(w for *_, w in T300)
Eg = F(sum(g * w for g, s, y, w in T300), W)
Es = F(sum(s * w for g, s, y, w in T300), W)
Ey = F(sum(y * w for g, s, y, w in T300), W)
print('type300 W=%d E[gold]=%s(%.4f) E[silver]=%.3f E[yuanbao]=%.2f net gold/open=%.4f' % (W, Eg, float(Eg), float(Es), float(Ey), float(Eg) - 1))

# type 302
T302 = [('gold6', 10), ('gold10', 6), ('gold20', 3), ('gold30', 1), ('hualong15', 5), ('crystal50000', 20)] + [('rune%d' % i, 1) for i in range(6700, 6715)]
W2 = sum(w for _, w in T302)
Eg2 = F(6 * 10 + 10 * 6 + 20 * 3 + 30 * 1, W2)
print('type302 W=%d E[gold]=%.3f E[化龍丹]=%.3f E[水晶]=%.0f P(任一一階符文)=%.3f' % (W2, float(Eg2), 15 * 5 / W2, 50000 * 20 / W2, 15 / W2))
print('  P(回收>=c 金券): ' + ', '.join('c=%d:%.3f' % (c, sum(w for (n, w) in T302 if n.startswith('gold') and int(n[4:]) >= c) / W2) for c in (3, 5, 6, 10)))

# gold step distribution for type 300: delta = -1 + R
R = {0: F(20, 29), 2: F(6, 29), 4: F(2, 29), 8: F(1, 29)}


def dp(k, N):
    """start gold k, at most N opens, stop when gold==0. returns P(complete), E[opens], E[final gold]"""
    dist = {k: F(1)}  # active states (gold>0)
    dead_final = {}
    Eopens = F(0)
    alive_before_last = None
    for n in range(N):
        if n == N - 1:
            alive_before_last = sum(dist.values())
        nd = {}
        for g, p in dist.items():
            Eopens += p
            for r, q in R.items():
                g2 = g - 1 + r
                if g2 == 0:
                    dead_final[0] = dead_final.get(0, 0) + p * q
                else:
                    nd[g2] = nd.get(g2, 0) + p * q
        dist = nd
    pc = alive_before_last
    Efinal = sum(g * p for g, p in dist.items())
    return pc, Eopens, Efinal


print('\n== 有上限 N、浮存 k：完成率、平均開數、平均淨耗金券（k−期末）、平均元寶 ==')
rows = []
for N in (1, 5, 10, 20, 50):
    for k in (1, 2, 3, 5, 10):
        if k > N and k not in (1, 2, 3, 5):
            continue
        pc, Eo, Ef = dp(k, N)
        rows.append((N, k, float(pc), float(Eo), float(k - Ef), float(Eo) * 10000 / 29))
        print('N=%2d k=%2d 完成率=%.3f 平均開=%.2f 淨耗=%.3f 元寶=%.0f 銀=%.0f' % (N, k, float(pc), float(Eo), float(k - Ef), float(Eo) * 10000 / 29, float(Eo) * 200 / 29))

print('\n== 要完成 N 次所需浮存（完成率門檻）==')
for N in (1, 5, 10, 20, 50):
    out = []
    for th in (0.5, 0.8, 0.9, 0.95, 0.99):
        k = 1
        while True:
            pc, _, _ = dp(k, N)
            if pc >= th:
                break
            k += 1
        out.append('%d%%:%d' % (int(th * 100), k))
    print('N=%2d ' % N + ' '.join(out) + '  (k=N 必定完成；完成時平均淨耗 N/29=%.2f)' % (N / 29))

print('\n== 無上限：浮存 k 的開數分布（DP 到 4000 次截斷）==')
for k in (1, 2, 3, 5):
    dist = {k: 1.0}
    surv = []
    Eo = 0.0
    for n in range(4000):
        surv.append(sum(dist.values()))
        nd = {}
        for g, p in dist.items():
            Eo += p
            for r, q in R.items():
                g2 = g - 1 + r
                if g2 > 0:
                    nd[g2] = nd.get(g2, 0) + p * float(q)
        dist = nd
    # surv[n] = P(T > n) i.e. still able to open the (n+1)th
    def P_ge(m):
        return surv[m - 1] if m - 1 < len(surv) else 0.0
    med = next(m for m in range(1, 4000) if P_ge(m + 1) < 0.5)
    print('k=%d E[開數 截斷4000]≈%.1f（理論 29k=%d）中位數=%d P(開數>=10)=%.3f P(>=29k)=%.3f P(>=100)=%.3f 平均元寶≈%.0f' % (k, Eo, 29 * k, med, P_ge(10), P_ge(29 * k), P_ge(100), Eo * 10000 / 29))

print('\n== 蒙地卡羅交叉（200,000 次）：浮存 k、上限 N 的中途斷券機率 ==')
rng = random.Random(20261221)
outcomes = [2] * 6 + [4] * 2 + [8] * 1 + [0] * 20
for N in (5, 10, 20, 50):
    line = []
    for k in (1, 2, 3, 5):
        broke = 0
        T = 200000
        for _ in range(T):
            g = k
            for n in range(N):
                g += -1 + outcomes[rng.randrange(29)]
                if g == 0 and n < N - 1:
                    broke += 1
                    break
        pc, _, _ = dp(k, N)
        line.append('k=%d MC斷券=%.3f DP=%.3f' % (k, broke / T, 1 - float(pc)))
    print('N=%2d ' % N + ' | '.join(line))

print('\n== 銀禮券附加成本敏感度（MC，起始金券 k=5、銀 590；N=無上限但最多 2000 次）==')
for cs in (0, 10, 20, 50):
    T = 40000
    tot_open = 0
    tot_y = 0
    stop_silver = 0
    for _ in range(T):
        g, s, n, y = 5, 590, 0, 0
        while g >= 1 and s >= cs and n < 2000:
            g -= 1; s -= cs; n += 1
            o = rng.randrange(29)
            if o < 6: g += 2
            elif o < 8: g += 4
            elif o < 9: g += 8
            elif o < 19: s += 20
            else: y += 1000
        tot_open += n; tot_y += y
        if g >= 1 and s < cs:
            stop_silver += 1
    print('每次另付銀 %2d：平均開 %.1f 次、元寶 %.0f、因銀不足停止 %.1f%%' % (cs, tot_open / T, tot_y / T, stop_silver / T * 100))


# ---- 12/21 晚間補充：沒有次數上限時，持券 k 張的元寶分布（逐次模擬；Claude 主對話）----
def _no_cap_quantiles(seed=20261221):
    import random
    random.seed(seed)
    yb = 1000 * 10 / 29
    def run(k):
        c, t, r = k, 0, random.random
        while c > 0:
            u = r() * 29
            c += 1 if u < 6 else 3 if u < 8 else 7 if u < 9 else -1
            t += 1
        return t
    for k, n in ((1, 20000), (5, 20000), (14, 8000), (30, 4000), (49, 3000), (90, 2000)):
        ts = sorted(run(k) for _ in range(n))
        p = lambda q: ts[min(n - 1, int(q * n))] * yb / 1e4
        print(f"k={k:>2} 平均(萬) {sum(ts)/n*yb/1e4:5.1f} P10 {p(.1):5.1f} 中位 {p(.5):5.1f} P90 {p(.9):6.1f} "
              f"達37.3萬 {sum(t*yb >= 373000 for t in ts)/n:.0%}")


if __name__ == "__main__" and "--nocap" in sys.argv:
    _no_cap_quantiles()


# ---- 12/21 使用者補充：寶箱不定期開，平均約每週 30 箱 ----
def _week30(seed=20261221, runs=3000, weeks=104, N=30):
    import random
    P = [(6/29, 1), (2/29, 3), (1/29, 7), (20/29, -1)]
    yb = 1000 * 10 / 29
    def p_complete(k):
        dist = {k: 1.0}
        for _ in range(N):
            nd = {}
            for b, pr in dist.items():
                if b <= 0:
                    continue
                for p, d in P:
                    nd[b + d] = nd.get(b + d, 0) + pr * p
            dist = nd
        return sum(pr for b, pr in dist.items() if b >= 0)
    print("單週開滿機率:", ", ".join(f"k={k}:{p_complete(k):.0%}" for k in (5, 10, 15, 18, 20, 25)))
    random.seed(seed)
    def season(k, dungeon):
        b, opens, full, paid, short = k, 0, 0, 0, None
        for w in range(weeks):
            if dungeon and b >= 1:
                b -= 1; paid += 1
            n = 0
            while n < N and b > 0:
                u = random.random() * 29
                b += 1 if u < 6 else 3 if u < 8 else 7 if u < 9 else -1
                n += 1
            opens += n
            if n == N:
                full += 1
            elif short is None:
                short = w
        return opens * yb / 1e4, full, paid, short
    for k in (18, 36, 90):
        for dg in (False, True):
            R = sorted(season(k, dg) for _ in range(runs))
            v = sorted(x[0] for x in R)
            q = lambda p: v[min(runs - 1, int(p * runs))]
            alive = sum(1 for x in R if x[3] is None or x[3] >= 52) / runs
            print(f"起始{k}張{'＋地牢' if dg else ''}: 兩年元寶平均 {sum(v)/runs:.1f} 萬 P10 {q(.1):.1f} 中位 {q(.5):.1f} "
                  f"P90 {q(.9):.1f}; 一年不斷券 {alive:.0%}")


if __name__ == "__main__" and "--week30" in sys.argv:
    _week30()
