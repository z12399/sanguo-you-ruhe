"""主線未過關卡重掃（12/30）：沙摩柯 Lv80 加入後的演化搜尋。手機原生，最多 3 程序、nice 19。
python cl.py 關卡 島號 代數。敵人先降級爬梯，再升到實際等級。兵法一律 Lv60；不裝兵法的關卡固定 0。"""
import sys; sys.path.insert(0,'E:/sanguo-you-ruhe/evidence/story-20261228')
from nh import *
import nh
OUT=Path('outputs/claude-story-1230'); OUT.mkdir(exist_ok=True); st.OUT=OUT; nh.OUT=OUT
level(298,80); cards[298]['cost']=20
for k,b,lv,pl,cond in (('194_3','194_1',240,130,(11,8)),('195_3','195_1',240,130,(12,8)),('196_2','196_1',220,120,(7,0)),('194_2','194_1',220,120,(7,0))):
    r=raw(b); r['playerinfoup']['level']=pl; r['playerinfoup']['name']='tower-'+k.replace('_','-')
    for c in r['playerinfoup']['card']: c['level']=lv
    r['specialinfo']['listvictoryconditon']=[dict(downplayer=False,type=cond[0],value=cond[1])]; RAW[k]=r
NAME={'176_3':'宴戲曹操困難','178_3':'蠱惑孫吳困難','179_3':'玩弄群雄困難','184_3':'百鳥朝鳳困難','185_3':'蓬萊槍神困難','189_3':'神秘隱士困難','190_3':'臥龍鳳雛困難','191_3':'人仙之間困難','192_2':'水鏡先生普通','193_2':'太平要術普通','194_3':'普救世人困難','195_3':'呼風喚雨困難','196_2':'南華真人普通'}
BAD={'马腾','关羽魔'}
def pool(K):
    q=set(); L=[]
    for x in sorted(cards,key=lambda x:-C(x)['card']['level']):
        k=(cid(x),C(x)['card']['inscription'],C(x)['card']['level']>=45)
        if nm[cid(x)] in BAD or k in q or C(x)['card']['level']<45 and C(x)['card']['stars']<3 or not match(K,x): continue
        q.add(k); L.append(x)
    return L
def HOT_(K):
    L=[x for x in pool(K) if C(x)['card']['stars']>=5 and C(x)['card']['level']>=60]; random.Random(7).shuffle(L); return L
def scale(K,f):
    def e(r):
        for c in r['playerinfoup']['card']: c['level']=max(1,round(c['level']*f)) if c['level']>1 else 1
        for c in r['specialinfo'].get('listextracard') or []: c['cardlevel']=max(1,round(c['cardlevel']*f)) if c['cardlevel']>1 else 1
    return e
def sc(r): return 100*r['rate']+(1.2 if r['rate']>.015 else 3)*(12-r['left'])+.3*r['rnd']
def fmt(r): return '%.1f%%(%d) 剩%.1f 回%.1f 破%d%% 兵%d起%d 統%d %s'%(100*r['rate'],r['n'],r['left'],r['rnd'],100*r['wallbreak']/r['n'],r['sid'],r['gate'],cost(r['team']),' '.join(nm[cid(x)]+('' if nm[cid(x)] not in('于吉','陈武','鞠义') else SK.get(C(x)['card']['inscription'],'')) for x in r['team']))
SRC={'196_2':('196_1',),'194_3':('194_1','190_3','179_3'),'190_3':('190_1','179_3'),'179_3':('190_3',),'193_2':('193_1','190_2'),'192_2':('192_1',),'195_3':('195_1','173_3'),'191_3':('176_3','184_3'),'184_3':('176_3','191_3'),'185_3':('154_3',),'189_3':('178_3',),'178_3':('189_3',)}
def old(K,k=14):
    return [x for q in (K,)+SRC.get(K,()) for x in old1(q,K,k if q==K else 8)]
def old1(S,K,k):
    """舊批次裡同一關的好隊，當種子。"""
    B=[]
    for root in ('outputs/claude-story-1222','outputs/claude-story-1223','outputs/claude-nanhua-1228','outputs/claude-story-1230'):
        for f in Path(root).glob('*/teams.json'):
            try: q=json.loads(f.read_text('utf8'))
            except Exception: continue
            if q.get('stage')!=S or not (f.parent/'done.json').exists() or not (f.parent/'rows.jsonl').exists(): continue
            rows=[json.loads(l) for l in (f.parent/'rows.jsonl').open()]; n=q['n']
            for j,(a,s,g) in enumerate(q['V']):
                if any(isinstance(x,str) or x not in cards for x in a): continue
                rs=rows[j*n:(j+1)*n]; w=sum(bool(x['down_win']) and bool(x['cond']) for x in rs)
                B.append(((w+.5)/(n+8)*100+3*(12-sum(sum(x['up_dhf']) for x in rs)/n),a,s,g))
    B.sort(key=lambda x:-x[0]); out=[]; seen=set()
    for _,a,s,g in B:
        k_=frozenset(a)
        if not valid(K,a):
            a=[x for x in a if match(K,x)]
            if len(a)<5: continue
            for x in HOT_(K):
                if len(a)<8 and nm[cid(x)] not in [nm[cid(y)] for y in a] and valid(K,a+[x]) or len(a)<7 and nm[cid(x)] not in [nm[cid(y)] for y in a] and cost(a+[x])<150: a.append(x)
            if not valid(K,a): continue
        if need(K)[0]==7: s=0
        if k_ not in seen: seen.add(k_); out.append((a,s,g))
        if len(out)>=k: break
    return out
if __name__=='__main__':
    if sys.argv[1] in ('176_3',): sys.exit()   # 12/30 已拿星
    K,isl,GN=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=random.Random(1000*int(K[:3])+isl)
    P=pool(K); Z=need(K)[0]==7; T=need(K)[0]; full=8<=T<=12
    HOT=[x for x in P if C(x)['card']['stars']>=5 and C(x)['card']['level']>=70 or C(x)['card']['level']>=77 or C(x)['card']['inscription'] in (2207,)]
    f=OUT/('pop_%s_%d.json'%(K,isl))
    def rnd():
        for _ in range(5000):
            a=[]; 
            for x in R.sample(HOT,min(len(HOT),12))+R.sample(P,min(len(P),12)):
                if len(a)<8 and nm[cid(x)] not in [nm[cid(y)] for y in a]: a.append(x)
            if valid(K,a): return a,0 if Z else R.choice((8,3,5,11)),3
    if f.exists(): fr,g0,pop=json.loads(f.read_text())
    else:
        pop=old(K) if isl%2==0 else []; print(NAME[K],'候選卡',len(P),'熱門',len(HOT),'舊種子',len(pop),flush=True)
        if 298 in P and pop: pop+=[(a[:i]+[298]+a[i+1:],s,g) for a,s,g in pop[:4] for i in range(len(a)) if 298 not in a and valid(K,a[:i]+[298]+a[i+1:])]
        while len(pop)<60:
            q=rnd()
            if q is None: break
            pop.append(q)
        fr,g0=1.0 if isl%2==0 else .6,0
    def mut(t):
        a,s,g=t; a=list(a)
        for _ in range(R.choice((1,1,2,2,3))):
            o=R.random()
            if o<.35: x=a.pop(R.randrange(len(a))); a.insert(R.randrange(len(a)+1),x)
            elif o<.9:
                x=298 if 298 in P and R.random()<.12 else R.choice(R.choice((P,HOT)))
                if x not in a: a[R.randrange(len(a))]=x
            elif not full and len(a)<8: a.insert(R.randrange(len(a)+1),R.choice(HOT))
            elif not full and len(a)>5: a.pop(R.randrange(len(a)))
        if len(set(a))<len(a): return t
        if not Z and R.random()<.3: s,g=R.choice((1,2,3,4,5,6,7,8,8,9,10,11)),R.choice((3,3,4,5,6))
        return a,s,g
    def cross(p,q):
        k=R.randrange(2,6); a=list(p[0][:k])
        for x in q[0]:
            if len(a)<8 and nm[cid(x)] not in [nm[cid(y)] for y in a]: a.append(x)
        return a,p[1],p[2]
    def ev(tag,V,s0,n): run(tag,K,V,s0,n,chunk=8000,edit=scale(K,fr)); return sorted(summary(tag,show=False),key=lambda r:-sc(r))
    for g in range(g0,g0+GN):
        t0=time.time(); S={json.dumps(p):p for p in pop}
        for _ in range(20000):
            if len(S)>=300: break
            p=cross(R.choice(pop),R.choice(pop)) if R.random()<.15 else mut(R.choice(pop[:4]+pop))
            if valid(K,p[0]): S.setdefault(json.dumps(p),p)
        b=1000000000+int(K[:3])*3000000+isl*300000+g*3000; t='%s_%d_%d'%(K,isl,g)
        o=ev(t+'a',[tuple(p) for p in S.values()],b,12)
        o=ev(t+'b',[(r['team'],r['sid'],r['gate']) for r in o[:40]],b+100,48)
        o=ev(t+'c',[(r['team'],r['sid'],r['gate']) for r in o[:9]],b+500,192)
        pop=[(r['team'],r['sid'],r['gate']) for r in o]
        print('%s 島%d 代%d ×%.2f %.0fs %s'%(NAME[K],isl,g,fr,time.time()-t0,' ‖ '.join(fmt(r) for r in o[:1])),flush=True)
        if fr<1 and o[0]['rate']>=.2: fr=min(1.0,round(fr+(.2 if o[0]['rate']>.6 else .1),2))
        f.write_text(json.dumps((fr,g+1,pop)))
