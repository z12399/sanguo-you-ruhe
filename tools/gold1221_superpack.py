# -*- coding: utf-8 -*-
"""超級十連抽（2888 元寶，VIP6）整包價值評估。

資料來源（全部唯讀）：
- evidence/live-cardshop-offers-20261101.json  offers[1]/[2]/[5]/[6]（10/23 快取；12/05 實機核對超級包權重相同）
- evidence/client-resources/runtime-cache-google-20261031/assets/config/CardBaseInfo.xml（Rare、maxstar、Name）
- evidence/roster-20261218/cards.json（12/18 持卡）
- 12/21 散魂頁截圖 outputs/gold1221-c15..c21.png（人工讀數，寫死在 SOULS0）

用法：python tools/gold1221_superpack.py [trials]
"""
import json
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from math import comb

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = "E:/sanguo-you-ruhe/"
TRIALS = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
PRICE = 2888
START_PROGRESS = 263200  # 12/05 抽卡獎勵進度（之後是否變動未知）

# ---------- 載入 ----------
cards = {int(c.attrib["ID"]): c.attrib
         for c in ET.parse(ROOT + "evidence/client-resources/runtime-cache-google-20261031/assets/config/CardBaseInfo.xml").getroot().iter("Card")}
NAME = {k: v["Name"] for k, v in cards.items()}
offers = json.load(open(ROOT + "evidence/live-cardshop-offers-20261101.json", encoding="utf-8"))["offers"]
roster = json.load(open(ROOT + "evidence/roster-20261218/cards.json", encoding="utf-8"))
hold = defaultdict(list)
for c in roster["cards"]:
    hold[c["card"]["id"]].append(c["card"]["stars"])
for k in hold:
    hold[k].sort(reverse=True)
hold[166] = [1]  # 程昱 1★：任務共同背景（12/18 之後新增）

# 12/21 散魂頁（gold1221-c15..c21.png 讀數；甄姬未截到）
SOULS0 = {64: 7, 156: 6, 166: 19, 168: 4, 79: 24, 80: 25, 157: 18, 69: 16, 154: 3,
          163: 2, 173: 0, 65: 24, 70: 15, 75: 22, 153: 26, 25: 21}

# ---------- 缺口定義（份＝1★＝30 魂） ----------
# base: 計算星數的那一張目前星級；cap: 最多算幾份有用
GAP = {
    156: dict(base=3, cap=2, note="辛憲英 3★→5★"),
    157: dict(base=None, cap=6, note="龐德：第1份＝第二張1★（神速用），第2～6份＝第三張往5★"),
    163: dict(base=0, cap=5, note="朱然 未持有"),
    166: dict(base=1, cap=4, note="程昱 1★→5★（價值低：已測無效）"),
    173: dict(base=0, cap=5, note="張溫 未持有（價值低）"),
    168: dict(base=0, cap=5, note="郝昭 未持有"),
    75: dict(base=1, cap=4, note="南華 1★×2，補一張到5★（使用者：5★用途不明）"),
    64: dict(base=4, cap=1, note="左慈 4★→5★"),
    79: dict(base=4, cap=1, note="王平 4★→5★（使用者走寶庫）"),
    70: dict(base=3, cap=2, note="宋朝第二張 3★→5★"),
    69: dict(base=3, cap=2, note="于吉第二張 3★→5★（併入現有1★則只差1份）"),
    78: dict(base=0, cap=5, note="馬騰第二張（記憶 12/03：只有一張、改豪氣麻煩）"),
}
HIGH = [156, 157, 163, 70]  # 使用者點名的高優先（辛憲英、龐德、朱然、宋朝第二張）

# 抽卡獎勵里程碑（docs/phantom-vault-super-pack-20261205.md 第 79～101 行）
MILE = [(280000, "紅瞳!", None), (300000, "藍瞳!", None), (320000, "王越×20", (65, 20)),
        (340000, "幻化!", None), (360000, "左慈×20", (64, 20)), (380000, "麒麟!", None),
        (400000, "于吉×20", (69, 20)), (420000, "鬥魂!", None), (440000, "宋朝×20", (70, 20)),
        (460000, "七殺!", None), (480000, "王平×20", (79, 20)), (500000, "貪狼!", None),
        (520000, "法正×20", (80, 20)), (540000, "深淵!", None), (560000, "董白×20", (153, 20)),
        (580000, "衛道!", None), (600000, "諸葛恪×20", (154, 20)), (620000, "魅影!", None),
        (640000, "辛憲英×20", (156, 20)), (660000, "魏緣!", None), (680000, "龐德×20", (157, 20)),
        (700000, "蜀緣!", None), (750000, "張仲景×15", (158, 15)), (800000, "吳緣!", None),
        (850000, "曹植×15", None), (900000, "群緣!", None), (950000, "鄧艾×15", None),
        (1000000, "信仰", None), (1100000, "朱然×15", (163, 15)), (1200000, "祝福!", None),
        (1300000, "程昱×15", (166, 15))]


def milestones(spent):
    prog = START_PROGRESS + spent
    got = [m for m in MILE if m[0] <= prog]
    return prog, got


def norm(lst):
    tot = sum(w for _, w in lst)
    return [(c, w / tot) for c, w in lst]


def pool(oi):
    o = offers[oi]
    return norm([(e["card_id"], e["raw_value_f32"]) for e in o["cards"]]), \
        norm([(e["card_id"], e["raw_value_f32"]) for e in o["card_souls"]])


def rare(c):
    return cards[c]["Rare"]


def maxstar(c):
    return int(cards[c]["maxstar"])


def cls(c):
    h = hold.get(c, [])
    if not h:
        return "未持有"
    return "已滿星" if h[0] >= maxstar(c) else "持有未滿"


# ---------- (a) 每包期望 ----------
cp, sp = pool(2)
pS = sum(w for c, w in cp if rare(c) == "4")
pA = sum(w for c, w in cp if rare(c) == "3")
q = 1 - pS
P0 = q ** 10
P1 = 10 * pS * q ** 9
extra_topup = 2 * P0 + P1          # 假設二：不足 2 張 S 補到 2 張
ES = {"G1 十格獨立": 10 * pS, "G2 不足補到2S": 10 * pS + extra_topup, "G3 兩格固定S": 8 * pS + 2}
mult_S = {k: v / (10 * pS) for k, v in ES.items()}
print(f"超級包：S 單格 {pS:.4%}、A {pA:.4%}；P(10格<2S)={P0 + P1:.4%}")
for k, v in ES.items():
    print(f"  {k}: 每包 S 期望 {v:.4f} 張（相對 G1 ×{mult_S[k]:.4f}）；A {10 - v:.4f} 張")

def per_pack_card(c, w, g):
    if rare(c) == "4":
        return 10 * w * mult_S[g]
    a_mult = (10 - ES[g]) / (10 * pA)
    return 10 * w * a_mult

per_card = defaultdict(lambda: defaultdict(float))
for c, w in cp:
    for g in ES:
        per_card[c]["card_" + g] = per_pack_card(c, w, g)
for c, w in sp:
    per_card[c]["soul"] = 5 * w

print("\n(a) 有缺口或點名卡：每包期望（整卡份數／卡魂個數／合計份數，G1 與 G2）")
for c in [156, 157, 163, 166, 173, 168, 75, 64, 79, 70, 69, 154, 35, 65, 153]:
    d = per_card[c]
    c1, c2 = d.get("card_G1 十格獨立", 0), d.get("card_G2 不足補到2S", 0)
    s = d.get("soul", 0)
    print(f"  {NAME[c]}({c}) {cls(c)} 持有{hold.get(c, [])} 散魂{SOULS0.get(c, '?')}: 整卡 G1 {c1:.4f} / G2 {c2:.4f}；魂 {s:.4f} 個；"
          f"合計 G1 {c1 + s / 30:.4f} 份 / G2 {c2 + s / 30:.4f} 份")

# ---------- (b) 依帳號分類 ----------
print("\n(b) 依帳號分類：每包期望份數（整卡＋魂/30）")
for g in ES:
    agg = defaultdict(float)
    for c, w in cp:
        k = ("S" if rare(c) == "4" else "A") + cls(c)
        agg[k] += per_card[c]["card_" + g]
    for c, w in sp:
        agg["魂" + cls(c)] += per_card[c]["soul"] / 30
    print(" ", g, {k: round(v, 4) for k, v in sorted(agg.items())})

# 第二張有價值的已滿星卡（宋朝、于吉）另列
print("  其中已滿星但第二張有價值：宋朝 G1 %.4f 份、于吉 G1 %.4f 份" % (
    per_card[70]["card_G1 十格獨立"] + per_card[70]["soul"] / 30,
    per_card[69]["card_G1 十格獨立"] + per_card[69]["soul"] / 30))
print("  池內 S 整卡不是 5★ 的只有：", [(NAME[c], hold.get(c)) for c, w in cp if rare(c) == "4" and cls(c) != "已滿星"])
print("  池內 A 整卡（maxstar=4）未滿的：", [(NAME[c], hold.get(c)) for c, w in cp if rare(c) == "3" and cls(c) != "已滿星"])

# ---------- (c) N 包累積：蒙地卡羅 ----------
TRACK_CARD = [64, 75, 79, 70, 69, 78]                      # 整卡池裡要追的
s_other = sum(w for c, w in cp if rare(c) == "4" and c not in TRACK_CARD)
a_tot = sum(w for c, w in cp if rare(c) == "3")
cvec = [dict(cp)[c] for c in TRACK_CARD] + [s_other, a_tot]
is_s = np.array([True] * len(TRACK_CARD) + [True, False])
pS_vec = np.array(cvec) * is_s
pS_vec = pS_vec / pS_vec.sum()
soul_ids = [c for c, _ in sp]
svec = [w for _, w in sp]
SNAP = [1, 10, 30, 50, 129, 131, 145]


def simulate(g, soul_mode, seed):
    rng = np.random.default_rng(seed)
    T = TRIALS
    card_cnt = np.zeros((T, len(cvec)), dtype=np.int64)
    soul_cnt = np.zeros((T, len(svec)), dtype=np.int64)
    snaps = {}
    for n in range(1, max(SNAP) + 1):
        if g == "G3":
            d = rng.multinomial(8, cvec, size=T) + rng.multinomial(2, pS_vec, size=T)
        else:
            d = rng.multinomial(10, cvec, size=T)
            if g == "G2":
                ns = (d * is_s).sum(axis=1)
                deficit = np.clip(2 - ns, 0, None)
                if deficit.any():
                    for k in (1, 2):
                        idx = np.where(deficit == k)[0]
                        if len(idx):
                            add = rng.multinomial(k, pS_vec, size=len(idx))
                            d[idx] += add
                            d[idx, -1] -= k
        card_cnt += d
        if soul_mode == "S1":
            soul_cnt += rng.multinomial(5, svec, size=T)
        else:
            soul_cnt += 5 * rng.multinomial(1, svec, size=T)
        if n in SNAP:
            snaps[n] = (card_cnt.copy(), soul_cnt.copy())
    return snaps


def copies_for(c, card_cnt, soul_cnt, mile_souls):
    whole = card_cnt[:, TRACK_CARD.index(c)] if c in TRACK_CARD else 0
    souls = (soul_cnt[:, soul_ids.index(c)] if c in soul_ids else 0) + SOULS0.get(c, 0) + mile_souls.get(c, 0)
    return whole + souls // 30, souls % 30


def summarize(snaps, with_mile):
    out = {}
    for n, (cc, sc) in snaps.items():
        prog, got = milestones(n * PRICE)
        ms = defaultdict(int)
        if with_mile:
            for _, _, s in got:
                if s:
                    ms[s[0]] += s[1]
        row = {}
        total_filled = 0.0
        high_filled = 0.0
        for c, gdef in GAP.items():
            T_, rem = copies_for(c, cc, sc, ms)
            T_ = np.asarray(T_)
            filled = np.minimum(T_, gdef["cap"])
            total_filled += filled.mean()
            if c == 78:
                row["_mateng_filled"] = filled.mean()
            if c in HIGH:
                high_filled += filled.mean()
            if c == 157:
                r = dict(E_copies=T_.mean(), E_filled=filled.mean(), P_second=(T_ >= 1).mean(),
                         E_third_star=np.minimum(5, np.maximum(0, T_ - 1)).mean(), P_third5=(T_ >= 6).mean())
            else:
                star = np.minimum(5, gdef["base"] + T_)
                r = dict(E_copies=T_.mean(), E_filled=filled.mean(), E_star=star.mean(),
                         P_ge1=(T_ >= 1).mean(), P_full=(T_ >= gdef["cap"]).mean())
            row[c] = r
        # 法正只靠里程碑
        fz = SOULS0[80] + ms.get(80, 0)
        row[80] = dict(E_copies=fz // 30, E_filled=min(1, fz // 30))
        total_filled += min(1, fz // 30)
        # 溢出
        s_surplus = cc[:, TRACK_CARD.index(64)].mean() + cc[:, TRACK_CARD.index(75)].mean() + \
            cc[:, TRACK_CARD.index(79)].mean() + cc[:, TRACK_CARD.index(70)].mean() + cc[:, TRACK_CARD.index(69)].mean()
        row["_whole_S_other"] = cc[:, -2].mean()
        row["_whole_A"] = cc[:, -1].mean()
        row["_total_filled"] = total_filled
        row["_high_filled"] = high_filled
        row["_prog"] = prog
        row["_mile"] = [m[1] for m in got]
        out[n] = row
    return out


results = {}
for g in ("G1", "G2", "G3"):
    for sm in ("S1", "S2"):
        if g == "G3" and sm == "S2":
            continue
        snaps = simulate(g, sm, seed={"G1": 11, "G2": 22, "G3": 33}[g] * 10 + {"S1": 1, "S2": 2}[sm])
        results[(g, sm, True)] = summarize(snaps, True)
        results[(g, sm, False)] = summarize(snaps, False)

print(f"\n(c) N 包累積（蒙地卡羅 {TRIALS} 次；G1＝十格獨立、S1＝5 魂各自獨立；括號內為 S2＝5 魂同一種）")
base = results[("G1", "S1", True)]
alt = results[("G1", "S2", True)]
nomile = results[("G1", "S1", False)]
for n in SNAP:
    r, ra, rn = base[n], alt[n], nomile[n]
    print(f"\n N={n}（{n * PRICE:,} 元寶；累計 {r['_prog']:,}）里程碑：{'、'.join(r['_mile']) or '無'}")
    print(f"   有缺口合計補 {r['_total_filled']:.2f} 份（不含里程碑 {rn['_total_filled']:.2f}；扣掉馬騰第二張 {r['_total_filled'] - r['_mateng_filled']:.2f}／{rn['_total_filled'] - rn['_mateng_filled']:.2f}）；高優先四張 {r['_high_filled']:.2f} 份；"
          f"溢出整卡 S {r['_whole_S_other']:.1f} 張、A {r['_whole_A']:.1f} 張")
    for c in GAP:
        x, xa = r[c], ra[c]
        if c == 157:
            print(f"   {NAME[c]}: 期望份數 {x['E_copies']:.2f}；P(第二張)={x['P_second']:.1%}（{xa['P_second']:.1%}）；"
                  f"第三張期望 {x['E_third_star']:.2f}★；P(第三張5★)={x['P_third5']:.1%}")
        else:
            print(f"   {NAME[c]}: 期望份數 {x['E_copies']:.2f}；期望星 {x['E_star']:.2f}★；P(≥1份)={x['P_ge1']:.1%}（{xa['P_ge1']:.1%}）；"
                  f"P(補滿{GAP[c]['cap']}份)={x['P_full']:.1%}（{xa['P_full']:.1%}）")
    print(f"   法正（只靠里程碑）: {r[80]['E_copies']} 份")

print("\n保底假設差異（N=129，含里程碑，S1）：")
for g in ("G1", "G2", "G3"):
    r = results[(g, "S1", True)][129]
    print(f"  {g}: 缺口合計 {r['_total_filled']:.2f} 份；左慈 P滿 {r[64]['P_full']:.1%}；南華期望星 {r[75]['E_star']:.2f}；"
          f"宋朝第二張 P滿 {r[70]['P_full']:.1%}；溢出 S {r['_whole_S_other']:.1f}、A {r['_whole_A']:.1f}")

# ---------- (e) 點名卡是否在池內 ----------
print("\n(e) 點名卡是否在超級包池內（整卡／卡魂）")
cpd, spd = dict(cp), dict(sp)
for c in [79, 156, 157, 75, 64, 69, 70, 154, 166, 163, 173, 168, 182, 175, 181, 162, 167, 158, 169, 164, 171, 25, 155, 80, 78]:
    print(f"  {NAME[c]}({c}): 整卡 {cpd.get(c, 0):.4%}／卡魂 {spd.get(c, 0):.4%}；持有 {hold.get(c, [])}；散魂 {SOULS0.get(c, '?')}")

# ---------- (d) 和其他元寶用途比 ----------
print("\n(d) 每萬元寶的有缺口份數（目前狀態、未封頂的邊際期望）")


def gap_rate(oi, price, souls_per_pull):
    cpo, spo = pool(oi)
    pulls = 10000 / price
    tot = defaultdict(float)
    for c, w in cpo:
        if c in GAP:
            tot[c] += 10 * w * pulls
    if souls_per_pull:
        for c, w in spo:
            if c in GAP:
                tot[c] += souls_per_pull * w * pulls / 30
    return tot


rows = [("超級十連抽 2888（V6）", 2, PRICE, 5), ("元寶十連 450", 1, 450, 10),
        ("魏蜀十連 500（V1，不計魂）", 5, 500, 0), ("吳群十連 500（V1，不計魂）", 6, 500, 0)]
for label, oi, price, spp in rows:
    t = gap_rate(oi, price, spp)
    tot = sum(t.values())
    hi = sum(v for c, v in t.items() if c in HIGH)
    top = sorted(t.items(), key=lambda x: -x[1])[:6]
    quick = sum(v for c, v in t.items() if c in (64, 79, 70, 69))
    print(f"  {label}: 每萬 {10000 / price:.2f} 抽；缺口 {tot:.3f} 份（高優先 {hi:.3f}；左慈王平宋朝于吉這四張會先補滿 {quick:.3f}）；主要："
          + "、".join(f"{NAME[c]} {v:.3f}" for c, v in top))

# 幻境寶庫
W = [1.6, 1.6, 4, 8, 8, 0.4, 20, 20, 15, 20, 4, 0.4]


def spins_to_hit(targets, weights, n=200000, seed=7):
    rng = np.random.default_rng(seed)
    tot = 0
    for _ in range(n):
        alive = list(range(12))
        k = 0
        while True:
            w = np.array([weights[i] for i in alive], dtype=float)
            i = alive[rng.choice(len(alive), p=w / w.sum())]
            k += 1
            if i in targets:
                break
            alive.remove(i)
        tot += k
    return tot / n


print("  幻境寶庫（每轉 600；進庫 4,500）：")
uni = {1: 13 / 2, 2: 13 / 3}
wsim = {"12點×10": spins_to_hit({0}, W, 40000), "2或3點×6任一": spins_to_hit({2, 3}, W, 40000),
        "3點×6": spins_to_hit({3}, W, 40000), "2點×6": spins_to_hit({2}, W, 40000)}
for label, souls, k in [("×6 指定一格", 6, 1), ("×6 兩格都是缺口卡", 6, 2), ("×10 指定一格", 10, 1), ("×10 兩格都是缺口卡", 10, 2)]:
    sp_ = uni[k]
    cost_in = 4500 + 600 * sp_
    print(f"    均等假設 {label}: 平均 {sp_:.2f} 轉；含進庫 {cost_in:,.0f} → 每萬 {souls / 30 / cost_in * 10000:.3f} 份；"
          f"已在庫內 {600 * sp_:,.0f} → 每萬 {souls / 30 / (600 * sp_) * 10000:.3f} 份")
for label, sp_ in wsim.items():
    souls = 10 if "×10" in label else 6
    cost_in = 4500 + 600 * sp_
    print(f"    外圈權重假設 {label}: 平均 {sp_:.2f} 轉；含進庫 {cost_in:,.0f} → 每萬 {souls / 30 / cost_in * 10000:.3f} 份")

# 37.3 萬同預算（封頂）對照：勢力包
print("\n  同 37.3 萬（372,552）預算，封頂後的缺口份數期望（解析近似：卜瓦松）：")
from math import exp, factorial


def e_min_poisson(lam, cap):
    # E[min(X,cap)], X~Poisson(lam)
    pk = exp(-lam)
    acc, below = 0.0, 0.0
    for k in range(cap):
        acc += k * pk
        below += pk
        pk = pk * lam / (k + 1)
    return acc + cap * (1 - below)


for label, oi, price in [("超級十連抽 2888（只算整卡）", 2, 2888), ("魏蜀十連 500", 5, 500), ("吳群十連 500", 6, 500), ("元寶十連 450", 1, 450)]:
    cpo, _ = pool(oi)
    pulls = 372552 / price
    s = []
    tot = 0
    for c, w in cpo:
        if c in GAP:
            lam = 10 * w * pulls
            f = e_min_poisson(lam, GAP[c]["cap"])
            tot += f
            s.append(f"{NAME[c]} 期望{lam:.2f}→封頂{f:.2f}")
    print(f"    {label}（{pulls:.0f} 抽）：封頂缺口 {tot:.2f} 份；" + "、".join(s))

json.dump({str(k): {str(n): {str(c): v for c, v in row.items()} for n, row in val.items()}
           for k, val in results.items()},
          __import__("os").makedirs(ROOT + "outputs/claude-gold-superpack", exist_ok=True) or open(ROOT + "outputs/claude-gold-superpack/results.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1, default=lambda o: float(o) if hasattr(o, "__float__") else str(o))
print("\n已寫出 outputs/claude-gold-superpack/results.json")
