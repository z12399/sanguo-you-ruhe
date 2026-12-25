"""由今天的實機設定檔產生手機端設定目錄（boot.txt＋config/）。實機快取沒有的檔沿用模擬器原本的清單版本。"""
import sys
from hashlib import sha256
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'tools/phone-native'), str(HERE.parents[1] / 'src')]
import export_cases as E
LIVE = Path('E:/sanguo-you-ruhe/outputs/live-config-20261225/config')
OUT = Path('E:/sanguo-you-ruhe/outputs/phone-native/rog/base-live')
ent = E.manifest_entries()
for name in ent:
    p = LIVE / name
    if not p.exists():
        print('實機快取沒有，沿用原清單：', name)
        continue
    raw = p.read_bytes()
    ent[name] = {'raw': raw, 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}
(OUT / 'config').mkdir(parents=True, exist_ok=True)
for n, e in ent.items(): (OUT / 'config' / n).write_bytes(e['raw'])
(OUT / 'boot.txt').write_text(E.boot_plan(ent), encoding='utf-8', newline='\n')
print('ok', len(ent))
