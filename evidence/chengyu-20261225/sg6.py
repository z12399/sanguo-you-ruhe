"""魔王有反應的場次：程昱 1～5★ 逐星，新種子。用法 sg6.py 場景 場數 被換卡 位置 銘文[,銘文]"""
import sys;_ar=sys.argv[1:];sys.argv=["x","48"]
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
zt,zn,zq,zp,zi=_ar[0],int(_ar[1]),_ar[2],int(_ar[3]),_ar[4].split(',');t=zt
b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
q=[t2s(nmi(i)) for i in b].index(t2s(zq));r=b[:q]+b[q+1:];A=[b,r];L=['原隊','拿掉'+zq]
for i in zi:
    for s in (1,2,3,4,5):
        j=cy(0 if i=='無' else insid[norm(i)],s,70);a=r[:zp-1]+[j]+r[zp-1:]
        if valid(a): A.append(a);L.append(f'{s}★{i}')
R=go(f's6{t}{zq}{zp}',t,A,zn,120_000_000);m0=None
print('##',t,l['name'],f'換{zq}→{zp}',zn,'場')
for (_,v,_),n in zip(R,L):
    x=statistics.mean(v);m0=m0 or x;print(f'  {n} {x/1e4:.1f} ±{1.96*statistics.stdev(v)/len(v)**.5/1e4:.1f}（{100*(x/m0-1):+.1f}%）',flush=True)
