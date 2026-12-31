"""dep.py 場景 種子,… '隊|兵法|起始'：實際上場的加成卡與積分（電腦端逐場追蹤）"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
def isb(t,i):
    e,F,X,K,_=RULE[t];c=CB[k(i)['id']];return (int(c.get('shili')) in F)+((1 if c.get('Female')=='1' else 2) in X)+(k(i)['id'] in K)
if __name__=='__main__':
    t=ARG[0];sds=[int(x) for x in ARG[1].split(',')]
    for L in ARG[2:]:
        line,sn,g=L.split('|');a=T31(line);R=[];nb=[];end=[];cnt={}
        for sd in sds:
            H,S_,last=tr(t,a,sd,SIDN[sn],int(g),None,99,out=lambda *x:None);seen=set()
            for h in H:
                p=h['players']['down']
                for z in ('field','grave'):
                    for c in p[z]: seen.add(c['card_id'])
            b={k(i)['id']:isb(t,i) for i in a if isb(t,i)};n=sum(v for q,v in b.items() if q in seen);tot=sum(x[1] for x in S_.values())
            for q in b: cnt[q]=cnt.get(q,0)+(q in seen)
            nb.append(n);R.append(tot);end.append((last['turn_internal']+1)//2)
        e=RULE[t][0];m=[1.35+e*n/100 for n in nb]
        print(' '.join(full(i) for i in a),sn,g,f'\n   傷 {sum(R)/len(R)/1e4:.0f}萬 上場加成 {"、".join(f"{TG.name(q)}{v}/{len(sds)}" for q,v in cnt.items())} 平均倍率 {sum(m)/len(m):.3f} 積分 {sum(r*q for r,q in zip(R,m))/len(R)/100:.0f} 結束回合 {end}',flush=True)
