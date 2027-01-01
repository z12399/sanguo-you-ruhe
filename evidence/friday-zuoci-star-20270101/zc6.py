"""zc6.py：晚場王越銘文全掃。左慈 1★／5★ 各一輪；第一輪 512 場，前 12＋法傷類再 2048 場新種子"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
import copy
_ww=json.load(open(OUTD+'sw-fin14.json',encoding='utf8'))[0];a=[x[0] for x in _ww['team']];cards[224]['card'].update(level=70,hp=0.,attack=0.)
q=next(j for j,i in enumerate(a) if '王越' in full(i));wy=a[q];m=mult('1014',a)
c=copy.copy(k(197));c.update(stars=5,hp=0.,attack=0.);cards[93000005]=dict(cards[197],card=c)
s2t=opencc.OpenCC('s2t').convert
L=[v for v in rare if rare[v] in(5,6) and S.get(v) and v not in conf[k(wy)['id']]]
CND=[]
for v in L:
    x=a[:q]+[hyp(wy,v)]+a[q+1:]
    if sum(cards[i]['cost'] for i in x)<=166: CND.append((s2t(S[v]),rare[v],x))
print('可裝',len(CND),'衝突',sorted(s2t(S[v]) for v in rare if v in conf[k(wy)['id']] and S.get(v)),flush=True)
if ARG[0]=='dry': print(' '.join(f'{n}({r})' for n,r,_ in CND));sys.exit()
five=ARG[0]=='5'
fx=lambda x:[93000005 if i==197 else i for i in x] if five else x
T=[fx(a)]+[fx(x) for _,_,x in CND]
n1=int(ARG[1]);R=sim(f'zc6_{ARG[0]}_a','1014',T,n1,655000000,8,3)
o=sorted(range(1,len(T)),key=lambda j:-statistics.mean(R[j]))
b0=statistics.mean(R[0]);print('第一輪',' '.join(f'{CND[j-1][0]}{(statistics.mean(R[j])/b0-1)*100:+.0f}%' for j in o),flush=True)
KEY=[j for j in o[:10]]+[j for j in o[10:] if any(z in CND[j-1][0] for z in ('天雷','雷咒5','火咒5','法傷','不屈','豪氣'))]
V=[T[0]]+[T[j] for j in KEY];R=sim(f'zc6_{ARG[0]}_b','1014',V,2048,656000000,8,3)
B=R[0];M=statistics.mean(B);print(f'重生5 現用 {M*m/100:.0f}分 中位 {statistics.median(B)*m/100:.0f}')
for j,v in sorted(zip(KEY,R[1:]),key=lambda z:-statistics.mean(z[1])):
    d=[x-y for x,y in zip(v,B)];print(f'{CND[j-1][0]}（{CND[j-1][1]}階） {statistics.mean(v)*m/100:.0f}分 {statistics.mean(d)/M*100:+.1f}% ±{1.96*statistics.stdev(d)/len(d)**.5/M*100:.1f} 中位 {statistics.median(v)*m/100:.0f}',flush=True)
