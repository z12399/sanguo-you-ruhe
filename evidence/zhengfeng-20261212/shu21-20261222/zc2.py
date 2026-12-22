import sys,pickle,time;sys.path.insert(0,'evidence/zhengfeng-20261212')
from chain_mc import *
sys.stdout.reconfigure(encoding='utf-8')
R='蜀国路线';c=lambda *a:[f'card{i}' for i in a]
CORE={62,25,157,27,75,26};T,L,P,D,N,H,B=146,192,214,209,211,82,39
def compare(tag,stage,arms,states,n,base):
  cs=[(c(*v),base+i,states[i]) for v in arms.values() for i in range(n)]
  t=time.time();res=run(tag,R,stage,cs);out={}
  for j,(k,v) in enumerate(arms.items()):
    r=res[j*n:j*n+n];w,cl,cc,d=score(r,CORE);out[k]=(r,cl,cc)
    f=next(iter(out.values()));x=pci([a-b for a,b in zip(cl,f[1])]);y=pci([a-b for a,b in zip(cc,f[2])])
    p,q=sum(cl)/n,sum(cc)/n
    print(f'{stage} {k}: 勝{w*100:.1f} | 全員無陣亡{p*100:.1f}±{ci(p,n):.1f} (差{x[0]:+.1f}±{x[1]:.1f}) | 主隊無陣亡{q*100:.1f}±{ci(q,n):.1f} (差{y[0]:+.1f}±{y[1]:.1f}) | 回合{sum(z["final_turn"] for z in r)/n/2:.1f} | 陣亡{d}',flush=True)
  print('秒',round(time.time()-t),flush=True);return out
if __name__=='__main__':
  setup();ok=pickle.load(open('outputs/smash/zc-after20.pkl','rb'));st=resample(ok,1024,1)
  o=compare('m21',21,{'原隊':(T,L,P,D,N,H),'鮑第4':(T,L,P,B,D,N,H)},st,1024,71000)
  pickle.dump((o,st),open('outputs/smash/zc-21.pkl','wb'))
  compare('k21',21,{'原隊':(T,L,P,D,N,H),'鮑第4':(T,L,P,B,D,N,H),'華佗移第4':(T,L,P,H,D,N),'貂蟬最後':(T,L,P,N,H,D),'鮑第3':(T,L,B,P,D,N,H),'鮑第5':(T,L,P,D,B,N,H),'鮑最後':(T,L,P,D,N,H,B),'鮑第4貂蟬最後':(T,L,P,B,N,H,D),'鮑第4華佗第5':(T,L,P,B,H,D,N)},st,256,73000)
