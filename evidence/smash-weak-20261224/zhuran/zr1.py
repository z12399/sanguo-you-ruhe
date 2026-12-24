"""假設 5★70 朱然（豪氣，統率 23）換入每組網站主推隊的每個位置；第 120 關同種子。"""
import json,sys;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
G=M.G
def zr(ins,lv=70):
    a,h=G.panel(163,lv);x=json.loads(json.dumps(M.CARDS['card226']));x['name']='朱然';x['tw']='朱然';x['ins_tw']=str(ins);x['cost']=23
    x['card'].update(id=163,level=lv,stars=5,inscription=ins,attack=a,hp=h,uid=9163);return x
M.CARDS['ZR']=zr(2200)
def teams():
    d=json.load(open('evidence/smash-matchup-20261223/result.json'));W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups'];o={}
    for g,r in d.items():
        if g in W: o[g]=(W[g]['team'],W[g]['sid'],W[g]['gate'],W[g]['rates'][5])
        else:
            c=max(r['curves'],key=lambda c:sum(c['wins'][2:6]));o[g]=(['card298' if z=='card317' else z for z in c['team']],c['sid'],c['gate'],c['wins'][5]/5)
    return o
cost=lambda q:sum(M.CARDS[z]['cost'] for z in q);nm=lambda q:'、'.join(M.CARDS[z]['tw'] for z in q)
if __name__=='__main__':
    J=[];L=[];best={}
    for g,(t,s,w,p) in teams().items():
        if p>=97.5: continue
        fl=150 if p>90 else 120;V=[('原隊',t)]
        for i in range(len(t)):
            b=t[:i]+t[i+1:]
            for k in dict.fromkeys((0,i,len(b))): V.append((f'換{M.CARDS[t[i]]["tw"]}→第{k+1}',b[:k]+['ZR']+b[k:]))
        for n,q in V:
            if cost(q)<=166: J.append((q,s,w,int(g),fl));L.append((g,n))
    print(len(J),flush=True);R=M.batch(J,60,970_000_000);o={}
    for i,(g,n) in enumerate(L): o.setdefault(g,[]).append((round(R[i][0]/.6),n,J[i]))
    for g,v in o.items():
        z=sorted(v[1:],key=lambda x:-x[0]);print(g,'關',v[0][2][4],'原',v[0][0],[(a,n) for a,n,_ in z[:5]]);best[g]=[x[2] for x in z[:3]]
    json.dump(best,open('outputs/phone-native/diag79/zr1.json','w'))
