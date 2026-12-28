"""逐回合追蹤：我方場上攻擊、王的傷害來源。tr(w, 隊, 兵法, 種子)"""
from ev import *
R_='Path(r"E:/sanguo-you-ruhe")'
for f in('guild_instance','trace_guild'):
    p=Path(f'outputs/ev28/tg/{f}.py');s=p.read_text('utf8').replace('Path(__file__).resolve().parents[2]',R_)
    p.write_text(s,'utf8')
sys.path.insert(0,'outputs/ev28/tg');import trace_guild as TG
from sanguo.native_replay import validate_replay_json
import builtins
_b=None;_c=None
def body(w,T,sg,seed,hp):
    pos,gate,chp,mt=tpl(w)[0];d=json.loads(json.dumps(tpl(w)[1]));p=d['playerinfodown'];p['card']=[dict(mk(x)[0],uid=h+1) for h,x in enumerate(T)];p['strategy'].update(id=SID[sg[0]],level=60);p['strategystartturn']=sg[1];d['randinfo']['vectorrandom']=tape(seed);return d,int(pos),int(chp),int(mt)
def tr(w,T,sg,seed=7000,hp=500_000_000,events=None,every=1,until=99,out=print,src=True):
    global _b,_c
    if _b is None: _b=TG.engine();_c=_b.checkpoint()
    else:
        _b.restore(_c)
        for l in(_b.skill_emissions,_b.damage_entries,_b.strategy_emissions): l.clear()
    d,pos,chp,mt=body(w,T,sg,seed,hp);sc={'kind':'synthetic','description':'邪神追蹤'}
    ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(T),'up':[0]*len(d['playerinfoup']['card'])},'dialog_id':0,'random_position':0}
    def start(battle,stg,cards,sid,gate,sd):
        q=battle.parse_replay_json(d,excluded_fields=ex,input_source=sc)
        boss={'producer':'guild_boss_response','response_fields':{'0x14':pos,'0x27c':hp,'0x280':chp},'expected_card_id':d['playerinfoup']['card'][pos]['id'],'input_source':sc}
        battle.initialize_from_replay(q['id'],route='guild_boss_start',max_turns=mt,boss_initialization=boss,input_source=sc)
    TG.start=start;TG.name=lambda i:tw(CBE[i].get('Name') or CBE[i].get('name')) if i in CBE else str(i)
    TG.skill=lambda i:tw(SKE[i].get('Name') or SKE[i].get('NE') or '') or str(i) if i in SKE else str(i)
    H,S_,last=TG.trace({'info':{'card':d['playerinfoup']['card']},'pos':pos,'name':w},[],0,0,seed,events,every,out=out,battle=_b,until=until)
    if src:
        tot=sum(x[1] for x in S_.values());print('   傷害來源',round(tot/1e4),'萬：'+'｜'.join(f'{k_} {n}次 {v/1e4:.0f}萬' for k_,(n,v) in sorted(S_.items(),key=lambda x:-x[1][1])[:12]))
    return H,S_
def grow(H,names,every=2):
    """各卡在每回合我方半回合結束時的攻擊"""
    o={}
    for h in H:
        u=(h['turn_internal']+1)//2
        if u%every: continue
        for c in h['players']['down']['field']:
            m=tw(CBE[c['card_id']].get('Name') or CBE[c['card_id']].get('name'))
            if m in names: o.setdefault(m,{})[u]=max(o.get(m,{}).get(u,0),c['attack'])
    for m in names: print('   攻擊',m,' '.join(f'{u}:{v/1e4:.1f}' for u,v in sorted(o.get(m,{}).items())))
if __name__=='__main__':
    F=('復生',3);r=lambda T,**k:[k.get('p%d'%(i+1),c) for i,c in enumerate(T)];q=lambda *a:None
    B=['曹沖 天罡','張郃 神速','宋朝 補刀','文鴛 推拿5','王越 雷咒5 +速行','南華 豪氣 *1']
    for n,T in [('B',B),('銳兵',r(B,p3='宋朝 補刀 +銳兵')),('甄姬換文鴛＋飛軍',r(B,p4='甄姬 悟法!',p6='南華 飛軍# *1')),('甄姬飛軍',r(B,p4='甄姬 飛軍#')),('戲志才',r(B,p4='戲志才 悟法!')),('張寧飛軍',r(B,p4='張寧 飛軍#'))]:
        print('#####',n,flush=True);H,_=tr('六',T,F,out=q);grow(H,['宋朝'],2);print('   場上',[ [tw(CBE[c['card_id']].get('Name')or'') for c in h['players']['down']['field']] for h in H if h['turn_internal'] in(47,48,49,50,51,52)])
