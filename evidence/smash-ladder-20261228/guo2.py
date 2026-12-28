"""諸葛果各星（Lv70）放進階梯：先用5★各位置×2銘文×2隊找位置（16場），每組留3個；再各組合重選（170/220 各60場）＋新種子曲線200場。"""
import ladder2 as L
from ladder2 import *
from deep import NM
from nc import can
i,s5=NM['諸葛果']
L.CF_='outputs/phone-native/inv/guo-cache.json'
SX={'果5':{'g':5},'果4':{'g':4},'沙5+果5':{'s':5,'g':5},'徐芸+果5':{'x':1,'g':5},'合道+果3':{'h':1,'g':3},'合道+果5':{'h':1,'g':5},'合道+沙3+果3':{'h':1,'s':3,'g':3},'合道+沙5+果5':{'h':1,'s':5,'g':5},'合道+徐芸+果5':{'h':1,'x':1,'g':5},'合道+沙5+徐芸+果5':{'h':1,'s':5,'x':1,'g':5}}
if __name__=='__main__':
    print('現有',[lab(k) for k in CARDS if cid(k)==i],flush=True)
    I=[{'神速':2201,'豪氣':2200}[os.environ['INS']]];J=[]
    for g in GR:
        for t,sid,w in topn('基準',g,2):
            for z in I:
                for p in range(len(t)): q=tuple(t[:p])+(new(i,z,70,5),)+tuple(t[p+1:]);J+= [(q,sid,w,int(g),190,45000,60)] if ok(q) else []
    R=sim(J,16,1_880_000_000);S={}
    for j,r in zip(J,R): S.setdefault(str(j[3]),[]).append((r,j[:3]))
    S={g:[x[1] for x in sorted(v,key=lambda x:-x[0])[:3]] for g,v in S.items()};print(len(J),'格篩完',flush=True)
    CP='outputs/phone-native/inv/guo2-cache.json';C=json.load(open(CP)) if os.path.exists(CP) else {};key=lambda j,n:json.dumps([*j,n]);Z={}
    def run(J,n,sd):
        T=[j for j in dict.fromkeys(J) if key(j,n) not in C]
        for j,r in zip(T,sim(T,n,sd) if T else []): C[key(j,n)]=r
        json.dump(C,open(CP,'w'));return [C[key(j,n)] for j in J]
    for name in (os.environ['L'].split(',') if os.environ.get('L') else SX):
        m=SX[name];t0=time.time();J=[]
        for g in GR:
            V=set(cand(g,m))
            for t,sid,w in S.get(g,[]):
                t=tuple(json.dumps(0) and (new(i,json.loads(k.split('|',1)[1])['ins'],70,m['g']) if k.startswith(f'N{i}|') else var(SM,st=m['s']) if k==SM and m.get('s') else k) for k in t);V.add((t,sid,w,60))
                if m.get('h') and JW in t: V.add((tuple(HD if k==JW else k for k in t),sid,w,60))
            for q,sid,w,l in V:
                if ok(q): J+=[(q,sid,w,int(g),f,45000,l) for f in (170,220)]
        R=run(J,60,1_830_000_000);P={}
        for j,a,b in zip(J[::2],R[::2],R[1::2]):
            g=str(j[3])
            if g not in P or a+b>P[g][1]: P[g]=(j,a+b)
        J=[(*P[g][0][:4],f,*P[g][0][5:]) for g in GR for f in FC];it=iter(run(J,200,1_840_000_000))
        Z[name]={g:{'j':P[g][0],'v':{f:next(it) for f in FC}} for g in GR};json.dump(Z,open('outputs/phone-native/inv/guo2b.json'+'','w',encoding='utf-8'),ensure_ascii=False)
        print(name,[round(sum(Z[name][g]['v'][f] for g in GR)/26,1) for f in FC],f'{time.time()-t0:.0f}秒 用到果 {sum(any(k.startswith(f"N{i}|") for k in P[g][0][0]) for g in GR)} 組',flush=True)
