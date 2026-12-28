"""把所有模式的現成隊伍放進 12 場魔王，看有沒有別的架構更好。"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
import glob
ST='E:/sanguo-you-ruhe/.claude/worktrees/zen-kepler-22f365/site/data/'
def find(n,ins=None):
    z=[i for i in POOL+SP1 if t2s(nmi(i))==t2s(n)]
    if not z: return None
    w_=insid.get(norm(ins)) if ins and ins!='無' else None
    return max(z,key=lambda i:(k(i)['inscription']==w_ if w_ else 0,k(i)['level'],k(i)['stars']))
TM={}
def add(L,src):
    a=[]
    for n,ins in L:
        i=find(n,ins)
        if i is not None and k(i)['id'] not in {k(j)['id'] for j in a}: a.append(i)
    a=a[:8]
    while sum(cards[i]['cost'] for i in a)>166: a.pop()
    if len(a)>=5: TM.setdefault(tuple(a),src)
def walk(d,src):
    if isinstance(d,list):
        if len(d)>=4 and all(isinstance(x,dict) and 'name' in x and ('star' in x or 'stars' in x) for x in d): add([(x['name'],x.get('inscription',x.get('ins'))) for x in d],src);return
        for x in d: walk(x,src)
    elif isinstance(d,dict):
        for v in d.values(): walk(v,src)
for f in sorted(glob.glob(OUTD+'t/*.json'))+[ST+x for x in('smash-matchup.json','levels-smash.json','zhengfeng-plan.json','levels-zhengfeng.json','levels-zhengfeng-live.json')]: walk(json.load(open(f,encoding='utf8')),os.path.basename(f)[:-5])
for r in json.load(open('E:/sanguo-you-ruhe/outputs/b27/runteams.json',encoding='utf8')): add([(n,None) for n in r[0]],'地牢')
print('隊庫',len(TM),flush=True)
for t in ARG:
    b,sid,gate,l=current(t);sd=240_000_000+int(t)*10000;T=[list(a) for a in TM if ok(t,list(a))]
    R=rank('x1'+t,t,uniq([(b,sid,gate)]+[(a,sid,gate) for a in T]+[(a,11,3) for a in T]),16,sd)
    top=[];[top.append(r[1]) for r in R if r[1] not in top];R=rank('x2'+t,t,uniq([(b,sid,gate)]+[(a,s,4) for a in top[:12] for s in STR]+[(a,s,3) for a in top[:12] for s in(8,11,7,2)]),48,sd+100)
    c0=next(r[0] for r in R if r[1:4]==(b,sid,gate));print('##',t,'現用',round(c0),flush=True);seen=set();o=[]
    for r in R:
        if tuple(r[1]) in seen: continue
        seen.add(tuple(r[1]));o.append([r[1],r[2],r[3],r[0]/c0]);d=len({k(i)['id'] for i in r[1]}-{k(i)['id'] for i in b})
        if len(o)<=6: print(f'   {r[0]:.0f} {100*(r[0]/c0-1):+.0f}% 不同卡{d} {INV[r[2]]}{r[3]} [{TM.get(tuple(r[1]),"")}] {" ".join(full(i) for i in r[1])}',flush=True)
    json.dump(o,open(OUTD+f'cr-{t}.json','w'))
