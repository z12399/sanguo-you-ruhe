"""前五張全排列。用法 zg2.py 場數 組…（g1t 果1★推拿、g1m 果1★明王、f5 法正5★藍瞳、g5m 果5★明王）"""
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/zgh.py',encoding='utf8').read())
import itertools,subprocess
N=int(sys.argv[1]);ZG=one('诸葛果');ZM=ins(ZG,'明王!');L2=one('鲁肃',inscription=2263);FZ=one('法正')
K={'g1t':ZG,'g1m':ZM,'g3m':star(ZM,3),'g5m':star(ZM,5),'f5':star(FZ,5)}
for q in sys.argv[2:]:
    lv=int(re.search(r'level: (\d+)',subprocess.run(['adb','-s',os.environ['SG_PHONE'],'shell','dumpsys battery'],capture_output=True,text=True).stdout).group(1));assert lv>30,('電量',lv)
    five=[WP,K[q],ZK,L2,LK];nn={WP:'王平',K[q]:q,ZK:'恪',L2:'魯蜀',LK:'抗'}
    G=[(','.join(nn[i] for i in p),list(p)+PAD) for p in itertools.permutations(five)]
    R=run('2'+q,G,N,121_000_000);z=sorted(((statistics.mean(v),sorted(v)[len(v)//10],n) for (n,_),(_,v,_) in zip(G,R)),reverse=True)
    print('##',q,'電量',lv);[print(f'{x/1e4:7.0f} P10 {y/1e4:6.0f} {n}') for x,y,n in z[:14]]
    sys.stdout.flush()
