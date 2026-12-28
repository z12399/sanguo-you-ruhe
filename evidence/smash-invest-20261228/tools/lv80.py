"""升 80：單張複驗，再取單張最好的 S 卡做兩張／三張組合複驗。"""
import subprocess,sys,json,re
from up import *
from up3 import show
P='outputs/phone-native/inv/';UP=P+'up.json'
def conf(n):
    r=subprocess.run([sys.executable,P+'conf.py',*n],capture_output=True,text=True,encoding='utf-8');print(r.stdout,r.stderr[-500:],flush=True)
    return {l.split('｜')[0]:float(re.search(r'（([+-][\d.]+)）',l)[1]) for l in r.stdout.splitlines() if '（' in l and '｜' in l and '基準' not in l}
if __name__=='__main__':
    INS=dict(左慈='幻化',于吉='豪氣',沙摩柯='冥陣',甄姬='悟法',徐庶='神速',王越='重生5',鮑三娘='緩速',董襲='神速',鞠義='衛道',曹仁='冥陣',陳武='城主')
    s=conf([f'{n}→80' for n in INS]);S=sorted((n for n in INS if n not in('鮑三娘','陳武')),key=lambda n:-s.get(n+'→80',-9))
    print('S卡排序',S,flush=True);D=json.load(open(UP,encoding='utf-8'));N_=[]
    for T in (S[:2],S[:3]):
        m='＋'.join(T)+'→80';N_.append(m)
        if m not in D:
            J=jobs(('T',multi([(n,INS[n],dict(lv=80)) for n in T])));D[m]=[[list(j[0]),*j[1:],x] for j,x in zip(J,sim(J,N,SD))];json.dump(D,open(UP,'w',encoding='utf-8'),ensure_ascii=False)
        show(D,m)
    conf(N_)
