"""週日邪張遼：王平裝貪狼!（需要隊友先在場當飼料）對麒麟!／補刀。wp.py scan|ver"""
import sys,os
M_=sys.argv[1];sys.argv=['x','scan','4']
HERE='E:/sanguo-you-ruhe/.claude/worktrees/inspiring-volhard-d229af/outputs/phone-native/sun/';os.makedirs(HERE+'boss',exist_ok=True);os.makedirs(HERE+'t',exist_ok=True)
exec(open('E:/sanguo-you-ruhe/outputs/b27/w7.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:").replace('outputs/b27/boss',HERE[19:]+'boss').replace("outputs/b27/t/",HERE[19:]+'t/').replace("OUT='E:/sanguo-you-ruhe/outputs/b27/'","OUT=HERE"))
t='1101';X,sid,gate,l=base(t);tpl=SC[t][0];OLD,B=X[0][1],X[1][1];SC[t]=(tpl,sid,gate,B)
mk_=lambda c,n:hyp(c,next(v for v in rare if t2s(S.get(v) or '')==t2s(n) and v not in conf[k(c)['id']]),None)
wp=OLD[0];TL,KL=mk_(wp,'貪狼!'),mk_(wp,'麒麟!');own=[i for i in cards if i<400 and k(i)['stars']>=1]
def names(a): return '、'.join(nmx(i) for i in a)
def run_(tag,G,n,sd):
    G=[g for g in G if valid(g[1])];bat();R=go(tag,t,[a for _,a in G],n,sd);b=R[0][1];o=[]
    for (lbl,a),(_,v,_) in zip(G,R):
        d=[x-y for x,y in zip(v,b)];e=1.96*statistics.stdev(d)/len(d)**.5/1e4 if any(d) else 0;s=sorted(v);o.append((statistics.mean(v)/1e4,lbl,s[len(s)//10]/1e4,statistics.mean(d)/1e4,e,a))
    return o
def show(o,q=20):
    for r in [o[0]]+sorted(o[1:],key=lambda r:-r[0])[:q]: print(f'{r[0]:.0f}萬 P10 {r[2]:.0f} 對麒麟 {r[3]:+.0f}±{r[4]:.0f}｜{r[1]}',flush=True)
if M_=='scan':
    G=[('麒麟!現用隊（諸葛果）',[KL]+OLD[1:]),('補刀現用隊',OLD),('貪狼!第1格（沒人可吞）',[TL]+OLD[1:])]
    for q in range(1,5): r=OLD[1:5];G.append((f'貪狼!放第{q+1}格，吞自家核心',r[:q]+[TL]+r[q:]+OLD[5:]))
    inn={t2s(nmi(i)) for i in OLD};seen={}
    for i in own:
        n=t2s(nmi(i))
        if n in inn-{t2s('甘寧'),t2s('孫權'),t2s('太史享')}: continue
        if n not in seen or k(i)['attack']>k(seen[n])['attack']: seen[n]=i
    for n,i in seen.items():
        for lbl,rest in (('留太史享、甘寧',[OLD[5],OLD[6]]),('留太史享',[OLD[6]])):
            a=[i,TL]+OLD[1:5]+[x for x in rest if t2s(nmi(x))!=n]
            if valid(a): G.append((f'先放{nmx(i)}給王平吞，{lbl}',a));break
    print(len(G),'隊',flush=True);o=run_('wpscan',G,24,220_000_000);show(o,25)
    json.dump([[r[1],r[5]] for r in sorted(o[3:],key=lambda r:-r[0])[:8]],open(HERE+'top.json','w'))
if M_=='ver':
    f=lambda n:max((i for i in own if t2s(nmi(i))==t2s(n)),key=lambda i:k(i)['attack']);r=OLD[1:5];tail=[OLD[6],OLD[5]]
    G=[('麒麟!現用隊',[KL]+OLD[1:]),('補刀現用隊',OLD),('貪狼!第1格，沒吞到',[TL]+OLD[1:])]
    G+=[(f'貪狼!第{q+1}格，吞自家隊友',r[:q]+[TL]+r[q:]+OLD[5:]) for q in range(1,5)]
    for n in ('沙摩柯','陳武','龐德'):
        G.append((f'先放{n}＋貪狼!',[f(n),TL]+r+tail));G.append((f'先放{n}＋麒麟!（同排法，不吞）',[f(n),KL]+r+tail))
    show(run_('wpver',G,400,221_000_000),20)
if M_=='pos':
    r=OLD[1:5];G=[('麒麟! 第1格',[KL]+r+OLD[5:])]
    for z,c in (('麒麟!',KL),('補刀',wp),('豪氣',mk_(wp,'豪氣'))):
        for q in range(5):
            if (z,q)!=('麒麟!',0): G.append((f'{z} 第{q+1}格',r[:q]+[c]+r[q:]+OLD[5:]))
    show(run_('wppos',G,300,222_000_000),20)
