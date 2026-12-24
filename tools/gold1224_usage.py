# -*- coding: utf-8 -*-
"""統計各玩法現用推薦隊用到的「卡＋銘文」，對照 12/23 持卡，找出真的需要多張的卡。唯讀。"""
import json, glob, re, sys, collections as C
sys.stdout.reconfigure(encoding="utf-8")
norm = lambda s: (s or "無").rstrip("!！").replace("銘文", "").replace("無無", "無").strip() or "無"
use = C.defaultdict(lambda: C.defaultdict(set))
def add(n, ins, mode): use[n][norm(ins)].add(mode)
for f in sorted(glob.glob("site/data/targets/*.json")):
    d = json.load(open(f, encoding="utf-8"))
    ls = d["lineups"]; r = [x for x in ls if x.get("recommended")] or ls[:1]
    for l in r:
        for c in l["cards"]: add(c["name"], c.get("inscription"), ("軍團" if d["id"][0] == "g" else "") + d.get("day", "") + d.get("session", ""))
for g in json.load(open("site/data/smash-matchup.json", encoding="utf-8"))["groups"]:
    for c in g["main"]["team"]: add(c["name"], c["ins"], "天關")
for rt in json.load(open("site/data/zhengfeng-plan.json", encoding="utf-8")):
    used = {s["lineup"] for s in rt["stages"]}
    for k in used:
        for s in rt["lineups"].get(k, []):
            p = s.split(" "); add(p[0], p[2] if len(p) > 2 else "無", "爭鋒" + rt["route"][0])
own = C.defaultdict(list)
for c in json.load(open("evidence/roster-20261223/cards.json", encoding="utf-8"))["cards"]:
    own[c["tw"]].append((c["card"]["stars"], c["card"]["level"], norm(c["ins_tw"])))
print("現用隊用到", len(use), "種卡")
for n, m in sorted(use.items(), key=lambda x: (-len(x[1]), -sum(map(len, x[1].values())))):
    o = sorted(own[n], reverse=True)
    print(f"{n}｜用 {len(m)} 種：" + "；".join(f"{i}（{'、'.join(sorted(v))}）" for i, v in m.items()) + "｜持有 " + "、".join(f"{a}★{b}{i}" for a, b, i in o[:7]))
