"""候選卡換進爭鋒群雄沙摩柯隊：每格×每位置。參數：卡,星,級,銘文"""
from zf import *
SID=11  # 淨化
PS=(2,4,5,6,7)
SH=[('蜀',32),('蜀',34),('蜀',35),('蜀',36),('吴',30)]
if __name__=='__main__':
    B=[key('童淵','貪狼'),key('呂布'),key('龐德'),key('貂蟬','神速'),key('沙摩柯'),key('南華','豪氣'),key('華佗','冥陣')]
    for spec in sys.argv[1:]:
        n,s,l,i=spec.split(',');k=mk(n,int(s),int(l),i);t0=[x for x in B if M.CARDS[x]['card']['id']!=ID[n]];J=[];L=[]
        for lv in SH:
            if n in('諸葛亮','法正') and lv[0]!='蜀': continue
            J.append((B,SID,3,lv));L.append((lv,'原隊',0))
            for a in range(len(t0)+1):
                b=t0[:a]+t0[a+1:]
                for p in [x-1 for x in PS if x<=len(b)+1]:
                    q=b[:p]+[k]+b[p:]
                    if ok(q) and (a<len(t0) or len(t0)<7 or cost(q)<=166): J.append((q,SID,3,lv));L.append((lv,'加入' if a==len(t0) else '換'+M.CARDS[t0[a]]['tw'],p+1))
        R=bz(J,64,900_000,'hhzf%d'%os.getpid());o={}
        for x,j,r in zip(L,J,R): o.setdefault(x[0],[]).append((r[0],r[1],x[1],x[2],j))
        print('##',spec)
        for g,v in o.items():
            z=sorted(v[1:],key=lambda x:-x[0]);b2=lambda p:round(max([x[0] for x in z if x[3]==p],default=-1))
            print(g,LV[g]['name'],'原',round(v[0][0]),'(勝',round(v[0][1]),')｜',' '.join(f'{round(a)}({c}→{p})' for a,_,c,p,_ in z[:5]),'｜各位置最好',[b2(p) for p in range(1,9)],flush=True)
        json.dump({str(g):v for g,v in o.items()},open(f'z1-{spec}.json','w'),ensure_ascii=False)
