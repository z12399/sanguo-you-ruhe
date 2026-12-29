"""滿星魔*孟獲最後複驗：每組敵陣用 ladm 選出的隊；ladm 沒涵蓋的敵陣從各組最好的隊裡挑（1_373 種子），再用全新種子 1_391_000_000 跑各關，換算穩定到達關。ladmf.py 選項…"""
from ladm import *
from hclimb import mk,climb as hc
from collections import Counter
FL=(150,300,500,800,1200,1499,1600,1999,2199);N=int(os.environ.get('NC','200'));Z={}
if __name__=='__main__':
    for name in sys.argv[1:]:
        L={g:[tuple([tuple(x[1]),x[2],x[3]]) for x in v] for g,v in json.load(open(P+f'ladm-{name}.json',encoding='utf-8')).items()}
        top=[t for t,_ in Counter(v[0] for v in L.values()).most_common(6)]
        need=[g for g in dict.fromkeys(g for f in FL for g in gs(f)) if g not in L]
        pick={g:v[0] for g,v in L.items()}
        if need:
            J=[(*t,int(g),x) for g in need for t in top for x in (300,800)];R=iter(sim(J,30,1_373_000_000))
            for g in need: r=[(sum(next(R) for _ in (300,800)),i) for i,_ in enumerate(top)];pick[g]=top[max(r)[1]]
        J=[(*pick[g],int(g),f) for f in FL for g in gs(f)];R=iter(sim(J,N,1_391_000_000));D={str(f):{g:next(R) for g in gs(f)} for f in FL}
        q=mk(D);s=127;h=[]
        for w in range(12): a=hc(q,s,n=300);h.append(a[0]);s=int(a[0]*.8)
        print(name,{f:(round(sum(v.values())/len(v),1),min(v.values())) for f,v in D.items()},'第1週',hc(q,127),'逐週',h,'穩定',hc(q,s),flush=True)
        Z[name]={'隊':pick,'D':D,'逐週':h,'穩定':hc(q,s)};json.dump(Z,open(P+'ladmf.json','w',encoding='utf-8'),ensure_ascii=False)
    print('魔複驗完成')
