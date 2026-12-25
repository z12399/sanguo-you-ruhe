"""宋朝隊配低等級程昱（攻擊低，不會先被吃）：5★，等級 1／30／50，每格換入每個位置，32 場。用法 sg8.py 場景…"""
import sys;_ar=sys.argv[1:];sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
EV={1:0,20:1,30:2,40:3,50:4,60:5,70:5}
def cyl(v,star,lv):
    j=95000000+v*1000+star*100+lv
    if j not in cards:
        z=cards[cy(v,star,70)];cards[j]=dict(z,card=dict(z['card'],level=lv,evolve=EV[lv],hp=0.,attack=0.))
    return j
if not globals().get('NORUN'):
    for zt in _ar:
        t=zt;b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];L=['原隊']
        for lv in (1,30,50):
            j=cyl(0,5,lv)
            for q in range(len(b)):
                r=b[:q]+b[q+1:]
                for p in range(len(r)+1):
                    a=r[:p]+[j]+r[p:]
                    if valid(a): A.append(a);L.append(f'Lv{lv} 換{nmi(b[q])}→{p+1}')
            if len(b)<8:
                for p in range(len(b)+1):
                    a=b[:p]+[j]+b[p:]
                    if valid(a): A.append(a);L.append(f'Lv{lv} 加入→{p+1}')
        R=go('g8'+t,t,A,32,130_000_000);m=[statistics.mean(v) for _,v,_ in R];z=sorted(zip(m,L),reverse=True)[:9]
        print('##',t,[nmi(i) for i in b],f'{len(A)}組 原隊 {m[0]/1e4:.1f}｜'+'｜'.join(f'{100*(x/m[0]-1):+.0f}% {la}' for x,la in z),flush=True)
