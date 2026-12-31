"""fw.py 場景 種子,… '隊伍|兵法|起始' ：每場印總傷與第 7～10 回合摘要，找崩盤原因"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
for L in ARG[2:]:
    line,sn,g=L.split('|');a=T31(line);print('##',' '.join(full(i) for i in a),sn,g,'統率',cost(a),flush=True)
    for sd in [int(x) for x in ARG[1].split(',')]:
        H,S_,last=tr(ARG[0],a,sd,SIDN[sn],int(g),None,99,out=lambda *x:None);o=[]
        for h in H:
            u=(h['turn_internal']+1)//2;d,p=h['players']['down'],h['players']['up']
            if u in(7,8,9,10): o.append(f"R{u}{'我' if h['current_side']=='up' else '敵'} 牆{d['wall_hp']} "+' '.join(('王' if c['card_id']==597 and c['hp']>1e7 else '王1' if c['card_id']==597 else TG.name(c['card_id'])[-2:]+f"{c['hp']/1e3:.0f}k") for c in d['field'])+' ‖ '+' '.join(('王' if c['card_id']==597 else TG.name(c['card_id'])[-2:]+f"{c['hp']/1e3:.0f}k") for c in p['field']))
        tot=sum(x[1] for x in S_.values());print(f' 種{sd} {tot/1e4:.0f}萬 R{(last["turn_internal"]+1)//2} | '+' | '.join(o),flush=True)
