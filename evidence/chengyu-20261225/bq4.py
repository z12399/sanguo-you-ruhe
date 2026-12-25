"""週日邪神：法正 4★／5★ 換孫尚香，每個位置，加對照「直接拿掉孫尚香」，新種子。用法 bq4.py 場數"""
import sys;N=int(sys.argv[1]);sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
t='1101';b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
r=b[1:];A=[b,r];L=['原隊','拿掉孫尚香']
for n in ('法正4','法正5'):
    j=cand(n,*C4[n],0)
    for p in (0,1,2,3):
        a=r[:p]+[j]+r[p:]
        if valid(a): A.append(a);L.append(f'{n}→{p+1}')
R=go('d'+t,t,A,N,99_000_000)
for (_,v,_),n in zip(R,L):
    q=sorted(v);print(f'{n}  平均 {statistics.mean(v)/1e4:.1f} 萬 ±{1.96*statistics.stdev(v)/len(v)**.5/1e4:.1f}｜P10 {q[len(q)//10]/1e4:.0f}｜中位 {statistics.median(v)/1e4:.0f}｜P90 {q[len(q)*9//10]/1e4:.0f}｜低於 100 萬 {sum(x<1e6 for x in v)/len(v):.0%}',flush=True)
