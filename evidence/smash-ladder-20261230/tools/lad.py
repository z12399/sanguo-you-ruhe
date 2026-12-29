"""用 12/29 新隊重算預算階梯：每個持有假設（OPT）都用同樣流程、同樣場數、同一批種子重選整隊（隊友、順序、進場時機、兵法一起），26 組敵陣，第 180／230 關各半。
lad.py 選項… → lad-選項.json（每組前 4 隊）。舊狀態不能再用：合道裝在還魂鞠義、諸葛果改豪氣、沙摩柯升星、童淵裝符文都直接換掉原卡。"""
import os,sys;os.environ['MODE']='no'
from core2 import *
from ladder2 import HD,JW,JH,SM,TY
from up import R1
R1=dict(R1,假死=6758)
P='outputs/phone-native/inv/';F2=(180,230)
GO=var(find('諸葛果','推拿5'),st=5,ins=2200);XU=new(186,2201,70,1);MM=new(142,0,70,5);蔣=f('蔣幹','推拿4')
OPT={'合道+沙4':{'h':HD,'s':4},'合道+沙3+徐芸':{'h':HD,'s':3,'x':XU},'合道+沙5+徐芸':{'h':HD,'s':5,'x':XU},'基準':{},'基準乙':{'sd':1},'合道':{'h':HD},'果5':{'g':GO},'合道+果5':{'h':HD,'g':GO},'徐芸':{'x':XU},'沙5':{'s':5},'沙3':{'s':3},'合道+徐芸':{'h':HD,'x':XU},'合道+果5+徐芸':{'h':HD,'g':GO,'x':XU},
 '合道+果5+徐芸+沙5':{'h':HD,'g':GO,'x':XU,'s':5},'精銳':{'r':'精銳'},'滅吳':{'r':'滅吳'},'假死':{'r':'假死'},'果3':{'g':var(find('諸葛果','推拿5'),st=3,ins=2200)},'果4':{'g':var(find('諸葛果','推拿5'),st=4,ins=2200)},'沙2':{'s':2},'沙4':{'s':4},'合道+沙2':{'h':HD,'s':2},'合道+沙3':{'h':HD,'s':3},'合道+沙5':{'h':HD,'s':5},'果5神速':{'g':var(find('諸葛果','推拿5'),st=5,ins=2201)}}
def proj(t,o):
    """把任何選項找到的隊形換成這個選項持有的卡；用到沒有的卡就丟掉。"""
    r=[()]
    for k in t:
        c=cid(k)
        if k in (HD,JW): v=[JW]+([o['h']] if 'h' in o else [])
        elif c==170: v=[var(SM,st=o['s']) if 's' in o else SM]
        elif c==155: v=[o['g']] if 'g' in o else []
        elif c==186: v=[o['x']] if 'x' in o else []
        elif c==142: v=[o['m']] if 'm' in o else []
        elif c==62 and get(k)['ins_tw']=='貪狼!': v=[var(TY,rune=R1[o['r']]) if 'r' in o else TY]
        elif k==JH: v=[] if 'h' in o else [JH]
        else: v=[k]
        r=[a+(b,) for a in r for b in v]
    return [t for t in r if ok(t)]
def pool(o):
    b=[x for k in dict.fromkeys(POOL_+[W,蔣]) for (x,) in proj((k,),o)];return list(dict.fromkeys(b+[o[a] for a in 'hgxm' if a in o]))
def near(c,PL):
    t,s,w=c;o=[(t,a,b) for a in SID for b in (3,4,5)]
    for i in range(len(t)):
        for j in range(i+1,len(t)): q=list(t);q[i],q[j]=q[j],q[i];o.append((tuple(q),s,w))
        o.append((t[:i]+t[i+1:],s,w));o+=[(t[:i]+(k,)+t[i+1:],s,w) for k in PL if ok(t[:i]+(k,)+t[i+1:])]
    if len(t)<8: o+=[(t[:i]+(k,)+t[i:],s,w) for k in PL for i in (0,len(t)//2,len(t)) if ok(t[:i]+(k,)+t[i:])]
    if Y5 in t or YR in t: o.append((tuple({Y5:YR,YR:Y5}.get(k,k) for k in t),s,w))
    return list(dict.fromkeys(o))
def rate(H,n,sd,FF=F2):
    """H={敵陣:[隊]}；兩個關數各 n/2 場；回傳由好到壞。"""
    J=[(*c,int(g),x) for g in H for c in H[g] for x in FF];R=iter(sim(J,n//len(FF),sd))
    return {g:sorted(((sum(next(R) for _ in FF)/len(FF),c) for c in H[g]),key=lambda x:-x[0]) for g in H}
def seeds():
    """舊隊＋12/29 新隊（core10 的來源）＋舊階梯各選項的隊，全部交給每個選項投影，起點一致。"""
    Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];K={g:[(v['j'][0],*v['j'][1:3])] for g,v in Z.items()}
    for p in glob.glob(P+'core4-*.json')+glob.glob(P+'core6-*.json')+glob.glob(P+'core2-core-180-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g].append(tuple(v['隊']))
    for p in glob.glob(P+'core5-400-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g]+=[tuple(v[m]) for m in ('含文鴦隊','不含文鴦隊')]
    X_=[]
    for p,ns in (('guo2-豪氣.json',('果5',)),('guo2b.json',None),('ladder2.json',('徐芸','沙5','合道'))):
        D=json.load(open(P+p,encoding='utf-8'))
        for n in ns or D:
            for g,v in D[n].items(): X_.append((g,tuple(v['j'][:3])))
    B=json.load(open(P+'core10.json',encoding='utf-8'))['新'];cross=[tuple(v['j'][:3]) for v in B.values()]
    return {g:[(tuple(t),s,w) for t,s,w in K[g]+cross+[c for h,c in X_ if h==g]] for g in K}
if __name__=='__main__':
    S=seeds();RD=int(os.environ.get('RD','2'))
    for name in sys.argv[1:]:
        OUT=P+f'lad-{name}.json'
        if os.path.exists(OUT): continue
        o=dict(OPT[name]);sd=1_300_000_000+o.pop('sd',0)*10_000_000;PL=pool(o);t0=time.time();nj=0
        H={g:list(dict.fromkeys((q,s,w) for t,s,w in S[g] for q in proj(t,o))) for g in S};a=rate(H,24,sd)
        b=rate({g:[c for _,c in a[g][:8]] for g in a},100,sd+50_000);cur={g:[c for _,c in b[g][:4]] for g in b};print(name,'起點',round(time.time()-t0),'秒',round(sum(b[g][0][0] for g in b)/26,1),flush=True)
        for r in range(RD):
            q=sd+(r+1)*1_000_000;H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:3] for y in near(c,PL)])) for g in cur};nj+=sum(map(len,H.values()))
            a=rate(H,8,q);b=rate({g:list(dict.fromkeys([c for _,c in a[g][:24]]+cur[g][:1])) for g in a},40,q+100_000);c=rate({g:[x for _,x in b[g][:6]] for g in b},160,q+200_000)
            cur={g:[x for _,x in c[g][:4]] for g in c};print(name,'輪',r,round(time.time()-t0),'秒',round(sum(c[g][0][0] for g in c)/26,1),nj,'個',bat(),flush=True)
        json.dump({g:[[v,*x] for v,x in c[g][:4]] for g in c},open(OUT,'w',encoding='utf-8'),ensure_ascii=False);print(name,'完成',round(time.time()-t0),'秒',flush=True)
