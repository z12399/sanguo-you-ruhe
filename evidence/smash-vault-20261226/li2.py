"""弱點組：A 換位置；B 替補卡（進化5以上、生命最高的群）換掉一張非核心卡。都有同卡同位置原銘文對照。argv: A|B"""
from li1 import *
NEW3=(2245,2256,2252);mode=sys.argv[1];GS=('111','202','301','302','303')
bad=json.load(open('outputs/phone-native/diag79/r25b.json')) if mode=='B' else {}
J=[];L=[]
for g in GS:
    t,s,w,p=TT[g];f=120 if g in('301','302','303') else 150
    J.append((t,s,w,int(g),f));L.append((g,'現用','',0,0))
    if mode=='A':
        for n,k in enumerate(t):
            if M.CARDS[k]['tw'] in CORE: continue
            r=t[:n]+t[n+1:]
            for q in range(len(t)):
                if q==n: continue
                for i in(0,)+NEW3:
                    if i and(i not in OK[k] or M.CARDS[k]['card']['inscription']==i): continue
                    z=r[:q]+[put(k,i) if i else k]+r[q:]
                    if cost(z)<=166: J.append((z,s,w,int(g),f));L.append((g,'移位',k,q+1,i))
    else:
        for k,oks in bad.items():
            if M.CARDS[k]['card']['id'] in{M.CARDS[z]['card']['id'] for z in t}: continue
            for n,x in enumerate(t):
                if M.CARDS[x]['tw'] in CORE: continue
                for i in[0]+oks:
                    z=t[:n]+[put(k,i) if i else k]+t[n+1:]
                    if cost(z)<=166: J.append((z,s,w,int(g),f));L.append((g,'替補',k+'>'+x,n+1,i))
bat();print(len(J),flush=True);R=M.batch(J,40,1_110_000_000 if mode=='A' else 1_120_000_000);o={l:r[0]*2.5 for l,r in zip(L,R)}
for g in GS:
    print(g,'原',o[g,'現用','',0,0])
    for i in(0,)+NEW3:
        v=sorted([(x,(lab(l[2]) if '>' not in l[2] else lab(l[2].split('>')[0])+'換'+M.CARDS[l[2].split('>')[1]]['tw']),l[3],'同位原銘文',o[l[:4]+(0,)]) for l,x in o.items() if l[0]==g and l[4]==i and l[1]!='現用'],key=lambda a:-a[0])[:3]
        print('   ',I.get(i,'原銘文'),v)
json.dump([(l,x,j[0]) for (l,x),j in zip(o.items(),J)],open(f'outputs/phone-native/diag79/li2{mode}.json','w'));bat()
