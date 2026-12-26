"""新種子複驗。用法 zg5.py main|star|ins 場數 [種子起點]"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgh.py',encoding='utf8').read())
import subprocess
W,N=sys.argv[1],int(sys.argv[2]);ST=int(sys.argv[3]) if len(sys.argv)>3 else 130_000_000
ZG=one('诸葛果');ZM=ins(ZG,'明王!');L2=one('鲁肃',inscription=2263);F4=one('法正');F5=star(F4,5)
T5=lambda x,pad=PAD:[WP,x,ZK,L2,LK]+pad
T1=lambda x,pad=PAD:[x,WP,ZK,L2,LK]+pad
fi=lambda v,s:star(hyp(F4,v,None),s)
nv=lambda n,r:next(v for v in rare if t2s(S.get(v) or '')==t2s(n) and rare[v]==r and v not in conf[80])
lv=int(re.search(r'level: (\d+)',subprocess.run(['adb','-s',os.environ['SG_PHONE'],'shell','dumpsys battery'],capture_output=True,text=True).stdout).group(1));assert lv>30,('電量',lv)
if W=='main': G=[('現用隊（王平,孫尚香,恪,魯多重,抗）',B),('法正4★藍瞳',T5(F4)),('諸葛果1★推拿',T5(ZG)),('法正5★藍瞳',T5(F5))]
if W=='star': G=[('法正4★藍瞳',T5(F4))]+[(f'果{s}★推拿 第2',T5(star(ZG,s))) for s in(1,2,3,4,5)]+[(f'果{s}★明王 第1',T1(star(ZM,s))) for s in(1,2,3,4,5)]
if W=='ins': G=[(f'法正{s}★ {n} {r}階',T5(fi(nv(n,r),s))) for s in(4,5) for n,r in [x.split(':') for x in sys.argv[4].split(',')] for r in [int(r)]]
R=run('5'+W+(str(ST) if W!='main' else ''),G,N,ST);b=R[0][1];print('##',W,'電量',lv,'種子',ST,'起',N,'場')
for (n,a),(_,v,e) in zip(G,R):
    d=[x-y for x,y in zip(v,b)];print(line(n,v),f'｜對第一列 {statistics.mean(d)/1e4:+.1f} ±{1.96*statistics.stdev(d)/N**.5/1e4 if any(d) else 0:.1f}｜勝第一列 {sum(x>0 for x in d)/N:.0%}｜統率 {sum(cards[i]["cost"] for i in a)}',flush=True)
