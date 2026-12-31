"""f2.py i 場景 seed 場數 tag 種子glob 取幾隊 [額外隊…'隊|兵法|起始']：同種子決選（依卡名重建）"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import glob
def nf_(x):
    m=re.match(r'(.+?)(\d)★(\d+)(.*)$',x);return find(f'{m[1]}{m[2]}/{m[3]} {m[4]}')
def main_():
    i0,t,sd,n,tag,g,top=int(ARG[0]),ARG[1],int(ARG[2]),int(ARG[3]),ARG[4],ARG[5],int(ARG[6]);t0=time.time()
    E0=sorted(sum((json.load(open(f,encoding='utf8')) for x in g.split(',') if x!='-' for f in glob.glob(OUT31+x)),[]),key=lambda r:-r[0]);L=[];u=set()
    for r in E0:
        q=(tuple(r[6]),r[2],r[3])
        if q in u or len(L)>=top: continue
        u.add(q);L.append(([nf_(x) for x in r[6]],r[2],r[3]))
    for x in ARG[7:]: a,s,b=x.split('|');L.append((T31(a),SIDN[s],int(b)))
    assert all(ok(t,a) for a,_,_ in L)
    zid=k(find('左慈5'))['id'];R=rank(f'{tag}{i0}',t,L,n//4,sd+i0*(n//4))
    zi=lambda a:next((q+1 for q,j in enumerate(a) if k(j)['id']==zid),6)
    json.dump([(statistics.mean(r[4])*emul(t,r[1],zi(r[1]))/100,None,r[2],r[3],statistics.mean(r[4]),0,[full(j) for j in r[1]],0,list(r[4])) for r in R],open(OUT31+f'{tag}-{t}-{i0}.json','w',encoding='utf8'),ensure_ascii=False);print(f'{time.time()-t0:.0f}秒')
main_()
