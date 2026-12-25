"""程昱 5★70 在 14 場魔王邪神：每格換入、每個位置，無銘文與神速，48 場。用法 sg5.py 場景…"""
import sys;SS=sys.argv[1:];sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
for t in SS:
    b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];L=['原隊']
    for n,v in (('無',0),('神速',insid[norm('神速')])):
        j=cy(v,5,70)
        for q in range(len(b)):
            r=b[:q]+b[q+1:]
            for p in range(len(r)+1):
                a=r[:p]+[j]+r[p:]
                if valid(a): A.append(a);L.append(f'{n} 換{nmi(b[q])}→{p+1}')
        if len(b)<8:
            for p in range(len(b)+1):
                a=b[:p]+[j]+b[p:]
                if valid(a): A.append(a);L.append(f'{n} 加入→{p+1}')
    R=go('g5'+t,t,A,48,61000000+1000*int(t));m=[statistics.mean(v) for _,v,_ in R]
    z=sorted(zip(m,L),reverse=True)[:6]
    print('##',t,l['name'],l['strategy']['name'],gate,f'{len(A)}組 原隊 {m[0]/1e4:.1f}｜'+'｜'.join(f'{100*(x/m[0]-1):+.0f}% {la}' for x,la in z),flush=True)
    json.dump([[la,x] for la,x in zip(L,m)],open(f'sg5-{t}.json','w',encoding='utf8'),ensure_ascii=False)
