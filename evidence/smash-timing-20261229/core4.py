"""公平對照：三張核心隊拿掉文鴦（空格）＋文鴦那格換每張候選，當作起點，再用同樣流程細修「不含文鴦」的隊；最後用全新種子和含文鴦的隊、現用隊一起比。core4.py 敵陣…"""
import os;os.environ['MODE']='no'
from core2 import *
if __name__=='__main__':
    F=180;Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];C={}
    for p in glob.glob(P+'core2-core-180-*.json'): C.update(json.load(open(p,encoding='utf-8')))
    GS=sys.argv[1:];cur={};sd=1_140_000_000
    for g in GS:
        t,s,w=C[g]['隊'];i=[cid(k) for k in t].index(38);L=[(tuple(t[:i]+t[i+1:]),s,w)]
        for k in POOL_:
            q=tuple(t[:i]+[k]+t[i+1:])
            if ok(q): L.append((q,s,w))
        z=tuple(Z[g]['j'][0]);cur[g]=[c for c in L+[(z,*Z[g]['j'][1:3])] if 38 not in map(cid,c[0])]
    a=rnd(cur,60,sd,F);cur={g:[x for _,x in a[g][:4]] for g in GS};print('單換起點',{g:(a[g][0][0],nm(a[g][0][1][0])) for g in GS},flush=True)
    for r in range(2):
        H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:3] for y in near(c)])) for g in GS};q=sd+(r+1)*100_000
        a=rnd(H,8,q,F);b=rnd({g:[c for _,c in a[g][:24]]+cur[g][:1] for g in GS},40,q+20_000,F);c=rnd({g:[c for _,c in b[g][:6]] for g in GS},150,q+40_000,F)
        cur={g:[x for _,x in c[g][:4]] for g in GS};print('輪',r,{g:c[g][0][0] for g in GS},flush=True)
    V=iter(sim([(*x,int(g),F) for g in GS for x in (cur[g][0],(tuple(C[g]['隊'][0]),*C[g]['隊'][1:]),(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3]))],500,1_150_000_000));O={}
    for g in GS:
        v=[next(V) for _ in range(3)];O[g]={'不含文鴦':v[0],'含文鴦':v[1],'現用':v[2],'隊':cur[g][0]};print(g,'不含文鴦',v[0],'含文鴦',v[1],'現用',v[2],'｜不含隊',cur[g][0][1:],nm(cur[g][0][0]),flush=True)
    json.dump(O,open(P+f'core4-{GS[0]}.json','w',encoding='utf-8'),ensure_ascii=False);print('共完成')
