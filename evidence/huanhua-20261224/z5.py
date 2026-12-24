"""第 36／35／34 關：沙摩柯傳送等銘文，敵方銘文照設定檔隨機；另按敵方銘文拆分。"""
from zf import *
import collections
if __name__=='__main__':
    B=[key('童淵','貪狼'),key('呂布'),key('龐德'),key('貂蟬','神速'),key('南華','豪氣'),key('華佗','冥陣')];J=[];L=[];n=256
    for st in (36,35,34):
        for i in ('傳送','冥陣','悟法','無'):
            k=mk('沙摩柯',1,70,i)
            for p in (4,5,6): J.append((B[:p-1]+[k]+B[p-1:],11,3,('蜀',st)));L.append((st,i,p))
    R=bz(J,n,4_000_000,'hhzf5');D='outputs/phone-native/hhzf5/';r={};e=[]
    for l in open(D+'r.jsonl',encoding='utf8'):
        if l[0]=='{': x=json.loads(l);r[x['index']]=x['down_win'] and not any(c[1]<=0 or c[7] for c in x['cards'])
    inv={v:k for k,v in INS.items()}
    o=[collections.defaultdict(list) for _ in J]
    for i,l in enumerate(open(D+'cases.tsv',encoding='utf8')):
        b=json.loads(next(x for x in l.rstrip('\n').split('\t') if x.startswith('{')))
        for q,c in enumerate(b['playerinfoup']['card']): o[i//n][(q+1,G.CARD[c['id']].get('Name'),inv.get(c['inscription']))].append(r[i])
    for x,z,d in zip(L,R,o):
        ks=[q for q in {a[0] for a in d} if len([1 for a in d if a[0]==q])==2];f=lambda q:[(a[1],a[2],round(100*sum(v)/len(v))) for a,v in d.items() if a[0]==q]
        big=max(ks,key=lambda q:abs(f(q)[0][2]-f(q)[1][2]));print(*x,round(z[0],1),f(big),flush=True)
