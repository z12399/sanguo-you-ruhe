import sys; from tr import *
b=T.engine(); cold=b.checkpoint(); first=True; acc={}
sds=range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3]))
for n in sys.argv[1].split(','):
    a=acc.setdefault(n,[])
    for sd in sds:
        if not first:
            b.restore(cold)
            for l in(b.skill_emissions,b.damage_entries,b.strategy_emissions): l.clear()
        first=False; r=play(b,V[n],sd); L=r['log']
        up=lambda c:min([u for u,s,w,x,z,o in L if s=='down' and w=='上' and x==c],default=None)
        dn=lambda c:min([u for u,s,w,x,z,o in L if s=='down' and w=='離場' and x==c],default=None)
        rev=[(u,x) for u,s,w,x,z,o in L if s=='up' and w=='上' and o and o[1]=='grave']
        kills=sum(1 for u,s,w,x,z,o in L if s=='up' and w=='離場')
        # 滿血回場：場上敵方正本（hp>5000）的孟獲祝融朵思兀突骨，死過之後再出現
        back=[]; died=set(); prev=set()
        for u in sorted(r['rnd']):
            q=r['rnd'][u]['players']['up']; now={c['native_instance'] for c in q['field']}
            for c in q['field']:
                if c['native_instance'] not in prev and c['card_id'] in died and c['card_id'] in(31,47,50,40) and c['hp']>=6000: back.append((u,nm(c['card_id'])))
            prev=now
            for c in q['grave']: died.add(c['card_id'])
        print('  ',n,sd,'回場',back,'王扣',1000000000-r['bhp'],flush=True)
        atk=next((c['attack'] for c in r['rnd'].get(20,{'players':{'down':{'field':[]}}})['players']['down']['field'] if c['card_id']==153),0)
        ls=sum(v[1] for k,v in r['src'].items() if '洛神' in k); pu=sum(v[1] for k,v in r['src'].items() if k=='普攻')
        fourth='陈宫' if '陳' in n else '华佗'
        a.append((up('甄姬') or 99,up(fourth),dn(fourth) or 99,len(back),atk,ls,pu,1e9-r['bhp'],up('祝融'),up('孟获')))
    m=lambda i:sorted(x[i] for x in a)[len(a)//2]
    print(n,len(a),'甄姬上場中位',m(0),'第4張上',m(1),'第4張亡中位',m(2),'敵將滿血回場均',round(sum(x[3] for x in a)/len(a),2),'R20董攻均',round(sum(x[4] for x in a)/len(a)),'洛神均',round(sum(x[5] for x in a)/len(a)),'普攻均',round(sum(x[6] for x in a)/len(a)),'王扣均',round(sum(x[7] for x in a)/len(a)),'祝上',m(8),'孟上',m(9),flush=True)
