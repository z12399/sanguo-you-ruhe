"""網站第150關後用隊：每組基準前3個配置，全新種子每格500場；選隊用前250場以外的獨立種子避免挑到運氣。"""
from up import *
FF=(150,160,170,180)
if __name__=='__main__':
    J=[(*c,int(g),f) for g in GR for c in tops(g,3) for f in FF];R=sim(J,150,930_000_000);pick=[]
    for a,g in enumerate(GR):
        c=tops(g,3);v=[sum(R[(a*3+i)*4:(a*3+i)*4+4]) for i in range(3)];pick.append(c[v.index(max(v))])
    J=[(*c,int(g),f) for g,c in zip(GR,pick) for f in FF];R=sim(J,500,931_000_000);o=[]
    for a,(g,c) in enumerate(zip(GR,pick)):
        o.append({'id':g,'sid':c[1],'gate':c[2],'rates':[round(x,1) for x in R[a*4:a*4+4]],
                  'team':[{'name':get(k)['tw'],'star':get(k)['card']['stars'],'level':get(k)['card']['level'],'ins':get(k)['ins_tw']} for k in c[0]]})
        print(g,o[-1]['rates'],c[1:],'、'.join(map(lab,c[0])),flush=True)
    os.makedirs('evidence/smash-invest-20261228',exist_ok=True)
    json.dump({'roster':'2026-12-26（沙摩柯 Lv77）','samples':500,'floors':list(FF),'teams':o},open('evidence/smash-invest-20261228/high-floors.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
