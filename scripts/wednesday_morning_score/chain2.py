import pickle,sys,collections,glob,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
for f in sys.argv[1:]:
    st=pickle.load(open(f,'rb'));ev=st['events'];reg=st['registry']
    def nm(i):
        r=reg.get(i)
        if not r or not r.get('initial'):return '?'
        return names.get(str(r['initial']['card_id']))+('' if r.get('role') in('primary','friendly_original') else '*')
    dev=[];kill=[];song=None;smax=0;bd=0;endui=0;wall=None
    for e in ev:
        endui=max(endui,e.get('UI_round') or 0)
        cc=e.get('caller_context') or []
        sid=[c['skill_id'] for c in cc]
        if e['kind']!='hp_store':continue
        r=reg.get(e['target_instance'])
        if e['target_instance']=='wall-down' and e['hp_after']<45000 and wall is None:wall=e['UI_round']
        if e['hp_after']<=0<e['hp_before'] and r and r.get('origin_side')=='down':
            if 2401 in sid:
                dev.append(f"{e['UI_round']}{nm(e['target_instance'])}")
                song=[c for c in cc if c['skill_id']==2401][0]['owner']['instance']
            else:
                src=' > '.join(f"{names.get(str(c['owner']['card_id']))}:{sk.get(str(c['skill_id'])) or c['skill_id']}" for c in cc[-1:]) or '普攻'
                kill.append(f"{e['UI_round']}{nm(e['target_instance'])}[{src}]")
        if song and e['target_instance']==song:smax=max(smax,e['hp_after'])
    print(f.split('/')[-2],'end',endui,'wall1',wall,'devN',len(dev),'songmax',smax)
    print('  devour:',' '.join(dev))
    print('  killed:',' '.join(kill))
