from tr import *
b=T.engine(); cold=b.checkpoint(); f=1
a,n=int(sys.argv[1]),int(sys.argv[2])
for sd in range(a,a+n):
    if not f:
        b.restore(cold)
        for l in(b.skill_emissions,b.damage_entries,b.strategy_emissions): l.clear()
    f=0
    r=play(b,V['沙冥陳祝'],sd)
    def at(u):
        for c in r['rnd'].get(u,{'players':{'up':{'field':[]}}})['players']['up']['field']:
            if c['card_id']==595: return c['attack']
    print(sd,'王終血傷害萬',round((1e9-r['bhp'])/1e4),'結束',r['end'],'王攻',{u:at(u) for u in(6,7,8,9,10,12,15,20,25)},flush=True)
