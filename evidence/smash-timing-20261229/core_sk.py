import sys,re;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
import xml.etree.ElementTree as ET
CF=M.BASE/'config'
CB={int(c.get('ID')):c for c in ET.parse(CF/'CardBaseInfo.xml').getroot().iter() if (c.get('ID') or '').isdigit() and c.get('Pre')}
sk={int(e.get('ID')):e for e in ET.parse(CF/'CardSkill.xml').getroot().iter('Skill') if (e.get('ID') or '').isdigit()}
cl=lambda s:re.sub(r'\{.*?\}','',s or '').replace('[ ','[').strip()
def skills(i,st):
    n=CB[i].find(f'Skills_{st}');return [int(z.get('ID')) for z in (n if n is not None else []) if (z.get('ID') or '').isdigit()]
if __name__=='__main__':
    full=set(sys.argv[1:]);P=re.compile('吞噬|斩杀|斬殺|准备|加速|真实伤害|最大生命|生命上限|即死|秒杀|复制|送还')
    done=set()
    for k,x in sorted(CARDS.items(),key=lambda z:-z[1]['card']['stars']*100-z[1]['card']['level']):
        c=x['card']
        if x['tw'] in done or c['level']<50 and x['tw']!='于吉': continue
        done.add(x['tw']);S=[(cl(sk[s].get('Name')),cl(sk[s].get('Description')),sk[s].get('Summon')) for s in skills(c['id'],c['stars']) if s in sk]
        if full and x['tw'] not in full: continue
        if not full: S=[q for q in S if P.search(q[1])]
        if S: print('##',x['tw'],c['stars'],'★準',CB[c['id']].get('Pre'),'統',x['cost']);[print('  ',a,'〔降臨〕' if s=='1' else '',b) for a,b,s in S]
    if not full:
        print('--銘文')
        for i,n in G.INS_NAME.items():
            if i in sk and G.INS_RARE.get(i,0)>=5 and P.search(cl(sk[i].get('Description'))): print(i,n,'階',G.INS_RARE[i],cl(sk[i].get('Description')))
    for k,x in CARDS.items():
        if x['tw'] in('于吉','文鴦','董襲'): print(k,lab(k),x['cost'])
