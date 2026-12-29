"""逐場追蹤：某卡第一次上場的內部回合、上場次數、上場那一刻敵方場上少幾張、敵方血量少多少。why_cnt.py 敵陣 配置json 卡id 種子起 場數"""
import sys,os,json,io,contextlib
g,cfg,card,s0,n=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
src=open('outputs/phone-native/inv/why_tr.py',encoding='utf-8').read()
head,rest=src.split("t,s,w=cfg;",1);setup,tail=rest.split("last=None;",1)
sys.argv=['x',str(g),str(s0),'180',cfg];exec(head)
F0=[];YJ=[];CT=[];EV=[];WIN=0
for seed in range(s0,s0+n):
    exec("t,s,w=cfg;"+setup)
    S=B.run(max_steps=20000)['snapshots'];pr=0;first=None;c=0;pe=None
    for x in S:
        d=[k for k in x['players']['down']['field'] if k['card_id']==card];u=x['players']['up']['field']
        if len(d)>pr:
            c+=1;first=first if first is not None else x['turn_internal'];i=S.index(x);before=S[i-1]['players']['up'];after=S[min(i+1,len(S)-1)]['players']['up']
            T=x['turn_internal'];z=[q for q in S if q['turn_internal']==T][-1]['players']['up']
            YJ.append(any(k['card_id']==next(a for a,b in G.NAME.items() if b=='于吉' and a<400) for k in x['players']['down']['field']));EV.append((len(before['field']),len(z['field']),sum(k['hp'] for k in before['field']),sum(k['hp'] for k in z['field'])))
        pr=len(d)
    F0.append(first);CT.append(c);WIN+=bool(S[-1]['player_down_win'])
ok=[f for f in F0 if f is not None]
print(json.dumps({'敵陣':g,'卡':G.NAME[card],'場':n,'勝':WIN,'沒上場過':len(F0)-len(ok),'首次上場內部回合中位':sorted(ok)[len(ok)//2] if ok else None,'于吉在場':YJ,'每場上場次數':round(sum(CT)/n,2),'上場當回合敵方場上卡 前→後':[round(sum(e[i] for e in EV)/max(1,len(EV)),2) for i in (0,1)],'敵方場上總血 前→後':[round(sum(e[i] for e in EV)/max(1,len(EV))) for i in (2,3)]},ensure_ascii=False))
