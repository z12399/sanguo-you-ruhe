"""規劃關數改了以後，把 free.jsonl 裡每支隊的勝率照新的兩關重量一次（只改勝率那一欄）。"""
import collections, json, time
import rogsim as R, polish, plan
F=R.WORK/'free.jsonl'; t0=time.time(); L=[json.loads(x) for x in open(F,encoding='utf-8')]; by=collections.defaultdict(list)
for i,x in enumerate(L): by[x[0]].append(i)
out=[]
for l,I in by.items():
    z=polish.rate([(tuple(map(tuple,L[i][2])),L[i][3]) for i in I],l,240,91)
    old=max(L[i][1] for i in I)
    for i,(p,*_) in zip(I,z): L[i][1]=round(p,3)
    out.append((max(L[i][1] for i in I),old,plan.name(l)))
q=F.with_suffix('.tmp'); q.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in L),encoding='utf-8'); q.replace(F)
print('%d 支、%d 組，%.0f 秒；每組最好（舊關數→新關數）：'%(len(L),len(by),time.time()-t0),' '.join('%s %.0f→%.0f'%(n,100*o,100*p) for p,o,n in sorted(out)))
