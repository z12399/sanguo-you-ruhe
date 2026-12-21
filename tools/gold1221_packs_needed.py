# -*- coding: utf-8 -*-
"""超級十連抽：各目標「第幾包達成」的分位數（含抽卡獎勵里程碑；G1 十格獨立）。
沿用 superpack.py 的帳號狀態與里程碑。用法：python tools/gold1221_packs_needed.py [trials]
"""
import sys
import importlib.util
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
TRIALS = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NMAX = 400
ROOT = "E:/sanguo-you-ruhe/"

# 只取 superpack.py 的資料定義（不跑它的主流程）：用 exec 讀到 (c) 之前
src = open(ROOT + "tools/gold1221_superpack.py", encoding="utf-8").read()
head = src.split("# ---------- (a) 每包期望 ----------")[0]
ns = {}
exec(compile(head, "superpack_head", "exec"), ns)
cards, hold, SOULS0, MILE, pool, rare, NAME = (ns[k] for k in ("cards", "hold", "SOULS0", "MILE", "pool", "rare", "NAME"))
START, PRICE = ns["START_PROGRESS"], ns["PRICE"]

cp, sp = pool(2)
cpd = dict(cp)
TRACK = [64, 75, 79, 70, 69, 78]
s_other = sum(w for c, w in cp if rare(c) == "4" and c not in TRACK)
a_tot = sum(w for c, w in cp if rare(c) == "3")
cvec = [cpd[c] for c in TRACK] + [s_other, a_tot]
soul_ids = [c for c, _ in sp]
svec = [w for _, w in sp]

# 目標：(名稱, 卡ID, 需要的份數)
TARGETS = [("朱然 1★", 163, 1), ("朱然 2★", 163, 2), ("辛憲英 5★（再2份）", 156, 2), ("龐德第二張 1★", 157, 1),
           ("龐德第三張到 5★（共6份）", 157, 6), ("程昱 2★", 166, 1), ("張溫 1★", 173, 1), ("郝昭 1★", 168, 1),
           ("王平 5★", 79, 1), ("左慈 5★", 64, 1), ("宋朝第二張 5★（再2份）", 70, 2), ("于吉第二張 5★（再2份）", 69, 2),
           ("南華一張到 5★（再4份）", 75, 4), ("馬騰第二張 5★（5份）", 78, 5)]


def mile_souls_at(n):
    prog = START + n * PRICE
    out = {}
    for th, _, s in MILE:
        if th <= prog and s:
            out[s[0]] = out.get(s[0], 0) + s[1]
    return out


def run(soul_mode, seed):
    rng = np.random.default_rng(seed)
    T = TRIALS
    cc = np.zeros((T, len(cvec)), dtype=np.int64)
    sc = np.zeros((T, len(svec)), dtype=np.int64)
    first = {t[0]: np.full(T, -1) for t in TARGETS}
    for n in range(1, NMAX + 1):
        cc += rng.multinomial(10, cvec, size=T)
        if soul_mode == "S1":
            sc += rng.multinomial(5, svec, size=T)
        else:
            sc += 5 * rng.multinomial(1, svec, size=T)
        ms = mile_souls_at(n)
        for name, c, need in TARGETS:
            whole = cc[:, TRACK.index(c)] if c in TRACK else 0
            souls = (sc[:, soul_ids.index(c)] if c in soul_ids else 0) + SOULS0.get(c, 0) + ms.get(c, 0)
            got = whole + souls // 30
            f = first[name]
            newly = (f < 0) & (got >= need)
            f[newly] = n
    return first


res = {m: run(m, 99 + i) for i, m in enumerate(("S1", "S2"))}
print(f"達成所需包數（蒙地卡羅 {TRIALS} 次；含里程碑；起點＝12/21 散魂、12/05 累抽 263,200；>{NMAX} 記為未達）")
print("| 目標 | 平均包數 S1 | 50% S1 | 80% S1 | 50% S2 | 80% S2 | 80% 約需元寶 S1 |")
for name, c, need in TARGETS:
    row = []
    for m in ("S1", "S2"):
        f = res[m][name].astype(float)
        f[f < 0] = NMAX + 1
        q50, q80 = np.quantile(f, 0.5, method="higher"), np.quantile(f, 0.8, method="higher")
        row.append((np.mean(np.minimum(f, NMAX)), np.inf if q50 > NMAX else q50, np.inf if q80 > NMAX else q80))
    fmt = lambda x: ">%d" % NMAX if np.isinf(x) else "%d" % x
    print(f"| {name} | {row[0][0]:.0f} | {fmt(row[0][1])} | {fmt(row[0][2])} | {fmt(row[1][1])} | {fmt(row[1][2])} | "
          f"{'—' if np.isinf(row[0][2]) else f'{row[0][2] * PRICE / 10000:.1f} 萬'} |")
