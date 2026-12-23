"""python tr.py 變體,變體 種子,種子 [every]：週三早場逐回合追蹤（NativeReplayBattle），附上場／死亡／復活與王扣血來源。"""
import sys,json,os
os.environ.setdefault('SANGUO_NATIVE_LIBRARY','E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so')
sys.path[:0]=['src','tools/phone-native','C:/Users/DefaultUser/AppData/Local/Temp/claude/s/583142897095/scratchpad/w']
from mk import *
import xml.etree.ElementTree as ET
from pathlib import Path
from sanguo.native_replay import NativeReplayBattle
_SK={int(e.get('ID')):(e.get('Name') or e.get('NE')) for e in ET.parse(S.CONFIG+'CardSkill.xml').getroot().iter('Skill')}
class T:
    skill=staticmethod(lambda i:_SK.get(i,str(i)))
    @staticmethod
    def engine():
        b=NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'],Path.cwd(),manifest='evidence/client-resources/runtime-cache-google-20261031/manifest.json'); b.load_combat_config(); return b
SC='models/boss-rotation-special1002-scenario-20261102-v2.json'
CARDS,_,_=S.catalog(); nm=lambda i:(CARDS[i].get('Name') if i in CARDS else str(i)).replace('*','')
C=2203
V={'沙冥陳祝':team(C,2156),'沙無陳祝':team(0,2156),'沙無陳冥':team(0,C),'沙無華冥':team(),'沙冥華冥':team(C),'沙無陳祝祝融冥':team(0,2156,C)}
def play(b,line,sd,every=0,quiet=False):
    r=S.compose_case(SC,line,sd,8); pay=r['native_replay_json']; p=pay['playerinfodown']; p['strategy']=dict(p['strategy'],id=7,level=60); p['strategystartturn']=3
    k=b.parse_replay_json(pay,excluded_fields=r['excluded_fields'],input_source=r['input_source'])
    b.initialize_from_replay(k['id'],route='boss_start',max_turns=r['max_native_turns'],boss_initialization=r['boss_initialization'],input_source=r['input_source'])
    s=b.battle_snapshot(); where={}; log=[]; bossh=None; side={}; src={}; rnd={}; last=None
    while True:
        ui=(s['turn_internal']+1)//2; seen={}
        for sdn in('down','up'):
            for z in('deck','hand','field','grave'):
                for i,c in enumerate(s['players'][sdn][z]):
                    side[c['native_instance']]=sdn; key=c['native_instance']; new=(sdn,z); old=where.get(key); seen[key]=1
                    if c['card_id']==595 and z=='field': bossh=key; bhp=c['hp']
                    if old!=new:
                        n=nm(c['card_id'])
                        if z=='field': log.append((ui,sdn,'上',n,i,old))
                        if old and old[1]=='field' and z!='field': log.append((ui,sdn,'離場',n,z,old))
                        where[key]=new
        rnd[ui]=s; 
        if s['battle_end']: break
        m=len(b.damage_entries),len(b.skill_emissions); s=b.step()
        ns=b.skill_emissions[m[1]:]
        for x in b.damage_entries[m[0]:]:
            if x['target_instance']==bossh:
                w=ns[-1] if ns else None; lab='普攻' if w is None else nm(w['source_card_id'])+':'+T.skill(w['skill_id'])
                a=src.setdefault(lab,[0,0]); a[0]+=1; a[1]+=min(x['requested_signed32'],max(x['hp_before'],0))
    return dict(log=log,rnd=rnd,src=src,end=ui,bhp=bhp)
if __name__=='__main__':
    names=sys.argv[1].split(','); seeds=[int(x) for x in sys.argv[2].split(',')]; every=int(sys.argv[3]) if len(sys.argv)>3 else 0
    b=T.engine(); cold=b.checkpoint(); first=True
    for sd in seeds:
        for n in names:
            if not first:
                b.restore(cold)
                for l in(b.skill_emissions,b.damage_entries,b.strategy_emissions): l.clear()
            first=False
            r=play(b,V[n],sd); print('=====',sd,n,'王終血',r['bhp'],'結束R',r['end'])
            print('  '+'；'.join(f"R{u}{'我' if a=='down' else '敵'}{w}{c}{'@%s'%z if w=='上' else '→'+z}{'(從墓地回來)' if o and o[1]=='grave' else ''}" for u,a,w,c,z,o in r['log']))
            print('  來源',sorted(((k,*v) for k,v in r['src'].items()),key=lambda t:-t[2])[:6])
            if every:
                for u in sorted(r['rnd']):
                    if u%every==0:
                        f=lambda q:' '.join(f"{nm(c['card_id'])}[{c['hp']} a{c['attack']}]" for c in r['rnd'][u]['players'][q]['field'])
                        print(f"  R{u} 我 {f('down')} ‖ 敵 {f('up')}")
