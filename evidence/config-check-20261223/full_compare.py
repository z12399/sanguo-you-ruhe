"""逐張卡、逐個技能完整比對兩版設定（含巢狀的技能編號，補 cfgdiff.py 只比一層的漏洞）。用法：python full_compare.py 舊config目錄 新config目錄"""
import sys, xml.etree.ElementTree as ET
from pathlib import Path
can = lambda e: (e.tag, tuple(sorted(e.attrib.items())), (e.text or '').strip(), tuple(can(c) for c in e))


def records(path, tag):
    out = {}
    for e in ET.parse(path).getroot().iter(tag):
        i = e.get('ID') or e.get('id')
        if i and (e.get('Name') or len(e) or e.get('Prototype')): out.setdefault(i, []).append(can(e))
    return out


a, b = Path(sys.argv[1]), Path(sys.argv[2])
for f, tag in (('CardBaseInfo.xml', 'Card'), ('CardSkill.xml', 'Skill'), ('Skin.xml', 'Skin')):
    x, y = records(a / f, tag), records(b / f, tag); ch = [i for i in sorted(set(x) | set(y), key=int) if x.get(i) != y.get(i)]
    print(f, '舊', len(x), '新', len(y), '新增', [i for i in ch if i not in x], '刪除', [i for i in ch if i not in y], '有變', [i for i in ch if i in x and i in y])
same = [f.name for f in sorted(a.glob('*.xml')) if (b / f.name).exists() and can(ET.parse(f).getroot()) == can(ET.parse(b / f.name).getroot())]
print('內容完全相同的檔', same)
