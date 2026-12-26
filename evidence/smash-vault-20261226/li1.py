# 本次輸出的 JSON 為執行器代號，隊伍對照見 docs
"""初篩：弱點組原隊，非核心卡位就地換成 七殺!／亂世!／神農!；同種子 80 場。"""
from r25 import *
I={2245:'七殺!',2256:'亂世!',2252:'神農!',2241:'幻化!',2242:'紅瞳!',2247:'青龍!',2248:'白虎!',2251:'命運!',2254:'開陽!',2255:'麒麟!',2258:'明王!'}
OK=json.load(open('outputs/phone-native/diag79/r25c.json'));CORE=('童淵','龐德','呂布','左慈')
def put(k,i):
    n=f'{k}#{i}'
    if n not in M.CARDS:
        x=json.loads(json.dumps(M.CARDS[k]));low=not(x['ins_tw'].endswith('!') or x['ins_tw'].endswith('5') or x['ins_tw'] in('冥陣','神速','緩速','還魂','豪氣','城主'))
        x['cost']+=2*low;x['card']['inscription']=i;x['ins_tw']=I[i];M.CARDS[n]=x
    return n
TT={g:v for g,v in teams25().items() if v[3]<98}
fl=lambda p:150 if p>90 else 120
if __name__=='__main__':
    bat();J=[];L=[]
    for g,(t,s,w,p) in TT.items():
        J.append((t,s,w,int(g),fl(p)));L.append((g,'',0))
        for n,k in enumerate(t):
            if M.CARDS[k]['tw'] in CORE: continue
            for i in(2245,2256,2252):
                if i not in OK[k] or M.CARDS[k]['card']['inscription']==i: continue
                q=t[:n]+[put(k,i)]+t[n+1:]
                if cost(q)<=166: J.append((q,s,w,int(g),fl(p)));L.append((g,k,i))
    print(len(J),flush=True);R=M.batch(J,80,1_100_000_000);o={}
    for l,r in zip(L,R): o[l]=round(r[0]/.8)
    for g in TT:
        print(g,fl(TT[g][3]),'原',o[g,'',0]);
        for i in(2245,2256,2252): print('   ',I[i],sorted([(v,lab(k)) for (a,k,b),v in o.items() if a==g and b==i],reverse=True))
    json.dump([(l,o[l]) for l in L],open('outputs/phone-native/diag79/li1.json','w'));bat()
