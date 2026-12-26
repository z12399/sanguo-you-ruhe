"""印出卡牌滿星技能（直接讀 12/25 抓下來的設定檔）。用法：python skills.py 张宁 沮授 …"""
import re, sys, xml.etree.ElementTree as ET
import rogsim as R
C = {}
for x in ET.parse(R.LIVE / 'CardBaseInfo.xml').getroot().iter('Card'):
    if x.get('Name') and x.get('Name') not in C: C[x.get('Name')] = x


def clean(t): return re.sub(r'\{[^}]*\}', '', t or '')


def text(name):
    x = C[name]; star = int(x.get('maxstar') or 5); out = []
    for g in x:
        ids = [int(v) for v in re.findall(r'\d+', ' '.join(g.attrib.values()) + ' ' + (g.text or ''))] + [int(v) for h in g for v in re.findall(r'\d+', h.get('id') or h.get('ID') or '')]
        ids = [i for i in ids if i in R._skill]
        if ids: out.append((g.tag, g.attrib, ids))
    return x, star, out


if __name__ == '__main__':
    for n in sys.argv[1:]:
        x, star, out = text(n); print('==', n, '統', x.get('cost'), '攻', x.get('AT'), '血', x.get('HP'), '速', x.get('Pre'), '勢力', x.get('shili'), '女' if x.get('Female') == '1' else '男')
        for tag, a, ids in out:
            if tag.endswith('_%d' % star): print('   ' + '\n   '.join('%s：%s' % (R._skill[i]['Name'] or R._skill[i]['NE'], clean(R._skill[i]['Description'])) for i in ids if R._skill[i]['Description']))
