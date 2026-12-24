import json,sys,glob,statistics as S
for f in sys.argv[1:]:
    D=json.load(open(f,encoding='utf8'));o={}
    for g,a,c,p,r in D: o.setdefault((g,c,p),{})[a]=r
    base={k[0]:v['原隊'] for k,v in o.items() if '原隊' in v};q={k:v for k,v in o.items() if '原隊' not in v}
    names=sorted({a for v in q.values() for a in v})
    print('##',f,len(q),'種擺法'); print('  平均勝率',' '.join(f'{a}{S.mean(v[a] for v in q.values()):.1f}' for a in sorted(names,key=lambda a:-S.mean(v[a] for v in q.values()))),'｜同組原隊',round(S.mean(base[k[0]] for k in q),1))
    best={a:{} for a in names}
    for (g,c,p),v in q.items():
        for a,r in v.items(): best[a][g]=max(best[a].get(g,0),r)
    print('  每組取最好擺法',' '.join(f'{a}{S.mean(best[a].values()):.1f}' for a in sorted(names,key=lambda a:-S.mean(best[a].values()))),'｜原隊',round(S.mean(base[g] for g in best[names[0]]),1),f'{len(best[names[0]])}組')
    d=[(v['幻化']-v['無'],k,v['幻化'],v['無'],base[k[0]]) for k,v in q.items()];print('  幻化比無多最多',[(k[0],f'{k[1]}→{k[2]}',f'幻{a:.0f} 無{b:.0f} 原{c:.0f}') for x,k,a,b,c in sorted(d,reverse=True)[:6]])
