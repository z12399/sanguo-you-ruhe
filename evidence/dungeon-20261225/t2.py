import json, rogsim as R
S='C:/Users/DefaultUser/AppData/Local/Temp/claude/s/098821706557/scratchpad/'
C={x['instance']:x for x in json.load(open(S+'roster.json',encoding='utf-8'))['cards']}
T={}
for g,v in json.load(open(S+'matchup.json')).items():
    for c in v['curves']:
        d=tuple((C[k]['card']['id'],R.STAR[C[k]['card']['id']],C[k]['card']['inscription']) for k in c['team'])
        T.setdefault(d,[]).append(g)
W=json.load(open(S+'weak.json'))
teams=list(T)
print(len(teams),'隊')
SID=[1,8,3,5,16,7]
for st in (70,100):
    ids=R.level_ids(st); 
    J=[(d,s,0,st,l) for d in teams for s in SID for l in ids]
    res=R.run(J,16,quiet=False); k=0; rows=[]
    for d in teams:
        for s in SID:
            x=res[k:k+len(ids)]; k+=len(ids)
            rows.append((100*sum(o['win'] for o in x)/sum(o['n'] for o in x),s,d,[round(100*o['win']/o['n']) for o in x]))
    rows.sort(key=lambda r:-r[0])
    print('關',st,'統率上限',R.cap(st),ids)
    for r in rows[:14]: print('%.1f 兵法%d 統%d %s %s'%(r[0],r[1],R.cost(r[2]),R.show(r[2]),r[3]))
