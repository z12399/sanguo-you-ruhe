"""朱然銘文比較：7 組有苗頭的隊，同種子每格 60 場。"""
from zr1 import *
import re
a=json.load(open('outputs/phone-native/diag79/zr1.json'));b=json.load(open('outputs/phone-native/diag79/zr2.json'))
ok={i:n for i,n in json.load(open('outputs/phone-native/diag79/zr_conf.json',encoding='utf-8'))['ok']}
I=[2200,2201,2164,2205,2212,2241,2208,2211,2054,2064,2144,2169,2174,2221,2199,2246,2245,2266,2258,2253,2247,2248,2249,2250,2244,2256,2257,2255,2215,2260,1999,1998,2079,2094,2114,2209,2202]
B=[('301',b['301'][0],120),('303',b['303'][0],120),('207',a['207'][0],150),('111',a['111'][0],150),('200',a['200'][0],150),('300',a['300'][0],150),('306',a['306'][0],150)]
for i in I: assert i in ok,i; M.CARDS[f'Z{i}']=zr(i)
x=zr(0);x['cost']=21;M.CARDS['Z0']=x
J=[([f'Z{i}' if z=='ZR' else z for z in j[0]],j[1],j[2],int(g),f) for i in [0]+I for g,j,f in B]
R=M.batch(J,60,985_000_000);rows=[]
for n,i in enumerate([0]+I):
    v=[round(R[n*7+k][0]/.6) for k in range(7)];rows.append((sum(v)/7,ok.get(i,'無'),i,v))
print([g for g,_,_ in B])
for r in sorted(rows,reverse=True): print(round(r[0],1),*r[1:])
json.dump(rows,open('outputs/phone-native/diag79/zr3.json','w'))
