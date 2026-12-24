"""徐庶拆解：網站主推隊有徐庶的組，拿掉他／原位換成別人，第 120 關同種子比較。"""
import sys,json;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
r=json.load(open('evidence/smash-matchup-20261223/result.json'));W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups']
f=lambda t:['card298' if x=='card317' else x for x in t]
P={'文鴦':'card122','小喬':'card94','李儒':'card111','董襲':'card220','陳武城主':'card321','呂布':'card191','童淵':'card145','華佗冥陣':'card82','甄姬':'card211','沙摩柯':'card298','張郃勇氣':'card159','曹仁冥陣':'card109'}
idn=lambda k:M.CARDS[k]['card']['id']
J=[];L=[]
for g,x in r.items():
    if g in W: t,s,w=W[g]['team'],W[g]['sid'],W[g]['gate']
    else:
        c=max(x['curves'],key=lambda c:sum(c['wins'][2:6]));t,s,w=f(c['team']),c['sid'],c['gate']
    if 'card152' not in t: continue
    i=t.index('card152');V={'原隊':t,'拿掉':t[:i]+t[i+1:]}
    for n,k in P.items():
        if idn(k) not in map(idn,t):
            q=t[:i]+[k]+t[i+1:]
            if sum(M.CARDS[z]['cost'] for z in q)<=166: V[n]=q
    for n,q in V.items(): J.append((q,s,w,int(g),120));L.append((g,n))
R=M.batch(J,100,920_000_000);o={}
for (g,n),(w,_) in zip(L,R): o.setdefault(g,{})[n]=w
for g,v in o.items(): print(g,f"原 {v.pop('原隊')} 拿掉 {v.pop('拿掉')} |",' '.join(f'{n}{w}' for n,w in sorted(v.items(),key=lambda z:-z[1])[:6]))
