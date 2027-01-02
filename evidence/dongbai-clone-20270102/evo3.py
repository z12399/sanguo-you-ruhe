"""evo.py 組別 代數：固定 左慈＋王平（恪組再固定諸葛恪），其餘用持有卡演化。種子每代更換。"""
import sys;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/ev0102')
from ev import *
arm,GEN=sys.argv[1],int(sys.argv[2]);rnd=random.Random(arm+'0102')
WT='E:/sanguo-you-ruhe/.claude/worktrees/zen-kepler-22f365/'
OWN={};bad=set()
for l in open(WT+'docs/owned-now.md',encoding='utf8'):
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if len(c)==6 and c[1].isdigit() and c[2].isdigit() and int(c[2])>=60:
        t=f"{c[0]} {c[4] if c[4] not in('無','—','-','') else ''} @{c[2]} *{c[1]}"
        try:
            if nz(c[0])!='马腾' and mk(t): OWN.setdefault(nz(c[0]),set()).add(t)
        except KeyError as e: bad.add(str(e))
OWN['左慈']|={'左慈 血咒4 @1 *1'};OWN['王平']|={'王平 麒麟!'}
ALL_=sorted({x for v in OWN.values() for x in v});N=lambda t:nz(t.split()[0])
if arm=='test': print(len(ALL_),bad,sorted(OWN));raise SystemExit
CORE=['左慈','王平']+[t2s(x) for x in arm.split('+') if x]
HEAL=['甄姬','华佗','小乔','辛宪英','孙尚香','卢植','曹冲','诸葛果','鲁肃']
def good(T):
    n=[N(x) for x in T]
    if len(set(n))<len(n) or not 2<=len(n)<=8 or any(c not in n for c in CORE): return False
    m=[mk(x) for x in T];return all(m) and sum(c[1] for c in m)<=166
pick=lambda n:rnd.choice(sorted(OWN[n]))
SG=list(SID)
def new():
    while 1:
        rest=[c for c in CORE if c!='左慈'];h=rnd.sample([x for x in HEAL if x in OWN],2);rest+=h
        if rnd.random()<.6: rest.append('王越')
        while len(rest)<rnd.choice([5,6,7]): rest.append(N(rnd.choice(ALL_)))
        rnd.shuffle(rest);T=[pick('左慈')]+[pick(x) for x in rest]
        if good(T): return T,(rnd.choice(SG),rnd.choice([3,4,5,6]))
def mut(g):
    T,s=g
    for _ in range(200):
        t=list(T);ss=s
        for _ in range(rnd.choice([1,1,2])):
            r=rnd.random()
            if r<.35: i=rnd.randrange(len(t));t[i]=rnd.choice(ALL_)
            elif r<.6: i=rnd.randrange(len(t));x=t.pop(i);t.insert(rnd.randrange(len(t)+1),x)
            elif r<.7: t.insert(rnd.randrange(len(t)+1),rnd.choice(ALL_))
            elif r<.78: t.pop(rnd.randrange(len(t)))
            elif r<.88: i=rnd.randrange(len(t));t[i]=pick(N(t[i]))
            else: ss=(rnd.choice(SG),rnd.choice([3,4,5,6]))
        if good(t) and (t,ss)!=(T,s): return t,ss
    return new()
key=lambda g:(tuple(g[0]),g[1]);tot={}
hash_=lambda a:int(hashlib.md5(a.encode()).hexdigest()[:6],16)
P=[new() for _ in range(200)]
_z=(['左慈 幻化!','王平 補刀','陳宮 祝福4 @60','甄姬 悟法!','王越 重生5','諸葛恪 鬥魂!'],('鼓舞',5))
P+=[_z]+[mut(_z) for _ in range(250)]
for _ in range(400):
    t=list(_z[0]);need=[c for c in CORE if c not in [N(x) for x in t]]
    for c in need:
        i=rnd.randrange(1,len(t)+1);x=pick(c)
        if rnd.random()<.5 or i==len(t): t.insert(i,x)
        elif N(t[i]) not in CORE: t[i]=x
    if good(t): P.append((t,(rnd.choice(['援兵','鼓舞','淨化','石膚','破魔','復生']),rnd.choice([3,4,5,6]))))
for g in range(GEN):
    V=[('',list(a),b) for a,b in {key(x) for x in P}];Z=run('六',V,8,20290000+g*1000+(hash_(arm)%900)*1000000)
    for (_,T,s),z in zip(V,Z):
        if z[2]: tot.setdefault((tuple(T),s),[]).extend(z[2])
    top=sorted(tot,key=lambda q:-st.mean(tot[q])*min(1,(len(tot[q])+8)/24))[:30]
    print(arm,g,f'{st.mean(tot[top[0]])/1e4:.0f}萬 n{len(tot[top[0]])}',' '.join(top[0][0]),top[0][1],flush=True)
    P=[(list(a),b) for a,b in top]+[mut(rnd.choice(top[:20])) for _ in range(130)]+[new() for _ in range(40)]
    json.dump([[list(q[0]),q[1],st.mean(tot[q]),len(tot[q])] for q in top],open(f'outputs/ev0102/evo3-{arm}.json','w',encoding='utf8'),ensure_ascii=False)
