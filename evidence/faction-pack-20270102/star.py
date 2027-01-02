"""star.py 種子 場數 tag 場景…：現用隊裡每張未滿星的卡，逐級升到 5★，同種子比平均傷害"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tq.py',encoding='utf8').read().split("\ndef main_():")[0])
def up(i,s):
    j=93000000+i%1000000*10+s+(1000000 if i>=400 else 0)*3
    while j in cards and cards[j]['card']['stars']!=s: j+=7
    cards[j]=dict(cards[i],card=dict(k(i),stars=s));return j
import statistics as st
sd,n,tag=int(ARG[0]),int(ARG[1]),ARG[2];OUT={}
for t in ARG[3:]:
    t0=time.time()
    try:
        a,s,g=site(t);L=[(a,s,g)];N=['現用']
        for q,i in enumerate(a):
            mx=int(CB[k(i)['id']].get('maxstar') or 5)
            for z in range(k(i)['stars']+1,mx+1): y=a[:];y[q]=up(i,z);L.append((y,s,g));N.append(f"{s2t(nmi(i))} {k(i)['stars']}→{z}★")
        V=sim(f'{tag}{t}',t,[x[0] for x in L],n,sd+int(t)*10000,s,g)
        b=V[0];m=mult(t,a);print(f"## {t} {' '.join(full(i) for i in a)} 積分 {st.mean(b)*m/100:.0f} n={n} {time.time()-t0:.0f}秒",flush=True)
        for nn,v in zip(N[1:],V[1:]):
            d=[x-y for x,y in zip(v,b)];print(f"   {nn}: {100*(st.mean(v)/st.mean(b)-1):+.1f} ±{196*st.pstdev(d)/len(d)**.5/st.mean(b):.1f}%  (+{st.mean(d)*m/100:.0f} 分/場)",flush=True)
        OUT[t]=dict(m=m,names=N,base=[full(i) for i in a],mean=[st.mean(v) for v in V],v=V)
        json.dump(OUT,open(OUT31+f'star-{tag}.json','w',encoding='utf8'),ensure_ascii=False)
    except Exception as e: import traceback;traceback.print_exc();print('失敗',t,flush=True)
