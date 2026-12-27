"""第150關後新增的 308～317：從現用隊挑隊＋兵法。60場→換兵法→300場新種子（150/165關）。"""
from r26 import *
import time
S=json.load(open('evidence/smash-retest-20261226/site-teams.json',encoding='utf-8'))
def find(c):
    k=[k for k,x in M.CARDS.items() if x['tw']==c['name'] and x['ins_tw']==c['ins']];assert k,c
    return max(k,key=lambda k:(M.CARDS[k]['card']['stars'],M.CARDS[k]['card']['level']))
TE=[]
for t in S['teams']:
    if int(t['id'])<112: continue
    x=([find(c) for c in t['team']],t['sid'],t['gate'])
    if x not in TE: TE.append(x)
print(len(TE),'隊',flush=True)
def B(J,n,sd):
    R=[]
    for a in range(0,len(J),60):
        for z in range(4):
            try: R+=M.batch(J[a:a+60],n,sd);break
            except (subprocess.CalledProcessError,AssertionError) as e:
                if z==3: raise
                print('重試',flush=True);time.sleep(5)
    return [x[0]/n*100 for x in R]
out={}
if __name__=='__main__':
  for g in [int(x) for x in sys.argv[1].split(',')]:
      t0=time.time();bat();F=150;sd=1_600_000_000+g*100_000
      J=[(t,s,w,g,F) for t,s,w in TE];r=B(J,60,sd);o=sorted(range(len(J)),key=lambda i:-r[i])
      T=[]
      for i in o:
          if J[i][0] not in T: T.append(J[i][0])
      J2=[(t,s,w,g,F) for t in T[:5] for s,w in ((8,5),(8,3),(5,3),(5,5),(3,3),(3,5),(1,3),(1,5),(4,3))]
      r2=B(J2,60,sd+1000);C=sorted([*zip(r,J),*zip(r2,J2)],key=lambda x:-x[0]);P=[]
      for _,j in C:
          if j not in P: P.append(j)
      P=P[:4];K=[(*j[:4],f) for j in P for f in (150,165)];q=B(K,300,sd+50_000)
      v=sorted([(round(q[2*i],1),round(q[2*i+1],1),P[i][1],P[i][2],[lab(k) for k in P[i][0]]) for i in range(len(P))],reverse=True)
      out[g]=v;json.dump(out,open(f'outputs/phone-native/diag79/s5-{sys.argv[1][:3]}.json','w',encoding='utf-8'),ensure_ascii=False)
      print('==',g,round(time.time()-t0),'秒')
      for x in v: print('  ',*x[:4],'、'.join(x[4]),flush=True)
