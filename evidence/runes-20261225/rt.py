"""闖天關：童淵固定帶一種符文，跨他在隊的所有敵陣。rt.py 場數 層 標籤 符文…"""
from rs import *
if __name__=='__main__':
    n=int(sys.argv[1]);f=int(sys.argv[2]);tag=sys.argv[3];RN=sys.argv[4:];T=teams();R2={v:r for r,v in TW.items()};J=[];L=[]
    for g in sorted(T):
        t,s,w=T[g];q=next((i for i,z in enumerate(t) if M.CARDS[z]['tw']=='童淵'),None)
        if q is None: continue
        for r in ['無']+RN:
            a=t if r=='無' else t[:q]+[rk(t[q],R2[r])]+t[q+1:]
            if r!='無': assert fits(M.CARDS[t[q]]['card'],R2[r]),r
            J.append((a,s,w,int(g),f));L.append((g,r))
    R=batch(J,n,2_600_000_000,'hh-rt'+tag);d={}
    for (g,r),x in zip(L,R): d.setdefault(r,{})[g]=x
    json.dump(d,open(f'E:/sanguo-you-ruhe/outputs/claude-hh1224/rune/t{tag}.json','w',encoding='utf8'),ensure_ascii=False)
    print('##',f,'層',n,'場，組：',' '.join(d['無']))
    for r,x in d.items(): print(f'{r}｜平均 {sum(x.values())/len(x):.1f}｜',' '.join(f'{v:.0f}' for v in x.values()),flush=True)
