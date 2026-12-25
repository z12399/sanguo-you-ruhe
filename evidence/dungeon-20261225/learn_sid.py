"""在佈陣頁把 16 種兵法各選一次，把名稱小圖存起來當比對範本（只存本機）。"""
import numpy as np, sys, ui, auto as A
from PIL import Image
ref = {}
def grab(): return ui.shot().crop((330, 1412, 462, 1474))
def pos(sid): return ((0, 677 + 257 * (sid - 1)) if sid <= 3 else (1, 677 + 257 * (sid - 1) - 832) if sid <= 7 else (2, 677 + 257 * (sid - 1) - 1664) if sid <= 10 else (3, 677 + 257 * (sid - 1) - 2496) if sid <= 12 else (5, 1399 - 257 * (16 - sid)))
k, im, a = A.look(); assert k == 'editor', k
for sid in range(1, 17):
    m, y = pos(sid); ui.tap(176, 1496, 1.5)
    for _ in range(m): ui.swipe(400, 1450, 400, 600, 900, .8)
    rows = [t for t in ((ui.T2S(z[0]), *z[1:]) for z in ui.ocr(ui.shot())) if '选择' in t[0] and t[1] > 700]
    yy = min((t[2] + t[4] // 2 for t in rows), key=lambda v: abs(v - y), default=y)
    ui.tap(905, yy if abs(yy - y) < 110 else y, 1.3); c = grab(); ref[sid] = np.asarray(c); print(sid, A.SNAME[sid], '讀到', A.label(ui.shot()) or '—', flush=True)
np.savez(ui.OUT + 'sid.npz', **{str(k): v for k, v in ref.items()})
s = Image.new('RGB', (132 * 4 * 2, 62 * 4 * 2))
for k, v in ref.items(): s.paste(Image.fromarray(v).resize((264, 124)), (264 * ((k - 1) % 4), 124 * ((k - 1) // 4)))
s.save(ui.OUT + '_v.png')
