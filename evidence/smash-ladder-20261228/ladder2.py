"""預算階梯：每個投資組合各自重選隊（180 關初篩40場）再用新種子畫曲線（150/180/210/250，80場）。ladder.py 組合…"""
from up import *
from sev import S7
FC=(150,180,210,250,320)
D=json.load(open('outputs/phone-native/inv/up.json',encoding='utf-8'))
JW,JH=find('鞠義','衛道'),find('鞠義','還魂');SM=find('沙摩柯','冥陣');TY=find('童淵','貪狼')
HD=var(JH,ins=S7['合道'],dc=0);HD=var(JH,ins=S7['合道'],dc=get(JW)['cost']+1-get(HD)['cost'])
def topn(name,g,n):
    s={}
    for d in D[name]:
        if str(d[3])==g: s.setdefault((tuple(d[0]),d[1],d[2]),{})[d[4]]=d[-1]
    return sorted(s,key=lambda k:-sum(s[k].values()))[:n]
def unvar(k): return k if k[0]=='N' else k.split('|')[0]
def struct(g,xu):
    S={}
    for name,n in [('基準',3),('沙摩柯→5★',1),('童淵 精銳',1),('鞠義 5★64（衛道!）改合道#',1)]+([('徐芸|2201',3)] if xu else []):
        for t,s,w in topn(name,g,n): S[(tuple(map(unvar,t)),s,w)]=1
    return list(S)
ST={'基準':{}, '合道':{'h':1},'沙2':{'s':2},'沙3':{'s':3},'沙5':{'s':5},'徐芸':{'x':1},'暈眩':{'y':1},'滅吳':{'r':'滅吳'},'精銳':{'r':'精銳'},
 '合道+滅吳':{'h':1,'r':'滅吳'},'合道+沙2':{'h':1,'s':2},'合道+沙3':{'h':1,'s':3},'合道+沙4':{'h':1,'s':4},'合道+沙5':{'h':1,'s':5},'合道+徐芸':{'h':1,'x':1},'合道+暈眩':{'h':1,'y':1},
 '合道+沙3+徐芸':{'h':1,'s':3,'x':1},'合道+沙5+徐芸':{'h':1,'s':5,'x':1},'合道+沙5+精銳':{'h':1,'s':5,'r':'精銳'},'沙2+徐芸':{'s':2,'x':1},'沙3+徐芸':{'s':3,'x':1},'沙5+徐芸':{'s':5,'x':1},'合道+沙2+徐芸':{'h':1,'s':2,'x':1},'合道+沙5+滅吳':{'h':1,'s':5,'r':'滅吳'},'合道+沙5+徐芸+滅吳':{'h':1,'s':5,'x':1,'r':'滅吳'},'合道+沙5+徐芸+暈眩':{'h':1,'s':5,'x':1,'y':1},'合道+沙5+徐芸+精銳':{'h':1,'s':5,'x':1,'r':'精銳'}}
def cand(g,m):
    O={}
    for t,s,w in struct(g,m.get('x')):
        t=tuple(var(SM,st=m['s']) if k==SM and m.get('s') else var(TY,rune=R1[m['r']]) if k==TY and m.get('r') else k for k in t)
        V=[t]
        if m.get('h') and JW in t: V.append(tuple(HD if k==JW else k for k in t))
        if m.get('h') and JH in t: V=[tuple(HD if k==JH else k for k in t)]
        for q in V:
            if ok(q):
                O[(q,s,w,60)]=1
                if m.get('y'):
                    for x in (3,5): O[(q,16,x,60)]=1
    return list(O)
CF_='outputs/phone-native/inv/ladder2-cache.json'
if __name__=='__main__':
    C=json.load(open(CF_)) if os.path.exists(CF_) else {};key=lambda j,n:json.dumps([list(j[0]),*j[1:],n])
    def run(J,n,sd):
        T=[j for j in {key(j,n):j for j in J}.values() if key(j,n) not in C]
        for j,r in zip(T,sim(T,n,sd) if T else []): C[key(j,n)]=r
        json.dump(C,open(CF_,'w'));return [C[key(j,n)] for j in J],len(T)
    OUT='outputs/phone-native/inv/ladder2.json';Z=json.load(open(OUT,encoding='utf-8')) if os.path.exists(OUT) else {}
    print('合道鞠義統率',get(HD)['cost'],'衛道',get(JW)['cost'],flush=True)
    for name in (os.environ['L'].split(',') if os.environ.get('L') else ST):
        t0=time.time();J=[];K=[]
        for g in GR:
            for q,s,w,l in cand(g,ST[name]):
                for f0 in (170,220): J.append((q,s,w,int(g),f0,45000,l))
        R,n1=run(J,60,1_830_000_000);P={}
        for j,r,r2 in zip(J[::2],R[::2],R[1::2]):
            g=str(j[3]);r+=r2
            if g not in P or r>P[g][1]: P[g]=(j,r)
        J=[(*P[g][0][:4],f,*P[g][0][5:]) for g in GR for f in FC];R,n2=run(J,200,1_840_000_000);it=iter(R)
        Z[name]={g:{'j':P[g][0],'v':{f:next(it) for f in FC}} for g in GR};json.dump(Z,open(OUT,'w',encoding='utf-8'),ensure_ascii=False)
        print(name,[round(sum(Z[name][g]['v'][f] for g in GR)/26,1) for f in FC],f'{time.time()-t0:.0f}秒 新跑{n1}+{n2}',flush=True)
