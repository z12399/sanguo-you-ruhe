"""lz.py 場景…：左慈各張塞進現用隊每一格 × 兵法（復生3–6、原兵法、鼓舞4、石膚4），找複製魔王有沒有用；週五另放早場贏家"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
import glob
LZ=[i for i in cards if i<400 and t2s(nmi(i))=='左慈']
if __name__=='__main__':
  print('左慈',[full(i) for i in LZ])
  W4=[[x[0] for x in w['team']] for w in json.load(open(OUTD+'sw-1004.json',encoding='utf8'))[:4]]
  for t in ARG:
    b,s,g,l=current(t);T=[b]
    if os.path.exists(OUTD+f'sw-{t}.json'): T.append([x[0] for x in json.load(open(OUTD+f'sw-{t}.json',encoding='utf8'))[0]['team']])
    X=[]
    for a in T:
      for z in LZ:
        r=[i for i in a if t2s(nmi(i))!='左慈'];
        for q in range(len(r)): X.append(r[:q]+[z]+r[q+1:])
        for q in range(len(r)+1): X.append(r[:q]+[z]+r[q:])
    if t=='1014': X+=W4
    L=[(b,s,g)]+[(x,ss,gg) for x in X if ok(t,x) for ss,gg in {(s,g),(8,3),(8,5),(3,4),(5,4)}]
    L=uniq(L);R=rank('z1'+t,t,L,12,250_000_000+int(t)*1000);R=rank('z2'+t,t,uniq([(b,s,g)]+[r[1:4] for r in R[:24]]),128,250_000_100+int(t)*1000)
    c0=next(r[0] for r in R if r[1]==b);print('##',t,len(L),'現用',round(c0),flush=True)
    for r in R[:4]: print(f'  {r[0]:.0f} {100*(r[0]/c0-1):+.1f}% {SN.get(r[2],r[2]) if "SN" in globals() else r[2]}{r[3]}',' '.join(map(full,r[1])),flush=True)
    json.dump([dict(score=r[0],team=[[i,full(i)] for i in r[1]],sid=r[2],gate=r[3]) for r in R[:8]],open(OUTD+f'lz-{t}.json','w',encoding='utf8'),ensure_ascii=False)
