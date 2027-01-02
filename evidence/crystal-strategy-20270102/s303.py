"""闖天關 303 呂布：修葺等級階梯（新種子）；關 165／175／185"""
import sys,os,json
os.chdir('E:/sanguo-you-ruhe');sys.path.insert(0,'outputs/th31/w0102')
from ssm import *
def main():
    x=next(x for x in json.load(open('outputs/th31/w0102/sm.json',encoding='utf8'))['groups'] if x['from']==150 and str(x['id'])=='303');m=x['main'];t=[find(c['name'],c['ins'],c['star']) for c in m['team']]
    V=[(NM[m['strategy']],m['gate'],60)]+[(12,5,l) for l in(20,30,40,50,60)];n=300;O={}
    for fl in(165,175,185):
        R=sim([(t,s,h,x['id'],fl,45000,l) for s,h,l in V],n,771000000+fl);O[fl]=R;print(fl,f"{m['strategy']}{m['gate']} {R[0]:.0f}",' '.join(f'修葺{l}級:{r:.0f}' for (_,_,l),r in zip(V[1:],R[1:])),flush=True)
    json.dump(O,open('outputs/th31/w0102/s303.json','w'))
if __name__=='__main__': main()
