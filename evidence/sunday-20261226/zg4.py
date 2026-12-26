"""以法正為第 2 格：順序、兵法、銘文、第 4／5 格重掃。用法 zg4.py 項目 場數"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgh.py',encoding='utf8').read())
import itertools,subprocess
W,N=sys.argv[1],int(sys.argv[2]);ZG=one('诸葛果');L2=one('鲁肃',inscription=2263);F4=one('法正');F5=star(F4,5)
T5=lambda x,pad=PAD:[WP,x,ZK,L2,LK]+pad
lv=int(re.search(r'level: (\d+)',subprocess.run(['adb','-s',os.environ['SG_PHONE'],'shell','dumpsys battery'],capture_output=True,text=True).stdout).group(1));assert lv>30,('電量',lv)
def out(G,R,top=20):
    z=sorted(((statistics.mean(v),sorted(v)[len(v)//10],n) for (n,_),(_,v,_) in zip(G,R)),reverse=True)
    print('##',W,'電量',lv,len(G));[print(f'{x/1e4:7.0f} P10 {y/1e4:6.0f} {n}') for x,y,n in z[:top]];sys.stdout.flush()
if W=='ord':
    nn={WP:'王平',F4:'法正4',ZK:'恪',L2:'魯蜀',LK:'抗'};G=[(','.join(nn[i] for i in p),list(p)+PAD) for p in itertools.permutations([WP,F4,ZK,L2,LK]) if p.index(WP)<2];out(G,run('4ord',G,N,125_000_000),8)
if W=='sid':
    z=[];a=globals()
    for n,s in SIDN.items():
        if s and n not in('封印','禁言','繳械','修葺','暈眩'):
            for g in(3,4,5):
                G=[('法正4',T5(F4)),('果1推拿',T5(ZG)),('法正5',T5(F5))];R=run('4sid',G,N,122_000_000,s,g);z+=[(q,statistics.mean(v),f'{n}第{g}') for (q,_),(_,v,_) in zip(G,R)]
    for q in('法正4','果1推拿','法正5'): print('##',q,'｜'.join(f'{x/1e4:.0f} {n}' for a,x,n in sorted(z,key=lambda y:-y[1]) if a==q))
if W=='ins':
    ob=[v for v in rare if rare[v] in(5,6) and S.get(v) and v not in(2267,2268,2269,2272,2273) and v not in conf[80]];G=[]
    for s in(4,5):
        for v in ob:
            i=star(hyp(F4,v,None),s)
            if valid(T5(i)): G.append((f'法正{s}★ {S[v]} {rare[v]}階',T5(i)))
    R=run('4ins',G,N,126_000_000);h=len(G)//2;out(G[:h],R[:h],14);out(G[h:],R[h:],14)
if W in('s4','s5'):
    q=3 if W=='s4' else 4;seen=set();G=[('原隊',T5(F4))]
    for i in cards:
        c=k(i);b0=T5(F4);
        if i>=400 or c['level']<50 or c['id'] in{k(x)['id'] for j,x in enumerate(b0[:5]) if j!=q}: continue
        z=(c['id'],c['stars'],c['inscription'],c['level'])
        if z in seen: continue
        seen.add(z);a=b0[:q]+[i]+b0[q+1:5]+[x for x in PAD if k(x)['id']!=c['id']]
        while not valid(a) and len(a)>5: a=a[:-1]
        if valid(a): G.append((lab(i),a))
    out(G,run('4'+W,G,N,127_000_000),10)
