"""關卡頁敵方 8 個頭像 → 卡牌編號。樣板來自安裝檔 assets/card/Small/<編號>.png，縮圖存在本機 small.npz。"""
import io, os, sys, zipfile
import numpy as np
from PIL import Image
import ui, rogsim as R

APK = 'E:/sanguo-you-ruhe-local/downloads/sgyrh_0.43.3-taptap.apk'
F = ui.OUT + 'small.npz'
SL = [(208 + 186 * (q % 4), 940 + 202 * (q // 4)) for q in range(8)]        # 每格左上角
W, H = 174, 172
_t, _q = {}, {}


def _vec(im): return np.asarray(im.convert('RGB').resize((24, 20), Image.BOX)).astype(np.float32)


def templates():
    if not _t:
        if not os.path.exists(F):
            z = zipfile.ZipFile(APK); d = {}
            for n in z.namelist():
                if n.startswith('assets/card/Small/') and n.endswith('.png'):
                    d[n.split('/')[-1][:-4]] = np.asarray(Image.open(io.BytesIO(z.read(n))).convert('RGB').resize((174, 174), Image.LANCZOS))
            np.savez_compressed(F, **d)
        f = np.load(F); _t.update({k: Image.fromarray(f[k]) for k in f.files})
    return _t


BOX = (18, 52, 156, 156)                 # 避開邊框與上方星星


def read(im, cands=None):
    """回傳 [(相關, 編號字串)]*8；cands 限定候選編號。"""
    T = templates(); out = []
    ref = {k: _vec(v.crop(BOX)) for k, v in T.items() if cands is None or k in cands}
    for x, y in SL:
        best = (-1, '')
        for dx in (-4, 0, 4):
            for dy in (-6, -2, 2, 6):
                a = _vec(im.crop((x + BOX[0] + dx, y + BOX[1] + dy, x + BOX[2] + dx, y + BOX[3] + dy))); a = a - a.mean()
                for k, r in ref.items():
                    b = r - r.mean(); c = float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6)); best = max(best, (c, k))
        out.append(best)
    return out


def unknown(im):
    """第 120 關後隨機卡格只顯示「？」：回傳 8 個 True/False。樣板取自第 122 關呂布隊的第 3 格。"""
    if 'q' not in _q:
        f = ui.OUT + 'quest.png'
        if not os.path.exists(f): x, y = SL[2]; Image.open(ui.OUT + 's122.png').convert('RGB').crop((x, y, x + W, y + H)).save(f)
        _q['q'] = Image.open(f).convert('RGB')
    r = _vec(_q['q'].crop(BOX)); r = r - r.mean(); out = []
    for x, y in SL:
        a = _vec(im.crop((x + BOX[0], y + BOX[1], x + BOX[2], y + BOX[3]))); a = a - a.mean(); out.append(float((a * r).sum() / (np.sqrt((a * a).sum() * (r * r).sum()) + 1e-6)) > .93)
    return out


if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB'); T = templates(); print(len(T), next(iter(T.values())).size)
    for c, k in read(im): print(round(c, 2), k, R.NAME.get(int(k)) if k.isdigit() else '')
