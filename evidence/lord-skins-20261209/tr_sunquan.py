"""實驗：用 2026-12-01 設定快照追蹤一場，可把曹操設為皮膚 2（曹孟德）。
python tr_newcfg.py <scenario> <seed> <skin:0|2> <genes...>   （在 repo 根目錄執行）
不修改任何受版控檔；只在本程序內替換設定清單路徑與請求的 skin 欄。"""
import sys, importlib.util
sys.path.insert(0, 'src')
OLD = 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'
NEW = 'evidence/client-resources/runtime-cache-google-20261201/manifest.json'
import sanguo.native_battle as nb
_orig = nb.FrozenXmlProvider.__init__
def _init(self, repository, manifest=None):
    if manifest is not None and str(manifest).replace(chr(92), '/').endswith(OLD):
        manifest = NEW
    return _orig(self, repository, manifest)
nb.FrozenXmlProvider.__init__ = _init
skin = int(sys.argv[3]); del sys.argv[3]
spec = importlib.util.spec_from_file_location('tr', 'handoff/gpt-20261103/tools/tr.py')
tr = importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
_compose = tr.compose_case
def compose(*a, **k):
    req = _compose(*a, **k)
    for c in req['native_replay_json']['playerinfodown']['card']:
        if c['id'] == 17 and skin:
            c['skin'] = skin
    print('cfg', NEW, 'sunquan_skin', skin, flush=True)
    return req
tr.compose_case = compose
tr.main()
