"""單一難關重新找隊：python s8.py 敵陣 關；所有現用隊與新改良隊 × 多種兵法當起點，前三個不同起點各自改良。"""
import sys
g,F=int(sys.argv[1]),int(sys.argv[2]);sys.argv=[sys.argv[0],'0','150']
exec(open('outputs/phone-native/diag79/s6.py',encoding='utf-8').read().split('out={}')[0].replace("P=[]\n","""for x in M.CARDS.values():
    if x['tw']=='沙摩柯' and x['ins_tw']=='冥陣': x['card']['level']=77
P=[]
""",1))
import glob
for f in glob.glob('outputs/phone-native/diag79/s[67]*.json'):
    for v in json.load(open(f,encoding='utf-8')).values():
        for y in v[:2]:
            t=[inv[z.replace('沙摩柯 1★70','沙摩柯 1★77')] for z in y[4]]
            if t not in [x[0] for x in TE]: TE.append((t,y[2],y[3]))
T=[]
for t,_,_ in TE:
    if t not in T:T.append(t)
sd=2_000_000_000-g*100_000;bat();t0=time.time()
J=[(t,s,w) for t in T for s,w in((8,5),(5,5),(8,4),(5,3),(3,5),(11,5))]
r=B([(*j,g,F) for j in J],60,sd);o=sorted(range(len(J)),key=lambda i:-r[i]);st=[]
for i in o:
    if all(len(set(J[i][0])&set(z[0]))<=6 for z in st): st.append(J[i])
    if len(st)==3:break
print(len(T),'隊起點',[round(r[J.index(z)]) for z in st],round(time.time()-t0),'秒',flush=True);C=[]
for z in st:
    cur=z
    for rd in range(3):
        L=[cur]+[(x,cur[1],cur[2]) for x in nb(cur[0])]
        r=B([(*j,g,F) for j in L],40,sd+2000+rd*1000);o=sorted(range(len(L)),key=lambda i:-r[i])[:12]
        L=[cur]+[L[i] for i in o if L[i]!=cur];r=B([(*j,g,F) for j in L],240,sd+8000+rd*1000);k=max(range(len(L)),key=lambda i:r[i])
        print('輪',rd,round(r[k],1),L[k][1:],'、'.join(lab(c) for c in L[k][0]),round(time.time()-t0),flush=True)
        if L[k]==cur:break
        cur=L[k]
    C.append(cur)
K=C+[(c[0],s,w) for c in C for s in(1,3,4,5,8,9,11) for w in(3,4,5) if (c[0],s,w) not in C]
r=B([(*j,g,F) for j in K],100,sd+30000);o=sorted(range(len(K)),key=lambda i:-r[i])[:5]
K=[K[i] for i in o]+[c for c in C if c not in [K[i] for i in o]];q=B([(*j,g,F) for j in K],500,sd+50000)
z=sorted([(round(q[i],1),0,K[i][1],K[i][2],[lab(k) for k in K[i][0]]) for i in range(len(K))],reverse=True)
json.dump({g:z},open(f'outputs/phone-native/diag79/s8-{g}.json','w',encoding='utf-8'),ensure_ascii=False)
print('== 複驗',g,F,round(time.time()-t0),'秒')
for x in z: print('  ',x[0],*x[2:4],'、'.join(x[4]),flush=True)
