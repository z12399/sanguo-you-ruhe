"""基準：第150關後26組（＋112～115）各留前5個配置與勝率曲線。"""
from eng import *
import re
GR=[*range(112,116),*range(200,208),*range(300,318)]
def pool():
    P=[]
    def add(t,s,w):
        x=(tuple(t),s,w)
        if ok(t) and x not in P: P.append(x)
    for t in json.load(open('evidence/smash-retest-20261226/site-teams.json',encoding='utf-8'))['teams']:
        if t['kind']!='低關' and int(t['id'])>=112: add([find(c['name'],c['ins']) for c in t['team']],t['sid'],t['gate'])
    al={'于吉豪':('于吉','豪氣'),'于吉重':('于吉','重生5'),'鞠義衛':('鞠義','衛道'),'鞠義魂':('鞠義','還魂')}
    lb={}
    for k,x in CARDS.items(): lb.setdefault(f"{x['tw']}|{x['card']['stars']}|{x['ins_tw'].strip('!')}",k)
    def L(z):
        m=re.match(r'(.+?) (\d)★(\d+)（(.+?)）',z);return find(m[1],m[4],int(m[2]))
    import glob
    for f in sorted(glob.glob('evidence/smash-20261227/sim/s*.json')):
        d=json.load(open(f,encoding='utf-8'))
        for v in d.values():
            for y in v[:2]: add([L(z) for z in y[4]],y[2],y[3])
    return P
if __name__=='__main__':
    P=pool();print(len(P),'配置',flush=True);t0=time.time()
    J=[(*p,g,165) for g in GR for p in P];R=sim(J,40,910_000_000);N=len(P);C={}
    print('初篩',round(time.time()-t0),bat(),flush=True)
    J=[];
    for a,g in enumerate(GR):
        r=R[a*N:a*N+N];o=sorted(range(N),key=lambda i:-r[i]);T=[]
        for i in o:
            if P[i][0] not in T: T.append(P[i][0])
        C[g]=[(r[i],P[i]) for i in o[:6]]
        for t in T[:6]:
            for s,w in ((8,5),(8,3),(5,5),(5,3),(3,5),(3,3),(1,3),(4,5),(4,3),(11,3)):
                if (t,s,w) not in [c[1] for c in C[g]]: J.append((t,s,w,g,165))
    R=sim(J,40,911_000_000)
    for j,r in zip(J,R): C[j[3]].append((r,j[:3]))
    print('兵法',round(time.time()-t0),bat(),flush=True)
    J=[];FL=[130,145,160,175,190,205]
    for g in GR:
        z=sorted(C[g],key=lambda x:-x[0]);z=[c[1] for c in z][:6]
        J+=[(*c,g,f) for c in z for f in (FL if g>=200 else FL[:2])]
    R=sim(J,150,912_000_000);B={}
    for j,r in zip(J,R): B.setdefault(str(j[3]),{}).setdefault(json.dumps([list(j[0]),j[1],j[2]]),{})[j[4]]=round(r,1)
    json.dump(B,open('outputs/phone-native/inv/base.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    for g,v in B.items():
        k=max(v,key=lambda k:sum(v[k].values()));q=json.loads(k);print(g,[max(x[f] for x in v.values()) for f in v[k]],q[1:], '、'.join(lab(c) for c in q[0]),flush=True)
    print('完成',round(time.time()-t0),bat())
