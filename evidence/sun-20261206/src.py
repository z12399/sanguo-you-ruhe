"""對王（primary）傷害依「來源卡×技能」歸屬，並列各卡攻擊成長與陣亡。用法：src.py state.pkl ..."""
import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
for f in sys.argv[1:]:
    st=pickle.load(open(f,'rb'));ev=st['events'];reg=st['registry']
    ptr={r.get('pointer'):k for k,r in reg.items() if r.get('pointer') is not None}
    def nm(i):
        r=reg.get(i)
        if not r or not r.get('initial'):return '?'
        n=names.get(str(r['initial']['card_id']),'?')
        return n if r.get('origin_side')=='down' and r.get('role')=='friendly_original' else n+('*' if r.get('origin_side')=='down' else '(敵)')
    byid={e['id']:e for e in ev if e['kind']=='api_entry'}
    prim=[k for k,r in reg.items() if r.get('role')=='primary']
    dmg=collections.Counter();bycard=collections.Counter();atk=collections.defaultdict(dict);death={}
    for e in ev:
        if e['kind']=='hp_store':
            r=reg.get(e['target_instance'])
            if r and r.get('origin_side')=='down' and e['hp_after']<=0<e['hp_before']:death.setdefault(nm(e['target_instance']),[]).append(e['UI_round'])
            if e['target_instance'] in prim and e['hp_after']<e['hp_before'] and e.get('source_store_kind')!='setup_clamp':
                cc=e.get('caller_context') or []
                a=byid.get(e.get('base_api_entry_id')) or {}
                x2=(a.get('raw_arguments') or {}).get('X2')
                src=ptr.get(int(x2,16)) if isinstance(x2,str) else None
                if src is None and cc:src=cc[-1]['owner']['instance']
                lab=sk.get(str(cc[-1]['skill_id']),str(cc[-1]['skill_id'])) if cc else '普攻'
                d=max(0,e['hp_before'])-max(0,e['hp_after'])
                dmg[(nm(src) if src else '?',lab)]+=d;bycard[nm(src) if src else '?']+=d
        for c in (e.get('caller_context') or []):
            o=c.get('owner') or {}
            if o.get('owner_side')=='down' and o.get('attack_stored') is not None:
                atk[nm(o['instance'])][e['UI_round']]=o['attack_stored']
    tot=sum(dmg.values());print('==',f,'王傷',f'{tot:,}')
    for k,v in bycard.most_common():print(f'  {k} {v:,} {v/tot:.0%}')
    print('  [卡×技能前 12]')
    for k,v in dmg.most_common(12):print(f'    {k[0]}・{k[1]} {v:,} {v/tot:.0%}')
    print('  [攻擊(技能觸發時記錄) R10/R20/R30/R40]')
    for k,d in atk.items():
        def at(R):
            ks=[r for r in d if r<=R];return d[max(ks)] if ks else None
        print(f'    {k} {at(10)} {at(20)} {at(30)} {at(40)}')
    print('  陣亡',death)
