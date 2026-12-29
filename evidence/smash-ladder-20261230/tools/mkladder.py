"""把兩次複驗平均成階梯數字（summary.json），並輸出各級隊伍表（docs/smash-ladder-teams-20261230.md）。"""
from lad import *
from lclimb import steady,climb
SN=dict(enumerate('雷暴 援兵 石膚 破魔 鼓舞 骨刺 爆破 復生 毀滅 術鏡 淨化'.split(),1));E='evidence/smash-ladder-20261230/'
A,B=[json.load(open(P+f,encoding='utf-8')) for f in ('ladf.json','ladf2.json')];M=json.load(open(P+'ladmf.json',encoding='utf-8'))
NM={x['id']:x['name'] for x in json.load(open('site/data/smash-matchup.json',encoding='utf-8'))['groups'] if x['from']>=150}
MS={l['id']:l['name'] for s in json.load(open('site/data/levels-smash.json',encoding='utf-8'))['sections'] for l in s['lineups']}
def t(k,own): 
    c=get(k);n=f"{c['tw']}{c['card']['stars']}★（{c['ins_tw'] or {0:'不裝銘文',2201:'神速',2200:'豪氣'}[c['card']['inscription']]}）";return f"**{n}**" if k not in own else n
def rows(pick,rate):
    o=[]
    for g,(j,s,w) in sorted(pick.items(),key=lambda x:int(x[0])): o.append(f"| {NM.get(g) or MS.get(g,'')} {g} | {rate(g)} | {'、'.join(t(k,CARDS) for k in j)} | {SN[s]} 第 {w} 回合 |")
    return o
if __name__=='__main__':
    Z={}
    for n in B:
        m={g:{'v':{x:(A[n][g]['v'][x]+B[n][g]['v'][x])/2 if n in A else B[n][g]['v'][x] for x in B[n][g]['v']}} for g in B[n]};s,s2=steady(m),steady(m,2)
        Z['搜尋起點（非網站隊，勿引用）' if n=='網站現用' else n]={'複驗次數':2 if n in A else 1,'第一週':round(climb(m,127)[0],1),'穩定':round(s[0],1),'十分位':[s[1],s[2]],'加刷新':round(s2[0],1),'平均勝率':{x:round(sum(v['v'][x] for v in m.values())/26,1) for x in m['200']['v']}}
    for n in M: Z[n]={'第1週':hc_ if (hc_:=M[n]['逐週'][0]) else None,'逐週':M[n]['逐週'],'穩定':M[n]['穩定'],'平均勝率':{f:round(sum(v.values())/len(v),1) for f,v in M[n]['D'].items()}}
    json.dump(Z,open(E+'summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    L=['# 闖天關金券階梯：各級隊伍（2026-12-30）','','[階梯報告](smash-ladder-20261230.md)的附表。買了再看，沒買不用看。**粗體是還沒有的卡、星級或銘文**，其他是現有的卡。','','全部是模擬，未實戰。勝率是第 180 關（括號內第 250 關）；兵法都是 60 級，寫的是首放回合，之後每 3 回合一次。隊伍依上場順序由左到右。','']
    for ti,n in (('60 金券：合道','合道'),('359 金券：合道＋徐芸 1★','合道+徐芸'),('456 金券：合道＋沙摩柯 5★','合道+沙5'),('755 金券：合道＋諸葛果 5★＋徐芸 1★','合道+果5+徐芸')):
        L+=[f'## {ti}','','| 敵陣 | 勝率 | 順序（銘文） | 兵法與首放 |','|---|---:|---|---|']+rows({g:(v['j'][0],v['j'][1],v['j'][2]) for g,v in B[n].items()},lambda g:f"{B[n][g]['v']['180']:.0f}%（{B[n][g]['v']['250']:.0f}%）")+['']
    q=M['魔'];D=q['D'];r=lambda g:(lambda f:f"第 {f} 關 {D[f][g]:.0f}%" if f else '—')(next((f for f in ('1999','2199','1600','1200','800','500','300','150') if g in D[f]),None))
    L+=['## 1,199 金券：滿星魔\\*孟獲','','| 敵陣 | 勝率 | 順序（銘文） | 兵法與首放 |','|---|---:|---|---|']+[x.replace('魔*','魔\\*') for x in rows({g:tuple(v) for g,v in q['隊'].items()},r)]+['']
    open('docs/smash-ladder-teams-20261230.md','w',encoding='utf-8',newline='\n').write('\n'.join(L))
    for n,z in Z.items(): print(n,z.get('穩定'),z.get('加刷新'))
