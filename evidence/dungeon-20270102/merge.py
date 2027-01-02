"""把 seed.py 在複製的資料夾裡算好的隊，併進助手真正的隊庫：python merge.py <複製的資料夾> [評估關數…]。助手要先關掉（幾秒就好），併完重開。原檔先備份成 know-before-merge.json。"""
import json, shutil, sys
from pathlib import Path

L = Path('E:/sanguo-you-ruhe/outputs/phone-native/dungeon/know.json'); C = Path(sys.argv[1]) / 'know.json'; A = {int(x) for x in sys.argv[2:]} or {320, 355, 390}
shutil.copy(L, L.with_name('know-before-merge.json')); a, b = (json.loads(f.read_text(encoding='utf-8')) for f in (L, C)); n = 0
for k, v in b['T'].items():
    if int(k.split(',')[1]) not in A: continue
    have = {json.dumps(x[:2], ensure_ascii=False) for x in a['T'].get(k, [])}; new = [x for x in v if json.dumps(x[:2], ensure_ascii=False) not in have]; a['T'].setdefault(k, []).extend(new); n += len(new)
t = L.with_suffix('.tmp2'); t.write_text(json.dumps(a, ensure_ascii=False), encoding='utf-8'); t.replace(L); print('併進 %d 隊' % n)
