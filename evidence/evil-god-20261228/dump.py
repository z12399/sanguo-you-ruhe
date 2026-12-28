import xml.etree.ElementTree as ET,opencc,re,json
tw=opencc.OpenCC('s2t').convert
C='E:/sanguo-you-ruhe/outputs/live-config-20261223/config/'
rd=lambda f:ET.fromstring(open(C+f,'rb').read())
SKE={int(e.get('ID')):e for e in rd('CardSkill.xml').iter('Skill') if e.get('Prototype')}
strip=lambda s:re.sub(r'\{/?cg[^}]*\}','',tw(s or '')).replace(' ','')
CBE={int(c.get('ID')):c for c in rd('CardBaseInfo.xml').iter('Card') if c.get('ID')}
guide={int(c.get('id')) for c in rd('CardGuide.xml').iter('Card')}
def skills(i,s=None):
    c=CBE[i];s=s or int(c.get('maxstar') or 5);n=c.find(f'Skills_{s}')
    return [int(z.get('ID')) for z in (n if n is not None else []) if (z.get('ID') or '').isdigit()]
def desc(i,s=None):
    c=CBE[i];a=dict(c.attrib);return f"{i} {tw(c.get('Name') or c.get('name') or '')} "+' '.join(f'{k}={v}' for k,v in a.items() if k not in('ID','Name','name','Icon','icon','Desc','Description'))+'\n'+'\n'.join(f"   {x} {tw(SKE[x].get('Name'))}：{strip(SKE[x].get('Description'))}" for x in skills(i,s) if x in SKE)
if __name__=='__main__':
    with open('outputs/ev28/cards.txt','w',encoding='utf8') as f:
        for i in sorted(CBE):
            try: f.write(('[圖鑑] ' if i in guide else '[非圖鑑] ')+desc(i)+'\n')
            except Exception as ex: f.write(f'{i} ERR {ex!r}\n')
    print(len(CBE),len(guide))
