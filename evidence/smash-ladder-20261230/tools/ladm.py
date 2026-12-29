"""滿星魔*孟獲在第 800～2,199 關：用 12/29 的隊友池和同樣的細修流程重選，再加其他投資看有沒有幫助。ladm.py 選項…"""
from lad import *
import lad
from legal import gs
FM=(1200,1999);o_=find
MO={'魔':{'m':MM},'魔+合道':{'m':MM,'h':HD},'魔+果5':{'m':MM,'g':GO},'魔+全部':{'m':MM,'h':HD,'g':GO,'x':XU,'s':5}}
C=dict(M=MM,吉=YR,慈=左,襲=D,甄=甄,庶=徐,陳=f('陳武','神速'),桃=桃,郃=o_('張郃','神速'),豪=Y5,鮑=鮑,鞠=鞠,城=陳)
A=['M吉慈襲甄庶陳','吉M慈襲甄庶陳','M豪慈襲甄庶陳','庶M吉慈襲甄陳','郃M吉慈襲甄庶','襲M吉慈甄庶陳','桃M吉慈襲甄庶','桃M吉慈鞠甄庶','M桃吉慈襲甄庶','M吉慈襲甄庶桃','庶M豪慈襲甄陳','M吉慈襲甄庶鮑','陳M吉慈襲鞠甄','M吉慈襲鞠甄城']
if __name__=='__main__':
    GS=list(dict.fromkeys(g for x in (1200,1999) for g in gs(x)));print(len(GS),'組',GS,flush=True)
    for name in sys.argv[1:]:
        o=MO[name];t0=time.time();PL=list(dict.fromkeys(pool(o)+[C['郃']]));sd=1_360_000_000
        T=[(tuple(C[a] for a in n),8,w) for n in A for w in (3,4)];T=[x for x in T if ok(x[0])];T=[(q,s,w) for t,s,w in T for q in proj(t,o)]
        a=rate({g:T for g in GS},24,sd,FM);cur={g:[c for _,c in a[g][:4]] for g in GS};print(name,'起點',round(sum(a[g][0][0] for g in GS)/len(GS),1),round(time.time()-t0),'秒',flush=True)
        for r in range(2):
            q=sd+(r+1)*1_000_000;H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:2] for y in near(c,PL)])) for g in GS}
            a=rate(H,8,q,FM);b=rate({g:list(dict.fromkeys([c for _,c in a[g][:20]]+cur[g][:1])) for g in GS},40,q+100_000,FM);c=rate({g:[x for _,x in b[g][:5]] for g in GS},160,q+200_000,FM)
            cur={g:[x for _,x in c[g][:4]] for g in GS};print(name,'輪',r,round(time.time()-t0),'秒',round(sum(c[g][0][0] for g in GS)/len(GS),1),bat(),flush=True)
        json.dump({g:[[v,*x] for v,x in c[g][:4]] for g in GS},open(P+f'ladm-{name}.json','w',encoding='utf-8'),ensure_ascii=False);print(name,'完成',flush=True)
