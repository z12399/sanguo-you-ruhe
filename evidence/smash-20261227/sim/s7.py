"""對勝率低於 85% 的新敵陣改良：現用隊的卡互換（換一張／插位／對調順序），兩輪，再用新種子複驗。"""
from s5 import *
for x in M.CARDS.values():
    if x['tw']=='沙摩柯' and x['ins_tw']=='冥陣': x['card']['level']=77   # 遊戲畫面 12/27
P=[]
for t,_,_ in TE:
    for k in t:
        if k not in P: P.append(k)
def ok(t):
    d=[M.CARDS[k]['card']['id'] for k in t];return len(set(d))==len(d)<=8 and cost(t)<=166
def nb(t):
    o=[]
    for i in range(len(t)):
        r=t[:i]+t[i+1:];o.append(r)
        for c in P:
            if c not in t: o.append(t[:i]+[c]+t[i+1:])
        for j in range(len(t)):
            if j!=i:o.append(r[:j]+[t[i]]+r[j:])
    if len(t)<8: o+=[t[:j]+[c]+t[j:] for c in P if c not in t for j in range(len(t)+1)]
    u=[]
    for x in o:
        if ok(x) and x not in u:u.append(x)
    return u
inv={}
for k in P: inv[lab(k)]=k
out={}
IDS=sys.argv[1].split(',');F0=int(sys.argv[2]);V={}
for t in S['teams']:
    if t['id'] in IDS and t['kind']!='低關': V[t['id']]=[(0,0,t['sid'],t['gate'],[lab(find(c)) for c in t['team']])]
for g,v in V.items():
    t0=time.time();bat();g=int(g);sd=1_800_000_000+g*100_000;cur=[([inv[x] for x in y[4]],y[2],y[3]) for y in v[:2]];b0=cur[0]
    for rd in range(3):
        J=list(cur)
        for t,s,w in cur[:1]: J+=[(x,s,w) for x in nb(t) if (x,s,w) not in J]
        r=B([(*j,g,F0) for j in J],40,sd+rd*3000);o=sorted(range(len(J)),key=lambda i:-r[i])[:14]
        J=[J[i] for i in o]+[c for c in cur if c not in [J[i] for i in o]];r=B([(*j,g,F0) for j in J],200,sd+rd*3000+1000)
        o=sorted(range(len(J)),key=lambda i:-r[i]);cur=[J[i] for i in o[:3]]
        print(g,'輪',rd,round(r[o[0]],1),flush=True)
    J=list(cur)
    for t,_,_ in cur[:2]: J+=[(t,s,w) for s in (1,3,4,5,8,9,10,11) for w in (3,4,5) if (t,s,w) not in J]
    r=B([(*j,g,F0) for j in J],100,sd+20000);o=sorted(range(len(J)),key=lambda i:-r[i])[:4]
    K=[J[i] for i in o]+[b0];q=B([(*j,g,f) for j in K for f in (F0,F0+10)],400,sd+50000)
    z=sorted([(round(q[2*i],1),round(q[2*i+1],1),K[i][1],K[i][2],[lab(k) for k in K[i][0]]) for i in range(len(K))],reverse=True)
    out[g]=z;json.dump(out,open('outputs/phone-native/diag79/s7-'+sys.argv[1]+'.json','w',encoding='utf-8'),ensure_ascii=False)
    print('==',g,round(time.time()-t0),'秒 原',round(q[-2],1),round(q[-1],1))
    for x in z[:2]: print('  ',*x[:4],'、'.join(x[4]),flush=True)
