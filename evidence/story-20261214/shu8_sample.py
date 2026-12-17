"""蜀 8 關跨卡組抽樣（2026-12-17）：持有 Lv>1 蜀卡池隨機取 8 張（統率≤166），先 16 場篩，再前 15 名各 128 場。
用法：python shu8_sample.py STORY DIFF N"""
import random, subprocess, sys, json
st, d, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
pool = 'card258 card32 card39 card48 card69 card72 card98 card115 card143 card152 card155 card160 card223 card227 card1 card4 card11 card22 card25 card26 card38 card41 card44 card49 card50 card67 card68 card140 card149 card167 card175:i2206'.split()
codex = 'card152,card41,card160,card175:i2206,card140,card25,card49,card44'
r = random.Random(int(st) * 10 + int(d)); seen = set(); args = ['X0=' + codex]
while len(args) < N:
    a = r.sample(pool, 8); key = tuple(sorted(a))
    if key in seen: continue
    seen.add(key); args.append('R%d=' % len(args) + ','.join(a))
D = 'evidence/story-20261214/'
def go(tag, args, ns):
    p = subprocess.run(['python', D + 'mks.py', D + tag + '.json', st, d, str(ns), '8'] + args, capture_output=True, text=True, encoding='utf-8')
    print(p.stdout.strip().splitlines()[-1])
    out = subprocess.run(['sh', D + 'runs.sh', tag], capture_output=True, text=True, encoding='utf-8').stdout
    rows = [l for l in out.splitlines() if '%' in l]
    rows.sort(key=lambda l: -float(l.split('%')[0]))
    return rows
rows = go('s8a%s_%s' % (st, d), args, 16)
print('\n'.join(rows[:15]))
top = [l.split()[-2] for l in rows[:15]]
A = {a.split('=')[0]: a for a in args}
rows2 = go('s8b%s_%s' % (st, d), [A[t] for t in top if t in A] + ([] if 'X0' in top else [A['X0']]), 128)
print('== 128 場'); print('\n'.join(rows2))
for t in [l.split()[-2] for l in rows2[:3]]: print(A[t])
