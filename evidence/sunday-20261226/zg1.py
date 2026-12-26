"""諸葛果各星級（推拿5／明王!）放進現用隊與舊蜀國隊；法正 5★ 對照。用法 zg1.py 場數"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgh.py',encoding='utf8').read())
N=int(sys.argv[1]);ZG=one('诸葛果');ZM=ins(ZG,'明王!');L2=one('鲁肃',inscription=2263);FZ=one('法正')
G=[('現用隊',B),('孫尚香第1',[SSX,WP]+B[2:])]
for s in(1,2,3,4,5):
    for nm_,z in(('明王',star(ZM,s)),('推拿',star(ZG,s))):
        if nm_=='推拿' and s not in(1,5): continue
        G+=[(f'果{s}{nm_} 王平,果,恪,魯多重,抗',[WP,z,ZK,LS,LK]+PAD),(f'果{s}{nm_} 王平,果,恪,魯蜀緣,抗',[WP,z,ZK,L2,LK]+PAD),
            (f'果{s}{nm_} 果,王平,恪,魯蜀緣,抗',[z,WP,ZK,L2,LK]+PAD),(f'果{s}{nm_} 果,王平,抗,恪,魯蜀緣',[z,WP,LK,ZK,L2]+PAD),(f'果{s}{nm_} 王平,果,抗,恪,魯蜀緣',[WP,z,LK,ZK,L2]+PAD)]
R=run('1',G,N,120_000_000);z=sorted(((statistics.mean(v),n) for (n,_),(_,v,_) in zip(G,R)),reverse=True)
for x,n in z: print(f'{x/1e4:7.0f} {n}')
