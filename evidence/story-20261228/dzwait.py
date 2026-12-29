"""魔董卓：吞噬、重生、文鴛加速與等待回合的細節。python dzwait.py '[[卡],兵法,起始]' 種子 起-迄"""
import trdz, pcdz
from trdz import *
if __name__=='__main__':
    lo,hi=map(int,A[2].split('-')); b=engine(); t=json.loads(A[0]); r=body(*t,int(A[1]),edit=edit)
    ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(t[0]),'up':[0]},'dialog_id':0,'random_position':0}; src={'kind':'synthetic','description':'dz'}
    p=b.parse_replay_json(r,excluded_fields=ex,input_source=src); b.initialize_from_replay(p['id'],route='battle_start',max_turns=80,boss_initialization=None,input_source=src); s=b.battle_snapshot(); one=True
    while not s['battle_end']:
        n=len(b.skill_emissions); q=s; s=b.step(); ui=(q['turn_internal']+1)//2
        if ui>hi: break
        if ui<lo: continue
        D=s['players']['down']
        if one and D['hand']: print({k:v for k,v in D['hand'][0].items() if not isinstance(v,(list,dict))}); one=False
        e=[nn(x['source_card_id'])[:2]+':'+SK.get(x['skill_id'],str(x['skill_id'])) for x in b.skill_emissions[n:] if SK.get(x['skill_id'],'')[:2] in('鲲仑','无妄','授业','重生','幻化','当先','缓步','缓速','神速','还魂')]
        w=lambda c:next((c[k] for k in c if 'wait' in k),'?')
        st=' '.join('%s%s'%(nn(c['card_id']),w(c)) for c in D['hand'])+'｜場 '+' '.join(nn(c['card_id'])[:2] for c in D['field'])+'｜墓 '+' '.join(nn(c['card_id']) for c in D['grave'])+'｜王 '+' '.join(str(w(c)) for c in s['players']['up']['hand'])
        if e or st!=globals().get('last'): print('R%d%s'%(ui,'我' if q['current_side']=='down' else '敵'),' '.join(e),'→手',st)
        last=st
