"""fz.py 看誰 '隊伍|兵法|起始' … ：某張卡第 8 回合後在場回合數、我方王數、總傷來源"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
w=t2s(ARG[0])
for L in ARG[1:]:
    line,sn,g=L.split('|');a=T31(line);print('##',' '.join(full(i) for i in a),sn,g,'統率',cost(a),'合法' if ok('1003',a) else '不合法',flush=True)
    for sd in (1,2,3):
        H,S_,last=tr('1003',a,sd,SIDN[sn],int(g),None,99,out=lambda *x:None);on={};M={};wl={};E={}
        for h in H:
            u=(h['turn_internal']+1)//2;d=h['players']['down']
            if h['current_side']!='up': continue
            for c in d['field']:
                if t2s(TG.name(c['card_id']))==w: on[u]=(c['hp'],c['attack'])
            M[u]=sum(c['card_id']==597 and c['hp']>1e7 for c in d['field']);wl[u]=d['wall_hp'];E[u]=max([c['attack'] for c in h['players']['up']['field']] or [0])
        tot=sum(x[1] for x in S_.values());end=(last['turn_internal']+1)//2
        print(f' 種{sd} 總{tot/1e4:.0f}萬 結束R{end}',w,'在場',' '.join(f'R{u}:{hp}/{at}' for u,(hp,at) in on.items() if u>=7)[:150],'｜複製王數',' '.join(f'R{u}:{M[u]}' for u in sorted(M) if u in(8,9,10,12,20)),'牆',{u:wl[u] for u in (8,9,10,12) if u in wl},'敵攻',E.get(12) or E.get(end),'｜',' '.join(f'{k_} {v/1e4:.0f}' for k_,(n,v) in sorted(S_.items(),key=lambda x:-x[1][1])[:5]),flush=True)
