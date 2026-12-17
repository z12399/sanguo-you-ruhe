"""鄰域搜尋（2026-12-17）：從起點隊伍出發，換一張（蜀池或群雄核心池）、刪一張或互換位置，產生鄰居；
32 場篩，前 12 名 128 場。用法：python nbr_search.py STORY DIFF TAG N 'start1' 'start2' ..."""
import random, subprocess, sys
st, d, tag, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); starts = sys.argv[5:]
pool = ('card258 card32 card39 card48 card69 card72 card98 card115 card143 card152 card155 card160 card223 card227 card1 card4 card11 card22 card25 card26 card38 card41 card44 card49 card50 card67 card68 card140 card149 card167 card175:i2206 '
        'card145 card82 card150:i2208 card90:i2208 card210 card206:s3 card220:i2201 card187').split()
r = random.Random(hash(tag) % 10**6); seen = set(); args = []
for i, s in enumerate(starts): args.append('S%d=%s' % (i, s)); seen.add(s)
while len(args) < N:
    a = r.choice(starts).split(',')
    for _ in range(r.choice([1, 1, 2])):
        t = r.random()
        if t < .25: i, j = r.sample(range(len(a)), 2); a[i], a[j] = a[j], a[i]
        elif t < .35 and len(a) > 6: a.pop(r.randrange(len(a)))
        else:
            c = r.choice(pool)
            if c in a: continue
            if len(a) < 8 and r.random() < .3: a.insert(r.randrange(len(a) + 1), c)
            else: a[r.randrange(len(a))] = c
    s = ','.join(a)
    if s in seen: continue
    seen.add(s); args.append('N%d=%s' % (len(args), s))
D = 'evidence/story-20261214/'
def go(t, args, ns):
    p = subprocess.run(['python', D + 'mks.py', D + t + '.json', st, d, str(ns), '8'] + args, capture_output=True, text=True, encoding='utf-8')
    print(p.stdout.strip().splitlines()[-1])
    out = subprocess.run(['sh', D + 'runs.sh', t], capture_output=True, text=True, encoding='utf-8').stdout
    rows = [l for l in out.splitlines() if '%' in l]
    rows.sort(key=lambda l: (-float(l.split('%')[0]), float(l.split('敵剩均')[1].split()[0])))
    return rows
rows = go(tag + 'a', args, 32); print('\n'.join(rows[:12]))
A = {a.split('=')[0]: a for a in args}
top = [l.split()[-2] for l in rows[:12]]
rows2 = go(tag + 'b', [A[t] for t in top], 128); print('== 128'); print('\n'.join(rows2))
for t in [l.split()[-2] for l in rows2[:3]]: print(A[t])
