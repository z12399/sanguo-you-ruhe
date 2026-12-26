"""變強的卡（左慈5★、王平5★、沙摩柯70、陳武城主65）換進不穩的隊；另讓所有現用隊與第二選擇交叉。
篩選60場→複選200場→換兵法→全新種子複驗500場。分組執行：s2.py 組號,組號"""
from r26 import *
import time
A=json.load(open('outputs/phone-native/diag79/s1.json'));N2T={}
def find(tw,ins): 
    c=[k for k,x in M.CARDS.items() if x['tw']==tw and x['ins_tw']==ins];assert len(c)>=1,(tw,ins);return max(c,key=lambda k:(M.CARDS[k]['card']['stars'],M.CARDS[k]['card']['level']))
POOL=[find('左慈','幻化!'),find('王平','補刀'),find('沙摩柯','冥陣'),find('陳武','城主')]
def ok(t):
    d=[M.CARDS[k]['card']['id'] for k in t];return len(set(d))==len(d)<=8 and cost(t)<=166
TE=[]
for g,v in A.items():
    x=(v['team'],v['sid'],v['gate'])
    if v['team'] not in [y[0] for y in TE]: TE.append(x)
def run(J,n,seed,keep,show=3):
    u=[]
    for j in J:
        if j not in u: u.append(j)
    R=[]
    for a in range(0,len(u),120): R+=M.batch([(*j,G_,F_) for j in u[a:a+120]],n,seed)
    o=sorted(range(len(u)),key=lambda i:-R[i][0])
    for i in o[:show]: print('  ',round(R[i][0]/n*100,1),u[i][1],u[i][2],'、'.join(lab(k) for k in u[i][0]),flush=True)
    return [u[i] for i in o[:keep]]
if __name__=='__main__':
    for g in sys.argv[1].split(','):
        t0=time.time();v=A[g];G_=int(g);F_=150 if v['new'][4]>=93 else 120;b=(v['team'],v['sid'],v['gate']);t,s,w=b;sd=1_400_000_000+G_*100_000
        print('==',g,'關',F_,'現用',v['new'],'電量',bat(),flush=True)
        J=[b]+[(q,x,y) for q,_,_ in TE for x,y in {(s,w),(8,5),(5,3)}]
        for c in POOL:
            if c in t: continue
            for i in range(len(t)): J.append((t[:i]+[c]+t[i+1:],s,w))
            for i in range(len(t)):
                r=t[:i]+t[i+1:]
                for k in (0,1,4,len(r)): J.append((r[:k]+[c]+r[k:],s,w))
        for i in range(len(t)-1): J.append((t[:i]+[t[i+1],t[i]]+t[i+2:],s,w))
        c1=run([j for j in J if ok(j[0])],60,sd,8,0)
        c2=run(c1+[b],200,sd+1000,3,0)
        c3=run([(q,x,y) for q,_,_ in c2[:2] for x in M.SIDS for y in(3,4,5)]+c2,80,sd+2000,6,0)
        c4=run(c3+c2+[b],300,sd+3000,3)
        P=[b]+[x for x in c4 if x!=b][:2];FL=[80,90,100,110,120,130,140,150]
        R=M.batch([(*p,G_,f) for p in P for f in FL],400,sd+50_000);o=[]
        for i,p in enumerate(P):
            q=[round(R[i*8+k][0]/4,1) for k in range(8)];o.append((p,q));print('驗證','現用' if i==0 else '新',p[1],p[2],q,'、'.join(lab(k) for k in p[0]),flush=True)
        json.dump(o,open(f'outputs/phone-native/diag79/s2-{g}.json','w'));print(round(time.time()-t0),'秒',flush=True)
