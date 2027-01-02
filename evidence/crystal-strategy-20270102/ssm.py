"""ssm.py n 關：闖天關第 150 關後 26 組敵陣，網站隊只換兵法（修葺／禁言／繳械／封印 Lv60 × 第 3～6 回合起）"""
import sys,os,json
os.chdir('E:/sanguo-you-ruhe');sys.path.insert(0,'outputs/th31/w0102')
from eng import *
NM={'雷暴':1,'援兵':2,'石膚':3,'破魔':4,'鼓舞':5,'骨刺':6,'爆破':7,'復生':8,'毀滅':9,'術鏡':10,'淨化':11,'修葺':12,'禁言':13,'繳械':14,'封印':15}
def main():
    n,fl=int(sys.argv[1]),int(sys.argv[2]);g=[x for x in json.load(open('outputs/th31/w0102/sm.json',encoding='utf8'))['groups'] if x['from']==150];F=f'outputs/th31/w0102/ssm-{fl}.json'
    D=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
    for x in g:
        if x['id'] in D: continue
        m=x['main'];t=[find(c['name'],c['ins'],c['star']) for c in m['team']];V=[(NM[m['strategy']],m['gate'])]+[(s,h) for s in(12,13,14,15) for h in(3,4,5,6)]
        R=sim([(t,s,h,x['id'],fl) for s,h in V],n,760000000+int(x['id'])*1000);I={v:k for k,v in NM.items()}
        D[x['id']]=dict(name=x['name'],n=n,own=f"{m['strategy']}{m['gate']}",rate={f'{I[s]}{h}':r for (s,h),r in zip(V,R)});json.dump(D,open(F,'w',encoding='utf8'),ensure_ascii=False)
        print(x['id'],x['name'],D[x['id']]['own'],f'{R[0]:.0f}',' '.join(f'{I[s]}{h}:{r-R[0]:+.0f}' for (s,h),r in zip(V[1:],R[1:])),flush=True)
if __name__=='__main__': main()
