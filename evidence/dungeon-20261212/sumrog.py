import json,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1]+'/phone-results.jsonl',encoding='utf-8') if l.startswith('{')]
g=collections.defaultdict(list)
for r in rows: g[r['label'].rsplit('/',1)[0]].append(r)
out=[]
for k,v in g.items():
    ok=[r for r in v if 'error' not in r]
    w=sum(r['down_win'] for r in ok); n=len(ok)
    rd=sorted(r['ui_round'] for r in ok)
    wu=sum(r['wall_up'] for r in ok)/max(n,1)
    out.append((w/max(n,1),k,n,w,rd[len(rd)//2] if rd else None,wu,len(v)-n))
for p,k,n,w,mr,wu,err in sorted(out,reverse=True)[:int(sys.argv[2]) if len(sys.argv)>2 else 999]:
    print(f'{p*100:5.1f}% {w:4d}/{n:<4d} 中位回合{mr} 敵牆均{wu:7.0f} 錯{err} {k}')
