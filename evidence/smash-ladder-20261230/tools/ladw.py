"""不花金券的新隊能不能換上網站：ladf 兩次選出的基準隊 vs 網站現用隊，第150/160/170/180關各500場，全新種子 1_393_000_000。"""
from lad import *
FW=(150,160,170,180)
if __name__=='__main__':
    A={k:json.load(open(P+f,encoding='utf-8')) for k,f in (('一','ladf.json'),('二','ladf2.json'))}
    key=lambda v:(tuple(v['j'][0]),v['j'][1],v['j'][2]);now={g:key(v) for g,v in A['二']['網站現用'].items()}
    cand={g:[now[g],*dict.fromkeys(key(A[k]['基準'][g]) for k in A if key(A[k]['基準'][g])!=now[g])] for g in now}
    J=[(*c,int(g),x) for g in cand for c in cand[g] for x in FW];R=iter(sim(J,500,1_393_000_000));O={}
    for g in cand:
        O[g]=[{'j':list(c),'v':[next(R) for _ in FW]} for c in cand[g]];b=O[g][0]['v']
        for x in O[g][1:]:
            d=[round(p-q,1) for p,q in zip(x['v'],b)];m=sum(d)/4;print(g,b,'→',x['v'],d,f'平均 {m:+.1f}','★換' if m>=3 and min(d)>=-2 else '',flush=True)
    json.dump(O,open(P+'ladw.json','w',encoding='utf-8'),ensure_ascii=False);print('網站檢查完成')
