"""第 149 關以前那一段：網站現用隊 vs 第150關後的隊（含這次新換的），第70～140關各500場，全新種子 1_394_000_000。"""
from lad import *
FL=(70,80,90,100,110,120,130,140);SN={n:i for i,n in enumerate('雷暴 援兵 石膚 破魔 鼓舞 骨刺 爆破 復生 毀滅 術鏡 淨化'.split(),1)}
if __name__=='__main__':
    W=json.load(open(P+'ladw.json',encoding='utf-8'));PICK={'200':1,'202':1,'305':1,'310':1,'311':1,'313':1,'317':2}
    M=json.load(open('site/data/smash-matchup.json',encoding='utf-8'))['groups']
    def key(m): return [k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['ins_tw']==m['ins'] and (x['card']['level']==m['level'] or m['name']=='沙摩柯')][0]
    tup=lambda m:(tuple(map(key,m['team'])),SN[m['strategy']],m['gate'])
    lo={x['id']:x for x in M if x['from']<150};hi={x['id']:tup(x['main']) for x in M if x['from']>=150};LV={g:(max(lo[g]['from'],70),lo[g]['to']) for g in lo}
    for g,i in PICK.items(): hi[g]=(tuple(W[g][i]['j'][0]),*W[g][i]['j'][1:])
    C={g:list(dict.fromkeys([tup(lo[g]['main']),hi[g]])) for g in lo if g in hi};J=[(*c,int(g),f) for g in C for c in C[g] for f in FL if LV[g][0]<=f<=LV[g][1]]
    R=iter(sim(J,500,1_394_000_000));O={}
    for g in C:
        fl=[f for f in FL if LV[g][0]<=f<=LV[g][1]];O[g]={'floors':fl,'c':[{'j':list(c),'v':[next(R) for _ in fl]} for c in C[g]]};c=O[g]['c']
        if len(c)<2: print(g,lo[g]['name'],'同一隊',c[0]['v'],flush=True);continue
        d=[round(b-a,1) for a,b in zip(c[0]['v'],c[1]['v'])];print(g,lo[g]['name'],c[0]['v'],'→',c[1]['v'],f'平均 {sum(d)/len(d):+.1f} 最少 {min(d):+.1f}','★換' if sum(d)/len(d)>=1 and min(d)>=-1 else '',flush=True)
    json.dump(O,open(P+'ladw2.json','w',encoding='utf-8'),ensure_ascii=False)
