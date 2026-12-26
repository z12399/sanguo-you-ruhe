"""以「王平,X,恪,魯蜀緣,抗」為底：兵法、第2格全持卡、法正六階、諸葛果五六階、法正＋諸葛果同隊。用法 zg3.py 項目 場數"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgh.py',encoding='utf8').read())
import itertools,subprocess
W,N=sys.argv[1],int(sys.argv[2]);ZG=one('诸葛果');ZM=ins(ZG,'明王!');L2=one('鲁肃',inscription=2263);FZ=one('法正');F5=star(FZ,5)
T5=lambda x,pad=PAD:[WP,x,ZK,L2,LK]+pad
lv=int(re.search(r'level: (\d+)',subprocess.run(['adb','-s',os.environ['SG_PHONE'],'shell','dumpsys battery'],capture_output=True,text=True).stdout).group(1));assert lv>30,('電量',lv)
def out(G,R,top=20):
    z=sorted(((statistics.mean(v),sorted(v)[len(v)//10],n) for (n,_),(_,v,_) in zip(G,R)),reverse=True)
    print('##',W,'電量',lv,len(G));[print(f'{x/1e4:7.0f} P10 {y/1e4:6.0f} {n}') for x,y,n in z[:top]];sys.stdout.flush()
if W=='sid':
    z=[]
    for n,s in SIDN.items():
        if s and n not in('封印','禁言','繳械','修葺','暈眩'):
            for g in(3,4,5):
                G=[('果1推拿',T5(ZG)),('法正5',T5(F5))];R=run('3sid',G,N,122_000_000,s,g);z+=[(q,statistics.mean(v),f'{n}第{g}') for (q,_),(_,v,_) in zip(G,R)]
    for q in('果1推拿','法正5'): print('##',q,'｜'.join(f'{x/1e4:.0f} {n}' for a,x,n in sorted(z,key=lambda y:-y[1]) if a==q))
if W=='slot2':
    seen=set();G=[]
    for i in cards:
        c=k(i)
        if i>=400 or c['id'] in{k(x)['id'] for x in(WP,ZK,L2,LK)} or c['level']<50: continue
        q=(c['id'],c['stars'],c['inscription'],c['level'])
        if q in seen: continue
        seen.add(q);p=[x for x in PAD if k(x)['id']!=c['id']];a=T5(i,p)
        while not valid(a) and len(a)>5: a=a[:-1]
        if valid(a): G.append((lab(i),a))
    G+=[('法正5★',T5(F5)),('現用隊',B)];out(G,run('3slot2',G,N,122_000_000),25)
if W=='fz6':
    G=[(S[v],T5(star(hyp(FZ,v,None),5))) for v in R6 if v not in conf[80]]+[('藍瞳! 魯多重',[WP,F5,ZK,LS,LK]+PAD)];out(G,run('3fz6',G,N,123_000_000),40)
if W=='zg56':
    ob=[v for v in rare if rare[v] in(5,6) and S.get(v) and v not in(2267,2268,2269,2272,2273) and v not in conf[155]]
    G=[('推拿5',T5(ZG))]+[(S[v]+str(rare[v])+'階',T5(hyp(ZG,v,None))) for v in ob];G=[x for x in G if valid(x[1])];out(G,run('3zg56',G,N,123_000_000),25)
if W=='both':
    FW=star(hyp(FZ,2264,None) if S.get(2264)=='吴缘!' else ins(FZ,'吴缘!'),5);nn={WP:'王平',FW:'法正吳緣',F5:'法正',ZG:'果',ZK:'恪',L2:'魯蜀',LK:'抗'};G=[]
    for five in([WP,FW,ZG,ZK,L2],[WP,F5,ZG,ZK,LK],[WP,F5,ZG,L2,LK]):
        for p in itertools.permutations(five):
            if p.index(WP)<=1: G.append((','.join(nn[i] for i in p),list(p)+PAD))
    G.append(('法正5 對照',T5(F5)));out(G,run('3both',G,N,124_000_000),16)
