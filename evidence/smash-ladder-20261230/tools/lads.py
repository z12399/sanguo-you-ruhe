"""便宜的粗篩（在新基準隊上原位換，第 180／230 關）：lads.py runes|seven|cards。平均＝26 組平均勝率差；沒換到的敵陣算 0。"""
from lad import *
from nc import can
from sev import S7
import collections
RN={6704:'滅魏',6705:'滅蜀',6706:'滅吳',6707:'滅群',6708:'利刃',6709:'堅甲',6710:'強軍',6712:'防緩',6713:'防默',6714:'防封',6752:'欺男',6753:'霸女',6754:'速行',6756:'豪氣',6757:'天罡',6758:'假死',6759:'銳兵',6760:'精甲',6761:'精銳',6763:'劍魂',6764:'堅城'}
C99='呂布 諸葛果 張仲景 曹植 鄧艾 關平 卑彌呼 賀齊 戲志才 郝昭 凌操 沙摩柯 曹節 伏皇后 黃承彥 曹彰 周處 臧霸 關興 沮授 曹嬰 禰衡 文欽'.split();C299='呂綺玲 黃舞蝶 張寧 孫魯育 徐芸'.split()
B={g:[(tuple(x[1]),x[2],x[3]) for x in v] for g,v in json.load(open(P+'lad-基準.json',encoding='utf-8')).items()}
def both(J,n,sd): R=iter(sim([(*c,int(g),x) for g,c in J for x in F2],n//2,sd));return [sum(next(R) for _ in F2)/2 for _ in J]
if __name__=='__main__':
    m=sys.argv[1];GS=list(B);t0=time.time();O=[]
    b=dict(zip(GS,both([(g,B[g][0]) for g in GS],200,1_350_000_000)))
    if m in('runes','seven'):
        J=[];K=[]
        for g in GS:
            t,s,w=B[g][0]
            for k in t:
                x=get(k)['card']
                for z in (RN if m=='runes' else S7):
                    if m=='runes':
                        if int(x['stars'])<5: continue
                        q=var(k,rune=z)
                    else:
                        if not can(int(x['id']),int(x['stars']),S7[z]): continue
                        q=var(k,ins=S7[z])
                    t2=tuple(q if a==k else a for a in t)
                    if ok(t2): J.append((g,(t2,s,w)));K.append((k,RN.get(z,z)))
        print(len(J),'格',flush=True);R=both(J,48,1_351_000_000);d=collections.defaultdict(dict)
        for (g,_),k,r in zip(J,K,R): d[k][g]=r-b[g]
        O=sorted(((sum(v.values())/26,lab(k[0]),k[1],{g:round(x) for g,x in sorted(v.items(),key=lambda a:-a[1])}) for k,v in d.items()),key=lambda x:-x[0])
        for a,k,z,v in O[:30]: print(f'{k} {z} {a:+.2f}｜{len(v)}組',list(v.items())[:6],flush=True)
    else:
        J=[];K=[]
        for g in GS:
            t,s,w=B[g][0]
            for n in C99+C299:
                i=[c for c in G.NAME if G.NAME[c]==n and c<330][0]
                for st in (1,5):
                    if n=='沙摩柯': k=var(SM,st=st)
                    elif n=='諸葛果': k=var(find('諸葛果','推拿5'),st=st,ins=2200)
                    elif n=='呂布': k=var(f('呂布','幻化'),st=st)
                    else: k=new(i,2201 if can(i,st,2201) else 2200,70,st)
                    r=[a for a in t if cid(a)!=i]
                    for p in range(len(t)):
                        q=tuple(r[:p]+[k]+r[p+1:]) if len(r)==len(t) else tuple(r[:p]+[k]+r[p:])
                        if ok(q): J.append((g,(q,s,w)));K.append((n,st))
        print(len(J),'格',flush=True);R=both(J,16,1_352_000_000);top=collections.defaultdict(list)
        for j,k,r in zip(J,K,R): top[k,j[0]].append((r,j))
        J=[];K=[]
        for (k,g),v in top.items():
            for r,j in sorted(v,key=lambda x:-x[0])[:2]: J.append(j);K.append((k,g))
        R=both(J,80,1_353_000_000);d=collections.defaultdict(dict)
        for (k,g),r in zip(K,R): d[k][g]=max(d[k].get(g,0),r-b[g])
        O=sorted(((sum(v.values())/26,k,{g:round(x) for g,x in sorted(v.items(),key=lambda a:-a[1])}) for k,v in d.items()),key=lambda x:-x[0])
        for a,k,v in O[:30]: print(f'{k[0]} {k[1]}★ {a:+.2f}｜',list(v.items())[:7],flush=True)
    json.dump(O,open(P+f'lads-{m}.json','w',encoding='utf-8'),ensure_ascii=False);print(m,'完成',round(time.time()-t0),'秒',flush=True)
