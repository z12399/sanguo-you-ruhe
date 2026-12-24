import json,sys;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M
d=json.load(open('evidence/smash-matchup-20261223/result.json'));g=sys.argv[1:];J=[];P=[]
F=[70,80,90,100,110,120,130,140,150];out={}
for k,n in (('307','文鸯'),('113','鞠义'),('305','鞠义'),('304','庞统')):
    c=max(d[k]['curves'],key=lambda c:sum(c['wins'][2:6]));t=['card298' if z=='card317' else z for z in c['team']]
    i=next(i for i,z in enumerate(t) if M.CARDS[z]['name']==n)
    for lab,q in (('原',t),('于吉',t[:i]+['card206']+t[i+1:])):
        P.append((k,lab,q,c['sid'],c['gate']));J+=[(q,c['sid'],c['gate'],int(k),f) for f in F]
R=M.batch(J,500,960_000_000)
for a,(k,lab,q,s,w) in enumerate(P):
    r=[x[0]/5 for x in R[a*9:a*9+9]];print(k,lab,s,w,r,'、'.join(M.CARDS[z]['tw']+M.CARDS[z]['ins_tw'] for z in q));out[k+lab]={'team':q,'sid':s,'gate':w,'rates':r}
json.dump(out,open('outputs/phone-native/diag79/yuji2.json','w'))
