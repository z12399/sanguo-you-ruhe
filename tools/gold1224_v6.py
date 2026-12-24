# -*- coding: utf-8 -*-
"""V6 超級十連每包各目標的期望份數；1 份＝1 張 1★＝30 魂。機率用 10/23 快取（12/05 實機核對相同）。"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
o = json.load(open("evidence/live-cardshop-offers-20261101.json", encoding="utf-8"))["offers"][2]
c = {e["card_id"]: e["raw_value_f32"] / 100 for e in o["cards"]}
s = {e["card_id"]: e["raw_value_f32"] / 100 for e in o["card_souls"]}
have = {64: ("左慈 4→5★", 12, 1), 157: ("龐德 1→5★", 18, 4), 156: ("辛憲英 3→5★", 6, 2), 75: ("南華 1→5★", 22, 4), 79: ("王平 4→5★", 24, 1),
        69: ("于吉 第二張 3→5★", 16, 2), 70: ("宋朝 第二張 3→5★", 15, 2), 163: ("朱然 1★", 2, 1), 168: ("郝昭 1★", 4, 1), 169: ("凌操 1★", 0, 1),
        182: ("沮授 1★", 0, 1), 25: ("呂布 1→5★", 21, 4), 170: ("沙摩柯 1→5★", 0, 4)}
for i, (n, soul, need) in have.items():
    e = 10 * c.get(i, 0) + 5 * s.get(i, 0) / 30
    d = need - soul / 30
    print(n, "超級包沒有" if not e else f"每包 {e:.4f} 份；還差 {d:.2f} 份 → 約 {d/e:.0f} 包、{d/e*2888/1e4:.1f} 萬元寶（期望，不含累積獎勵）")
