_s=open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read();exec(_s.split("if __name__=='__main__':\n  print")[0])
e,F,X,K,_=RULE[t]
bon=[i for i in a if (int(CB[k(i)['id']].get('shili')) in F)or((1 if CB[k(i)['id']].get('Female')=='1' else 2) in X)or(k(i)['id'] in K)]
for sd in map(int,ARG[3:]):
    sn,_=trace(t,a,sd,w['sid'],w['gate']);fs={}
    for x in sn:
        P=x['players']['down']
        for c in P['field']+P['grave']: fs.setdefault(c['card_id'],x['turn_internal']/2)
    print(t,sd,'加成',[full(i) for i in bon],'首見',{full(i):fs.get(k(i)['id'],'沒上場') for i in a},flush=True)
