"""銘文換上前後：19 種七階＋備用六階＋可洗五階，弱組現用隊每張卡逐一換（同種子），統率超過 166 不算。"""
from up import *
from nc import can,weak
from up2 import S6,S5
S7=dict(zip('妖智 刻死 狂刺 誓仇 巨靈 窮奇 渾沌 饕餮 飛軍 玄甲 男緣 女緣 星祈 檮杌 極武 司命 合道 蝟甲 破軍'.split(),[*range(2276,2290),*range(2300,2305)]))
ALL={**{k+'#':v for k,v in S7.items()},**S6,**S5}
if __name__=='__main__':
    W=weak();J=[];K=[]
    for g in W:
        c=tops(g,1)[0];J.append((*c,int(g),165));K.append((g,None,None))
        for k in c[0]:
            x=get(k)['card']
            for z,i in ALL.items():
                if int(x['inscription'] or 0)==i or not can(int(x['id']),int(x['stars']),i): continue
                q=tuple(var(a,ins=i) if a==k else a for a in c[0])
                if ok(q): J.append((q,*c[1:],int(g),165));K.append((g,k,z))
    print(len(J),'格',flush=True);R=sim(J,40,1_010_000_000);b={};d={}
    for (g,k,z),r in zip(K,R):
        if k is None: b[g]=r
        else: d.setdefault((k,z),{})[g]=r
    o=sorted(((sum(max(0,r-b[g]) for g,r in v.items())/26,k,z,{g:round(r-b[g]) for g,r in v.items()}) for (k,z),v in d.items()),key=lambda a:-a[0])
    json.dump(o,open('outputs/phone-native/inv/sev.json','w',encoding='utf-8'),ensure_ascii=False)
    for t in ('#','!',''):
        L=[x for x in o if (x[2][-1]==t if t else x[2][-1] not in '#!')]
        print('==',t or '五階',flush=True)
        for a,k,z,v in L[:16]: print(f'{lab(k)} 改 {z} +{a:.2f}｜',' '.join(f'{g}{x:+d}' for g,x in sorted(v.items(),key=lambda y:-y[1])[:6]),f'｜共{len(v)}組',flush=True)
