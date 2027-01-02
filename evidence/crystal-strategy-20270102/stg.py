"""stg.py n 場景…：現用隊只換兵法。12～15 號 Lv60 × 第 3～6 回合起，同種子"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib02.py',encoding='utf8').read())
n=int(ARG[0]);F=OUT31+'w0102/stg.json'
for t in ARG[1:]:
    D=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
    if t in D and D[t]['n']>=n: continue
    a,s,g=site(t);V=[(a,s,g,60)]+[(a,q,h,60) for q in(12,13,14,15) for h in(3,4,5,6)];t0=time.time();R=mrun(t,V,n,750000000+int(t)*1000)
    D=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
    D[t]=dict(n=n,m=mult(t,a),team=[full(i) for i in a],V=[[INV[x[1]],x[2],x[3]] for x in V],v=R);json.dump(D,open(F,'w',encoding='utf8'),ensure_ascii=False)
    b=R[0];print('##',t,INV[s],g,round(st.mean(b)*mult(t,a)/100),f'{time.time()-t0:.0f}秒',' '.join(f"{INV[x[1]]}{x[2]}:{cmp_(v,b)[0]:+.0f}" for x,v in zip(V[1:],R[1:])),flush=True)
