"""換隊後每週穩定到達關：每組在{現用、第180關新隊、第400關新隊（含／不含文鴦）}中用170/220關各100場選，再用全新種子畫150～320關曲線（300場），套和預算階梯同一個算法。"""
import os;os.environ['MODE']='no'
from core2 import *
if __name__=='__main__':
    Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];K={g:[(tuple(v['j'][0]),*v['j'][1:3])] for g,v in Z.items()}
    for p in glob.glob(P+'core4-*.json')+glob.glob(P+'core6-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g].append((tuple(v['隊'][0]),*v['隊'][1:]))
    for p in glob.glob(P+'core5-400-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g]+=[(tuple(v[m][0]),*v[m][1:]) for m in ('含文鴦隊','不含文鴦隊')]
    for p in glob.glob(P+'core2-core-180-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g].append((tuple(v['隊'][0]),*v['隊'][1:]))
    K={g:list(dict.fromkeys(v)) for g,v in K.items()};L=[(g,c) for g in K for c in K[g]]
    R=sim([(*c,int(g),f) for g,c in L for f in (170,220)],100,1_260_000_000);B={}
    for i,(g,c) in enumerate(L):
        r=R[2*i]+R[2*i+1]
        if g not in B or r>B[g][0]: B[g]=(r,c)
    FC=(150,180,210,250,320);V=iter(sim([(*c,int(g),f) for g in K for c in (K[g][0],B[g][1]) for f in FC],300,1_270_000_000));O={'現用':{},'新':{}}
    for g in K:
        for n,c in (('現用',K[g][0]),('新',B[g][1])): O[n][g]={'j':[*c,int(g),180,45000,60],'v':{str(f):next(V) for f in FC}}
    json.dump(O,open(P+'core10.json','w',encoding='utf-8'),ensure_ascii=False)
    from lclimb import steady,climb
    for n in O: print(n,{f:round(sum(v['v'][str(f)] for v in O[n].values())/26,1) for f in FC},'穩定',steady(O[n]),'第一週從127',climb(O[n],127),flush=True)
    for g in K: print(g,'換' if B[g][1]!=K[g][0] else '同',list(O['現用'][g]['v'].values()),list(O['新'][g]['v'].values()),nm(B[g][1][0]) if B[g][1]!=K[g][0] else '',B[g][1][1:],flush=True)
    print('換算完成')
