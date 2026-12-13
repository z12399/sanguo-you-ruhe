import json,sys,collections
g=collections.defaultdict(list)
for l in open(sys.argv[1]+'/phone-results.jsonl',encoding='utf-8'):
    if l.startswith('{'):
        r=json.loads(l)
        if 'error' not in r: g[r['label'].rsplit('/',1)[0]].append(r)
for k,v in sorted(g.items(),key=lambda kv:-sum(r['down_win'] and r['cond'] for r in kv[1])/len(kv[1])):
    w=sum(r['down_win'] and r['cond'] for r in v); n=len(v)
    print(f"{100*w/n:5.1f}% {w:3d}/{n}  敵剩均 {sum(sum(r['up_dhf']) for r in v)/n:4.1f}  我城破 {sum(r['wall_down']<=0 for r in v):3d}  超時 {sum(r['time_over'] for r in v):3d}  {k}")
