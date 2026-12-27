"""不花資源：弱組用現有卡再搜尋（從現用隊出發，換一張／移一張／換兩張，篩選後新種子複驗才接受）。"""
from up import *
import random
rnd=random.Random(20261228)
CC=[k for k,x in CARDS.items() if int(x['card']['stars'])>=3 or x['tw'] in ('沙摩柯','呂布','龐德','諸葛果','南華老仙','南華') ]
CC=[k for k in CC if not (x:=CARDS[k])['tw'] in ('馬騰',) and (int(x['card']['level'])>=50 or x['ins_tw'].startswith('重生'))]
WG=[g for g in GR if max(v['175'] for v in B[g].values())<80]
FX=165
def nb(t):
    t=list(t);r=rnd.random()
    if r<.2: c=t.pop(rnd.randrange(len(t)));t.insert(rnd.randrange(len(t)+1),c)
    elif r<.75 or len(t)<8: i=rnd.randrange(len(t));c=rnd.choice(CC);t.pop(i) if len(t)==8 or rnd.random()<.7 else 0;t.insert(rnd.choice([0,i,rnd.randrange(len(t)+1)]),c)
    else:
        for _ in (0,1): t.pop(rnd.randrange(len(t)));t.insert(rnd.randrange(len(t)+1),rnd.choice(CC))
    return tuple(t)
if __name__=='__main__':
    print(len(CC),'候選卡',WG,flush=True);cur={g:tops(g,2) for g in WG};sd=980_000_000
    for rd in range(3):
        J=[]
        for g in WG:
            S=set()
            while len(S)<200:
                t,s,w=rnd.choice(cur[g]);q=nb(t)
                if rnd.random()<.15: s,w=rnd.choice([(8,3),(8,4),(8,5),(5,3),(5,5),(3,3),(3,5),(4,5),(11,3)])
                if ok(q): S.add((q,s,w))
            J+=[(*c,int(g),FX) for c in sorted(S)]
        R=sim(J,30,sd+rd*1_000_000);K=[]
        for g in WG:
            z=sorted([(r,j[:3]) for j,r in zip(J,R) if j[3]==int(g)],key=lambda a:-a[0])[:12];K+=[(*c,int(g),FX) for c in cur[g]+[a[1] for a in z]]
        R=sim(K,200,sd+rd*1_000_000+500_000)
        for g in WG:
            z=[(r,j[:3]) for j,r in zip(K,R) if j[3]==int(g)];b=max(z[:2],key=lambda a:a[0]);o=sorted(z,key=lambda a:-a[0]);cur[g]=[a[1] for a in o[:2]]
            print(rd,g,f'{b[0]:.1f}→{o[0][0]:.1f}',o[0][1][1:],'、'.join(map(lab,o[0][1][0])),flush=True)
        json.dump(cur,open('outputs/phone-native/inv/hc.json','w',encoding='utf-8'))
