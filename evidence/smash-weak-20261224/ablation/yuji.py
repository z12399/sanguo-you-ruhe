"""于吉重生5：A 有帶于吉的隊換銘文版本；B 沒帶的隊（第120關<99%）換入第 1 格或原位。同種子。"""
import json,sys;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
d=json.load(open('evidence/smash-matchup-20261223/result.json'));W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups']
Y,H='card206','card226';x=json.loads(json.dumps(M.CARDS[H]));x['card']['inscription']=M.CARDS[Y]['card']['inscription'];M.CARDS['Y570']=x
cost=lambda q:sum(M.CARDS[z]['cost'] for z in q);J=[];L=[]
for g,r in d.items():
    if g in W: t,s,w,p=W[g]['team'],W[g]['sid'],W[g]['gate'],W[g]['rates'][5]
    else:
        c=max(r['curves'],key=lambda c:sum(c['wins'][2:6]));t,s,w,p=['card298' if z=='card317' else z for z in c['team']],c['sid'],c['gate'],c['wins'][5]/5
    u=next((z for z in t if z in(Y,H)),None);V=[('原隊',t)]
    if u:
        V+=[(n,[k if z==u else z for z in t]) for n,k in(('重生5 3★Lv1',Y),('豪氣 5★70',H),('假設重生5 5★70','Y570'))]
    elif p<99:
        for i in range(len(t)):
            b=t[:i]+t[i+1:];n=M.CARDS[t[i]]['tw'];V+=[(f'首格換{n}',[Y]+b),(f'原位換{n}',t[:i]+[Y]+t[i+1:])]
        V.append(('首格加入',[Y]+t));V.append(('末格加入',t+[Y]))
    else: continue
    for n,q in V:
        if len(q)<=8 and cost(q)<=166: J.append((q,s,w,int(g),120));L.append((g,n))
R=M.batch(J,100,950_000_000);o={}
for (g,n),(a,_) in zip(L,R): o.setdefault(g,[]).append((a,n))
for g,v in o.items(): print(g,v[0],sorted(v[1:],key=lambda z:-z[0])[:4])
