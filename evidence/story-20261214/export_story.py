"""主線劇情關匯出器：沿用通天塔匯出器（export_tower.build），只把敵陣來源換成 LevelInfo.xml 的 <Story id> <Difficulty value>。
SPEC 同通天塔，另加 "story": 劇情 id、"diff": 難度 1～3；"floor" 只作標籤。
待驗證假設同通天塔：敵卡 evolve 依等級表（>90 取 7）、我方城牆 45000、敵方兵法起始回合 enemy_gate。"""
import sys, runpy
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'evidence' / 'tower-20261213'))
import export_tower as X  # noqa: E402
import json
LEVEL = ROOT / 'evidence/client-resources/runtime-cache-google-20261031/assets/config/LevelInfo.xml'
spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
def story_level(_floor):
    for s in ET.parse(LEVEL).getroot().iter('Story'):
        if s.get('id') == str(spec['story']):
            for d in s.findall('Difficulty'):
                if d.get('value') == str(spec['diff']):
                    d.set('Floor', '%s-%s' % (spec['story'], spec['diff']))
                    return d
    raise SystemExit('找不到劇情關')
X.tower_level = story_level
X.TOWER = str(LEVEL)
X.main()
