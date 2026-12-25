"""補初篩沒試的位置：程昱 1★70（無銘文、神速）、法正 5★70 藍瞳，逐格換入其餘位置，48 場。用法 bq5.py 場景…"""
import sys;SS=sys.argv[1:];sys.argv=['x','48']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
SHEN=insid[norm('神速')]
for t in SS:
    b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];L=['原隊'];names=[t2s(nmi(i)) for i in b]
    for n,j in (('程昱無',cand('程昱',1,70,0)),('程昱神速',cand('程昱',1,70,SHEN)),('法正5',cand('法正5',5,70,0))):
        for q in range(len(b)):
            if n=='法正5' and '法正' in names and names[q]!='法正': continue
            r=b[:q]+b[q+1:]
            for p in range(len(r)+1):
                if n!='程昱神速' and p in {q,1,4,len(r)}: continue
                a=r[:p]+[j]+r[p:]
                if valid(a): A.append(a);L.append(f'{n} 換{nmi(b[q])}→{p+1}')
    R=go('e'+t,t,A,48,61000000+1000*int(t));m=[statistics.mean(v) for _,v,_ in R]
    print('##',t,l['name'],f'{len(A)}組 原隊 {m[0]/1e4:.1f}')
    for n in ('程昱無','程昱神速','法正5'):
        z=sorted([(x,la) for x,la in zip(m,L) if la.startswith(n)],reverse=True)[:3];print('  ',n,'｜'.join(f'{100*(x/m[0]-1):+.0f}% {la[len(n)+1:]}' for x,la in z),flush=True)
