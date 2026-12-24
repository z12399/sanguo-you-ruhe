# -*- coding: utf-8 -*-
"""金券花法（闖天關角度）：普通十連 10 券、超級抽 30 券（VIP8）對自選。
機率取自 evidence/live-cardshop-offers-20261101.json（10/30 快取，當期是否相同未驗）。
1 張 1★＝30 魂。保底改抽規則未知，十格當獨立。"""
import json, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
O = json.load(open("evidence/live-cardshop-offers-20261101.json", encoding="utf-8"))["offers"]
W = {163: ("朱然", 49), 169: ("凌操", 99), 182: ("沮授", 99), 168: ("郝昭", 99)}
rng = np.random.default_rng(1224)
def pool(o):
    d = {e["card_id"]: e["raw_value_f32"] / 100 for e in o["cards"]}
    s = {e["card_id"]: e["raw_value_f32"] / 100 for e in o["card_souls"]}
    return [d.get(i, 0) for i in W], [s.get(i, 0) for i in W]
def cost_first(c, s, price, i, n=10000, m=1500):
    """只追一張 1★：整卡或 30 魂先到；回傳平均、中位、90% 分位券數"""
    out = np.zeros(n)
    for a in range(0, n, 1000):
        hit = rng.random((1000, m)) < 1 - (1 - c[i]) ** 10
        soul = np.cumsum(rng.binomial(5, s[i], (1000, m)), axis=1) >= 30
        out[a:a + 1000] = (np.argmax(hit | soul, axis=1) + 1) * price
    return out.mean(), np.median(out), np.quantile(out, .9)
for k, price in ((3, 10), (4, 30)):
    c, s = pool(O[k]); tot = 0
    print(O[k]["title"], price, "券／包")
    for i, (cid, (n, z)) in enumerate(W.items()):
        e = 10 * c[i] + 5 * s[i] / 30; tot += e * z
        a = cost_first(c, s, price, i)
        print(f"  {n}: 每包整卡機率 {1-(1-c[i])**10:.2%}、期望 {e:.4f} 份；每份 {price/e:.0f} 券、自選 {z}；只追第一張 平均{a[0]:.0f} 中位{a[1]:.0f} 九成{a[2]:.0f}")
    print(f"  四張任一整卡 {1-(1-sum(c))**10:.1%}；四張全都還要、每份都當自選價，一包值 {tot:.2f} 券（成本 {price}）")
