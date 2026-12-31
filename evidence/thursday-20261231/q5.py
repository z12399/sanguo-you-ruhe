exec(open('E:/sanguo-you-ruhe/outputs/th31/tr31.py',encoding='utf8').read().split('\nif __name__==')[0])
LN=ARG[1:];SD=[int(x) for x in ARG[0].split(',')]
for line in LN:
    for sd in SD:
        print('##',line,sd)
        H,S_,last=tr('1003',T31(line),sd,SIDN['骨刺'],4,None,99,out=lambda *x:None)
        for h in H:
            u=(h['turn_internal']+1)//2;p=h['players']
            if 4<=u<=12: print(f"R{u}{h['current_side']}",p['down']['wall_hp'],' '.join(f"{TG.name(c['card_id'])[-2:]}{c['hp']}/{c['attack']}" for c in p['down']['field']),'手',[TG.name(c['card_id'])[-2:] for c in p['down']['hand']],'庫',len(p['down']['deck']),'‖',' '.join(f"{TG.name(c['card_id'])[-2:]}{c['hp'] if c['hp']<1e7 else '∞'}/{c['attack']}" for c in p['up']['field']))
