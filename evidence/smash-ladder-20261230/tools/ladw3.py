"""用網站真正的 26 隊（第150關後）重比：網站隊 vs 兩次重搜的基準隊。第150/160/170/180/210/250/320關各500場，全新種子 1_395_000_000。"""
from lad import *
FL=(150,160,170,180,210,250,320);SN={n:i for i,n in enumerate('雷暴 援兵 石膚 破魔 鼓舞 骨刺 爆破 復生 毀滅 術鏡 淨化'.split(),1)}
if __name__=='__main__':
    M=json.load(open(P+'site-before.json',encoding='utf-8'))['groups'];A,B=[json.load(open(P+f,encoding='utf-8')) for f in ('ladf.json','ladf2.json')]
    def key(m): return [k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['ins_tw']==m['ins'] and (x['card']['level']==m['level'] or m['name']=='沙摩柯')][0]
    tup=lambda m:(tuple(map(key,m['team'])),SN[m['strategy']],m['gate']);k2=lambda v:(tuple(v['j'][0]),v['j'][1],v['j'][2])
    S={x['id']:tup(x['main']) for x in M if x['from']>=150};C={g:list(dict.fromkeys([S[g],k2(B['網站現用'][g]),k2(A['基準'][g]),k2(B['基準'][g])])) for g in S}
    J=[(*c,int(g),f) for g in C for c in C[g] for f in FL];R=iter(sim(J,500,1_395_000_000));O={}
    for g in C:
        O[g]=[{'j':list(c),'v':[next(R) for _ in FL]} for c in C[g]];b=O[g][0]['v'];print(g,'網站',b,'' if C[g][0]==k2(B['網站現用'][g]) else '（比較程式用錯隊）',flush=True)
        for x in O[g][1:]: d=[round(p-q,1) for p,q in zip(x['v'],b)];m=sum(d[:4])/4;print('    ',x['v'],f'平均 {m:+.1f} 最少 {min(d[:4]):+.1f} 高樓 {d[4:]}','★換' if m>=3 and min(d[:4])>=-2 else '',flush=True)
    json.dump(O,open(P+'ladw3.json','w',encoding='utf-8'),ensure_ascii=False)
