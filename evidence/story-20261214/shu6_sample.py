"""蜀 N + 外援抽樣（2026-12-17）：從持有蜀卡池取 NEED 張，其餘從群雄核心池補到 8 張（也試 7 張），統率≤166。
先 16 場篩（排序：勝率，再敵剩少），前 15 名＋Codex 隊各 128 場。用法：python shu6_sample.py STORY DIFF NEED N 'CODEX_TOKENS'"""
import random, subprocess, sys
st, d, need, N, codex = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
shu = 'card258 card32 card39 card48 card69 card72 card98 card115 card143 card152 card155 card160 card223 card227 card1 card4 card11 card22 card25 card26 card38 card41 card44 card49 card50 card67 card68 card140 card149 card167 card175:i2206'.split()
ext = 'card145 card82 card150:i2208 card90:i2208 card210 card206:s3 card220:i2201 card187'.split()
r = random.Random(int(st) * 10 + int(d) + 7); seen = set(); args = ['X0=' + codex]
while len(args) < N:
    k = r.choice([8, 8, 7]); a = r.sample(shu, need) + r.sample(ext, k - need); r.shuffle(a)
    key = tuple(sorted(a))
    if key in seen: continue
    seen.add(key); args.append('R%d=' % len(args) + ','.join(a))
D = 'evidence/story-20261214/'
def go(tag, args, ns):
    p = subprocess.run(['python', D + 'mks.py', D + tag + '.json', st, d, str(ns), '8'] + args, capture_output=True, text=True, encoding='utf-8')
    print(p.stdout.strip().splitlines()[-1])
    out = subprocess.run(['sh', D + 'runs.sh', tag], capture_output=True, text=True, encoding='utf-8').stdout
    rows = [l for l in out.splitlines() if '%' in l]
    rows.sort(key=lambda l: (-float(l.split('%')[0]), float(l.split('敵剩均')[1].split()[0])))
    return rows
rows = go('s6a%s_%s' % (st, d), args, 16)
print('\n'.join(rows[:15]))
top = [l.split()[-2] for l in rows[:15]]
A = {a.split('=')[0]: a for a in args}
rows2 = go('s6b%s_%s' % (st, d), [A[t] for t in top] + ([] if 'X0' in top else [A['X0']]), 128)
print('== 128 場'); print('\n'.join(rows2))
for t in [l.split()[-2] for l in rows2[:3]]: print(A[t])
