"""七階銘文裝進 14 個魔王／邪神的現用隊。用法 w7.py scan 場數 目標… ｜ w7.py top 場數 目標…"""
import pathlib,sys,os,re,json,time,statistics
_rt=pathlib.Path.read_text
def _r(self,*a,**k):
    if self.name=="smash-prep.json": self=pathlib.Path("E:/sanguo-you-ruhe/outputs/claude-hh1224/site/data/smash-prep.json")
    return _rt(self,*a,**k)
pathlib.Path.read_text=_r
W,N,TS=sys.argv[1],int(sys.argv[2]),sys.argv[3:];sys.argv=['x','48']
_b=open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:")
_b=re.sub(r"\nP='[^']*'","\nP='E:/sanguo-you-ruhe/outputs/b27/t/'",_b).replace("E:/sanguo-you-ruhe/outputs/claude-hh1224/boss","E:/sanguo-you-ruhe/outputs/b27/boss")
_o="assert c['stars']==star,(name,star,c['stars'])";assert _b.count(_o)==1
_b=_b.replace(_o,"""if c['stars']!=star:
        j=95000000+i*10+star;cards[j]=dict(cards[i],card=dict(c,stars=star));i=j;c=k(i)""")
exec(_b)
R7=[v for v in rare if rare[v]==7];OUT='E:/sanguo-you-ruhe/outputs/b27/'
def bat():
    import subprocess
    while 1:
        o=subprocess.run(['adb','-s',PH,'shell','dumpsys battery'],capture_output=True,text=True).stdout;v=int(re.search(r'level: (\d+)',o).group(1));t=int(re.search(r'temperature: (\d+)',o).group(1))
        if v>=24 and t<440: return v
        print('電量',v,t,'等',flush=True);time.sleep(180)
_st={}
def star(i,s):
    if k(i)['stars']==s: return i
    if (i,s) not in _st: j=94000000+len(_st);cards[j]=dict(cards[i],card=dict(k(i),stars=s));_st[i,s]=j
    return _st[i,s]
one=lambda n:max((i for i in cards if i<400 and t2s(nmi(i))==t2s(n)),key=lambda i:(k(i)['stars'],k(i)['level']))
def base(t):
    b,sid,gate,l=current(t);X=[('原隊',b)]
    if t=='1101': F=star(one('法正'),5);X=[('諸葛果隊',b),('法正5★隊',[b[0],F]+b[2:])]
    return X,sid,gate,l
nmx=lambda i:f"{nmi(i)}[{S.get(k(i)['inscription'],'無') if k(i)['inscription'] else '無'}]"
if __name__=='__main__':
    print('七階',[(v,S.get(v)) for v in R7],'電量',bat(),flush=True)
    for t in TS:
        X,sid,gate,l=base(t);SC[t]=(SC[t][0],sid,gate,X[-1][1]);bn,b=X[-1];G=[(n,a) for n,a in X];cut=[]
        for q,c in enumerate(b):
            for v in R7:
                if v in conf[k(c)['id']]: continue
                a=b[:q]+[hyp(c,v,None if k(c)['evolve']>=5 else 70)]+b[q+1:]
                if valid(a): G.append((f'{nmx(c)}{"" if k(c)["evolve"]>=5 else "(先升70)"}→{S[v]}',a))
                else: cut.append((nmi(c),S[v]))
        PJ=OUT+f'w7-{t}.json'
        if W=='top':
            z=json.load(open(PJ,encoding='utf8'));keep={n for _,n in z[:8]};six={'刻死','狂刺','誓仇','窮奇','穷奇','渾沌','浑沌','饕餮'}
            r6=[n for _,n in z if any(s in n.split('→')[-1] for s in six)][:2];G=[g for g in G if g[0] in keep or g[0] in r6 or '→' not in g[0]]
        if W=='week':
            keep=set(json.load(open(OUT+'week-top.json',encoding='utf8'))[:8]);G=[g for g in G if '→' not in g[0] or g[0].replace('(先升70)','') in keep]
        bat();R=go(f'w7{W}{t}',t,[a for _,a in G],N,150_000_000+(0 if W=='scan' else 7_000_000)+int(t)*1000)
        m=[statistics.mean(v) for _,v,_ in R];r0=next(m[i] for i,g in enumerate(G) if g[0]==bn);v0=next(R[i][1] for i,g in enumerate(G) if g[0]==bn)
        z=sorted(zip(m,[g[0] for g in G]),reverse=True)
        if W=='scan': json.dump(z,open(PJ,'w',encoding='utf8'),ensure_ascii=False)
        print('##',t,l['name'],f'{len(G)} 種 統率超過而不能裝 {len(cut)} 種｜原隊 {r0/1e4:.1f} 萬',flush=True)
        for x,n in z[:10 if W=='scan' else 99]:
            v=R[[g[0] for g in G].index(n)][1];d=[a-b_ for a,b_ in zip(v,v0)];e=1.96*statistics.stdev(d)/len(d)**.5 if any(d) else 0
            print(f'   {x/1e4:.1f} 萬 {100*(x/r0-1):+.1f}% ±{100*e/r0:.1f} {n}',flush=True)
