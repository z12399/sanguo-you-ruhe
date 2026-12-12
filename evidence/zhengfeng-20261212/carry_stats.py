"""彙整 sgrun_zf 結果：每張卡戰後延續值（假設：延續＝min(戰後值, 原始滿值 HPBase／ATBase)；實機：貂蟬 3838→5592→5322→5700，戰中回血可回到滿值但不超過，HP≤0 或狀態 3 視為陣亡）。
用法：python carry_stats.py outputs/phone-native/<匯出目錄>"""
import json, sys, collections
from pathlib import Path
d = Path(sys.argv[1])
meta = {m['index']: m for m in map(json.loads, open(d / 'meta.jsonl', encoding='utf-8'))}
rows = [json.loads(l) for l in open(d / 'phone-results.jsonl', encoding='utf-8') if l.startswith('{')]
dead = collections.Counter(); hp = collections.defaultdict(list); atk = collections.defaultdict(list); wins = 0; clean = 0
for r in rows:
    m = meta[r['index']]; start = {c[0]: c for c in m['down_start']}
    wins += r['down_win']; anydead = False
    for cid, cur, mx, hb, at, ab, st, fr in r['cards']:
        s = start[cid]
        if cur <= 0 or fr:
            dead[cid] += 1; anydead = True
        else:
            hp[cid].append(min(cur, hb)); atk[cid].append(min(at, ab))
    clean += r['down_win'] and not anydead
n = len(rows)
print(f'場數 {n}  勝 {wins/n:.1%}  勝且無陣亡 {clean/n:.1%}')
for cid, s in ((c[0], c) for c in meta[0]['down_start']):
    h = sorted(hp[cid]); a = sorted(atk[cid])
    med = h[len(h)//2] if h else None
    full = sum(1 for x in h if x >= s[2]) / n
    print(f'卡{cid}: 開戰 {s[1]:.0f}/{s[2]:.0f}  陣亡 {dead[cid]/n:.1%}  滿血 {full:.1%}  存活HP中位 {med}  攻擊<開戰 {sum(1 for x in a if x < s[1])/n:.1%}')
