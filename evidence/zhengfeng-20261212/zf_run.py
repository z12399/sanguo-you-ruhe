# 用法: python zf_run.py 路線卡x 起始關 結束關 前綴 ；從主畫面進爭鋒該路線，逐關找節點→打
import subprocess,sys
from findnode import find
D='E:/sanguo-you-ruhe-local/shots-20261211/'
def g(*a): subprocess.run(['sh',D+'g.sh',*map(str,a)],stdout=subprocess.DEVNULL)
rx,s0,s1,pre=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
for st in range(s0,s1+1):
    for i in range(6): g('swipe',270,800,270,300,400)
    for i in range(10):
        g('shot'); sc,x,y=find(D+'v.jpg')
        if sc>=10 and 230<y<800: break
        g('swipe',270,400,270,650,600)
    if sc<10: print(st,'找不到節點',sc); break
    out=subprocess.run(['python',D+'zf_fight.py',str(x),str(y-20),f'{pre}{st}'],capture_output=True,text=True,cwd=D).stdout.strip()
    print(st,(x,y),out,flush=True)
    if '大退' in out or 'timeout' in out: break
