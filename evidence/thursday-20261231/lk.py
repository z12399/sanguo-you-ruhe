"""lk.py 場景 種子,… '隊伍|兵法|起始' … ：只跑到第 8 回合，列敵方非王卡每回合血量"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
import time
for L in ARG[2:]:
    line,sn,g=L.split('|');a=T31(line);print('##',' '.join(full(i) for i in a),sn,g,'統率',cost(a),flush=True)
    for sd in [int(x) for x in ARG[1].split(',')]:
        z=time.time();H,S_,last=tr(ARG[0],a,sd,SIDN[sn],int(g),None,16,out=lambda *x:None);o=[]
        for h in H:
            u=(h['turn_internal']+1)//2;p=h['players']['up']
            if u<=8: o.append(f"R{u}{'我' if h['current_side']=='up' else '敵'} "+(' '.join(('王' if c['card_id']==597 else TG.name(c['card_id'])[-2:]+f"{c['hp']/1e3:.1f}k") for c in p['field']) or '空'))
        print(f' 種{sd} {time.time()-z:.1f}s '+' | '.join(o),flush=True)
