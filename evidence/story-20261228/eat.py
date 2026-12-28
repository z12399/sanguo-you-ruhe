"""統計童淵貪狼吃到誰與勝負：python eat.py 追蹤輸出資料夾（tr.py 以種子 920000000 起、事件 1-6、到第 6 回合，分成 e0～e5.txt）。"""
import json,re,sys,glob,collections
sys.stdout.reconfigure(encoding='utf8')
R={x['index']-4096:x for x in map(json.loads,open('E:/sanguo-you-ruhe/outputs/claude-nanhua-1228/v2/rows.jsonl')) if 4096<=x['index']<8192}
C=collections.defaultdict(lambda:[0,0])
for f in glob.glob(sys.argv[1]+'/e[0-5].txt'):
    for b in open(f,encoding='utf8').read().split('===== ')[1:]:
        i=int(b[:9])-920000000; x=R[i]; w=bool(x['down_win'] and x['cond'] and sum(x['up_dhf'])==0)
        g=re.findall(r'我童渊:贪狼!([^\n]*)',b); e=re.findall(r'→我(\S+?)-\d+\(',' '.join(g))
        k=','.join(e) or ('發動沒吃到' if g else '沒發動'); C[k][0]+=1; C[k][1]+=w
for k,v in C.items(): print(k,v)
