"""魔董卓：電腦端單場摘要（手機讓給探地牢助手時用）。python pcdz.py '[[卡],兵法,起始]' 種子"""
from trdz import *
def play(b,t,seed):
    r=body(*t,seed,edit=edit); ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(r['playerinfodown']['card']),'up':[0]}, 'dialog_id':0,'random_position':0}
    src={'kind':'synthetic','description':'dz'}; p=b.parse_replay_json(r,excluded_fields=ex,input_source=src); b.initialize_from_replay(p['id'],route='battle_start',max_turns=80,boss_initialization=None,input_source=src)
    s=b.battle_snapshot(); q=s; ate='';log=[];pre=0;enter=0;hp=5e8;nh=0
    while not s['battle_end']:
        n=len(b.skill_emissions); q=s; s=b.step(); ui=(q['turn_internal']+1)//2; D=q['players']['down']; f={nn(c['card_id']):c for c in D['field']}
        for x in b.skill_emissions[n:]:
            if SK.get(x['skill_id'],'').startswith('鲲仑'):
                m=max((c for c in D['field'] if nn(c['card_id'])!='宋朝'),key=lambda c:c['attack'],default=None); ate+=(nn(m['card_id'])[0] if m else '-')
        u=s['players']['up']['field']
        if u: hp=u[0]['hp']; enter=enter or ui
        if any(nn(c['card_id'])=='南华' for k in('field','hand') for c in s['players']['down'][k]): nh=ui
        if s['turn_internal']!=q['turn_internal'] and ui in(15,21,27,33,39) and (not log or log[-1][0]!=ui): log.append((ui,next((c['attack'] for c in s['players']['down']['field'] if nn(c['card_id'])=='宋朝'),0)))
    if not s['players']['up']['field'] and not s['players']['up']['hand'] and enter: hp=0
    return '%s｜%s 種子%d 王R%d上 南華到R%d 吃[%s] 攻%s 剩%.0f萬 結束R%.1f'%(team(t[0]),t[1:],seed,enter,nh,ate,' '.join('%.0f萬'%(a/1e4) for _,a in log),hp/1e4,s['turn_internal']/2)
if __name__=='__main__': print(play(engine(),json.loads(A[0]),int(A[1])))
