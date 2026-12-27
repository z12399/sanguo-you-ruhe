"""探地牢畫面操作：截圖、點擊、繁中 OCR、畫面判斷。只操作模擬器 emulator-5582。
不含任何花費元寶或金券的按鈕；重置、刷新、金券入場都要由呼叫端明確指定。"""
import difflib, io, os, subprocess, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ADB = ['C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb.exe', '-s', 'emulator-5582']
OUT = 'E:/sanguo-you-ruhe-local/private/dungeon-20261225/'
_ps = None


def emu(*args, secs=25):
    """對模擬器下一個指令。連線卡死時（2026-12-26 03:58 停了 10 分鐘，遊戲本身沒事）只重接模擬器這條連線，不動別的裝置。
    逾時回傳 None：指令可能已經送到，所以這裡絕不重送，由呼叫端看畫面決定。"""
    try: return subprocess.run([*ADB, *args], capture_output=True, timeout=secs).stdout
    except subprocess.TimeoutExpired:
        print(time.strftime('%H:%M:%S'), '  模擬器連線卡住，重接（%s）' % ' '.join(args[:3]), flush=True)
        try: subprocess.run([*ADB, 'reconnect'], capture_output=True, timeout=20)
        except subprocess.TimeoutExpired: pass
        time.sleep(5); return None


def shot(name=None, rows=None):
    """原始像素截圖（比 PNG 快三倍）。rows=(y0, y1)：只傳這幾行、其餘留黑，整張要 2 秒、只要 350 行約 0.6 秒（2026-12-26 實測，內容完全一樣）。"""
    for _ in range(8 if rows else 0):
        y0, y1 = rows; n = (y1 - y0) * 4320; b = emu('exec-out', 'screencap | tail -c +%d | head -c %d' % (17 + y0 * 4320, n)) or b''
        if len(b) == n:
            im = Image.new('RGB', (1080, 1920)); im.paste(Image.frombuffer('RGBA', (1080, y1 - y0), b, 'raw', 'RGBA', 0, 1).convert('RGB'), (0, y0)); return im
        time.sleep(.4)
    for _ in range(8):
        b = emu('exec-out', 'screencap') or b''
        if len(b) >= 16:
            w, h = int.from_bytes(b[:4], 'little'), int.from_bytes(b[4:8], 'little')
            if len(b) - w * h * 4 in (12, 16):
                im = Image.frombuffer('RGBA', (w, h), b[len(b) - w * h * 4:], 'raw', 'RGBA', 0, 1).convert('RGB')
                if name: im.save(OUT + name + '.png', compress_level=1)
                return im
        time.sleep(.4)
    raise SystemExit('截圖失敗')


def tap(x, y, wait=1.0):
    emu('shell', 'input', 'tap', str(int(x)), str(int(y))); time.sleep(wait)


def swipe(x1, y1, x2, y2, ms=500, wait=1.0):
    emu('shell', 'input', 'swipe', *map(str, (int(x1), int(y1), int(x2), int(y2), ms))); time.sleep(wait)


def ocr(img, tag='t'):
    """回傳 [(文字, x, y, w, h)]，座標為 img 的像素。"""
    global _ps
    if _ps is None or _ps.poll() is not None:
        _ps = subprocess.Popen(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, 'ocr.ps1')],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
    p = OUT + '_ocr_%s_%d.png' % (tag, os.getpid()); img.save(p, compress_level=1)
    _ps.stdin.write(p + '\n'); _ps.stdin.flush()
    line = _ps.stdout.readline().strip().lstrip('\ufeff'); os.remove(p)
    if line.startswith('ERR'): raise RuntimeError(line)
    out = []
    for t in line.split('|'):
        if '@' in t:
            s, b = t.rsplit('@', 1); out.append((s, *map(int, b.split(','))))
    return out


def white(crop, k=4, th=200):
    """把白字分離成白底黑字，給壓在圖上的卡名用。"""
    a = np.asarray(crop.resize((crop.width * k, crop.height * k), Image.LANCZOS)).astype(int)
    m = (a.min(2) > th) & ((a.max(2) - a.min(2)) < 30)
    return Image.fromarray(np.where(m, 0, 255).astype('uint8'))


def match(text, names, cut=0.45):
    """OCR 結果對到候選名單中最像的一個。"""
    t = ''.join(ch for ch in text if '\u4e00' <= ch <= '\u9fff' or ch.isdigit())
    best = max(((difflib.SequenceMatcher(None, t, n).ratio(), n) for n in names), default=(0, None))
    return best if best[0] >= cut else (best[0], None)


import opencc as _occ
_t2s = _occ.OpenCC('t2s').convert
_VAR = str.maketrans({'尙': '尚', '郞': '郎', '甯': '宁', '淸': '清', '靑': '青', '敎': '教', '産': '产', '卽': '即', '絕': '绝', '鷄': '鸡', '眞': '真', '說': '说', '曺': '曹', '厶': '公', '祿': '禄', '卻': '却', '歩': '步', '溫': '温', '毌': '毋'})


def T2S(s): return _t2s(s).translate(_VAR)

S2T = _occ.OpenCC('s2t').convert


def read_name(crop, names):
    """單一名字條：依序試幾種放大率與門檻，讀到完全相符就停；否則回傳最像的一個（相似度 <0.99 不可直接採信）。"""
    best = (0, None, '')
    for th, k, pad in ((215, 2, 20), (170, 2, 20), (0, 2, 0), (200, 4, 40), (185, 3, 40), (215, 5, 40), (0, 3, 0), (225, 3, 20), (200, 6, 20)):
        if th:
            w = white(crop, k, th); p = Image.new('L', (w.width + 2 * pad * k, w.height + 2 * pad * k), 255); p.paste(w, (pad * k, pad * k))
        else: p = crop.resize((crop.width * k, crop.height * k), Image.LANCZOS)
        t = ''.join(z[0] for z in ocr(p, 'one')); r, n = match(T2S(t), names)
        if r > best[0]: best = (r, n, t)
        if best[0] >= .99: break
    return best


def read_tiles(img, y0, n, names, x0=62, dx=194, dy=186, cols=5):
    """讀圖示下緣的卡名／銘文名。names＝候選（簡體）。回傳 [(名稱或 None, 相似度, OCR 原文, 中心x, 中心y)]。"""
    out = []
    for k in range(n):
        x, y = x0 + dx * (k % cols), y0 + dy * (k // cols)
        r, nm, t = read_name(img.crop((x + 2, y + 122, x + 174, y + 170)), names)
        out.append((nm, round(r, 2), t, x + 86, y + 86))
    return out


GX, GY, GDX, GDY = 141, 567, 203, 304          # 選卡格：左上角與間距（卡面 188×284）
SLOT = [(214 + 217 * (k % 4), 892 + 322 * (k // 4)) for k in range(8)]


# ---- 用卡面圖案認卡（選卡格、佈陣格都是同一張圖；銘文只改左下角文字）----
import json as _json
ARTF = OUT + 'art.npz'
AR = (40, 62, 145, 195)                         # 卡面 188×284 內取樣區
_art = dict(np.load(ARTF)) if os.path.exists(ARTF) else {}


def _save_art(): np.savez_compressed(ARTF, **_art)


def learn(name, img, box):
    """記下一張卡的圖案。box＝卡面外框（任何縮放，會換算回 188×284）。"""
    c = img.crop(box).resize((188, 284), Image.LANCZOS).crop(AR).convert('RGB')
    _art[name] = np.asarray(c.resize((35, 44), Image.BOX)); _save_art()


def _ncc(big, t):
    """正規化相關（彩色合併），回傳分數圖。big、t：float HxWx3。"""
    from numpy.lib.stride_tricks import sliding_window_view as sw
    h, w = t.shape[:2]
    tz = t - t.mean((0, 1)); tn = np.sqrt((tz ** 2).sum())
    win = sw(big, (h, w), axis=(0, 1))          # H' W' 3 h w
    m = win.mean((3, 4), keepdims=True)
    num = np.einsum('abchw,hwc->ab', win - m, tz)
    den = np.sqrt(((win - m) ** 2).sum((2, 3, 4))) * tn + 1e-6
    return num / den


def locate(img, name, y0=530, y1=1530, cols=4):
    """在選卡清單找某張卡，回傳 (分數, 中心x, 中心y)；欄位固定、上下位置不限。"""
    t = _art[name].astype(np.float32); best = (-1, 0, 0)
    for c in range(cols):
        x = GX + GDX * c + AR[0]
        strip = img.crop((x - 6, y0, x + 105 + 6, y1)).convert('RGB')
        s = np.asarray(strip.resize((39, (y1 - y0) // 3), Image.BOX)).astype(np.float32)
        r = _ncc(s, t); i = np.unravel_index(r.argmax(), r.shape)
        if r[i] > best[0]: best = (float(r[i]), GX + GDX * c + 94, y0 + i[0] * 3 - AR[1] + 142)
    return best


def same(img, box, name, slack=9):
    """某個框裡是不是這張卡：容許上下左右幾個像素的偏移，回傳最高相關分數。"""
    c = img.crop(box).resize((188, 284), Image.LANCZOS)
    x0, y0, x1, y1 = AR
    a = np.asarray(c.crop((x0 - slack, y0 - slack, x1 + slack, y1 + slack)).convert('RGB').resize((35 + 2 * slack // 3, 44 + 2 * slack // 3), Image.BOX)).astype(np.float32)
    return max(float(_ncc(a, _art[k].astype(np.float32)).max()) for k in (name, name + '@') if k in _art)      # 「卡名@」＝另一張參考圖：魔*孟获 的小圖比大圖亮很多（互比只有 0.77），清單用小圖、大圖頁用大圖


def who(img, box, names):
    """框裡最像哪張卡：[(分數, 名)] 由高到低。"""
    return sorted(((same(img, box, n), n) for n in names if n in _art), reverse=True)


# ---- 佈陣 ----
def slot_box(k):
    x, y = SLOT[k]; return (x - 100, y - 150, x + 102, y + 152)


def lineup(img, names):
    """讀佈陣頁 8 格：卡名或 None（空格）。"""
    out = []
    for k in range(8):
        w = who(img, slot_box(k), names); out.append(w[0][1] if w and w[0][0] > .8 else None)
    return out


# ---- 選擇卡牌頁：右上的篩選 ----（使用者 2026-12-26 建議：牌越來越多，用「全部」一頁一頁捲太慢，改按勢力篩選）
PAGEF, FILTF = OUT + 'pick-page.json', OUT + 'filter.npz'
LROWS, DROWS, EROWS = (395, 1532), (535, 925), (736, 1372)      # 清單頁、卡片大圖、佈陣八格各自需要的那幾行
FPOS = {'全部': (262, 828), '0': (540, 1064), '1': (540, 1184), '2': (818, 828), '3': (818, 948)}      # 彈出選單裡的位置：0 魏國、1 蜀國、2 吳國、3 群雄
_filt = dict(np.load(FILTF)) if os.path.exists(FILTF) else {}      # 按鈕上的字、選單標題的圖樣


def faction(name):
    """這張卡的勢力代碼 '0'～'3'；不知道就回 '全部'。"""
    import rogsim as R
    f = R._card[R.CID[name]].get('shili') if name in R.CID else None; return f if f in FPOS else '全部'


def _near(im, box, key, dy=16):
    """某個圖樣在 box 上下 dy 點內的最高相關分數（裝銘文頁比佈陣頁高 10 點）；太暗（被彈窗蓋住）的不算。"""
    r = _filt[key].astype(np.float32); y = r - r.mean(); best = -1.
    for d in range(-dy, dy + 1, 2):
        a = _patch(im, (box[0], box[1] + d, box[2], box[3] + d)); x = a - a.mean(); g = float(a.std() / (r.std() + 1e-6))
        if g > .72: best = max(best, float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6)))
    return best


def which_filter(im):
    """右上按鈕現在是哪一種篩選；認不出來（其他篩選、畫面在動、被彈窗蓋住）回 None。"""
    g = sorted(((_near(im, (836, 412, 976, 460), k), k) for k in FPOS if k in _filt), reverse=True); return g[0][1] if g and g[0][0] > .9 and g[0][0] > g[1][0] + .08 else None


def set_filter(im, f):
    """選擇卡牌頁：把篩選切成 f。回傳切好之後的截圖（清單在最上面）；切不過去回 None。"""
    for go in range(4):
        k = state(im)
        if k in ('list', 'inslist'):
            if which_filter(im) == f: return im
            tap(906, 438, 1.2); tap(*FPOS[f], 1.2)
        elif 'menu' in _filt and _near(im, (460, 648, 620, 720), 'menu') > .9: tap(*FPOS[f], 1.2)      # 選單開著但沒點到
        elif go < 2: time.sleep(.8)                     # 畫面還在動
        else: return None
        im = shot(rows=LROWS)
    return im if state(im) in ('list', 'inslist') and which_filter(im) == f else None


def show_all(im):
    """篩選不是「全部」就改回來。有改回傳 True。"""
    if which_filter(im) == '全部': return False
    return set_filter(im, '全部') is not None


def _pages(new=None):
    """每張卡上次用哪個篩選、在第幾頁找到。拿來先快速捲到附近，少拍幾張圖。"""
    try: d = _json.load(open(PAGEF, encoding='utf-8'))
    except Exception: d = {}
    if new: d.update(new); _json.dump(d, open(PAGEF, 'w', encoding='utf-8'), ensure_ascii=False)
    return d


def opened(name):
    """卡片大圖頁開著、而且是這張卡（只截大圖那幾行）。"""
    im = shot(rows=DROWS); return max(same(im, (52, 402, 536, 1130), name), same(im, (52, 394, 536, 1120), name)) > .85


def pick(name, pages=0, wait=1.3):
    """選擇卡牌頁：找到並上場。成功回傳 True。第一輪切到這張卡的勢力找；沒找到（篩選切不過去、位置變了、畫面還在動）就改回「全部」從頭找一次。
    翻幾頁看持牌數（一頁捲兩排＝8 張）：2026-12-26 第 220 關有 70 張牌、最後一排在第 18 排，原本固定翻 8 頁翻不到趙忠。"""
    for go in range(2):
        for _ in range(9):
            im = shot(rows=LROWS)
            if state(im) == 'list': break
            time.sleep(.3)
        f = faction(name) if go == 0 else '全部'; a = set_filter(im, f)
        if a is None and go == 0: f = '全部'; a = set_filter(shot(), f)
        im = a or shot(rows=LROWS); n = len(_art) if f == '全部' else sum(faction(x) == f for x in _art); last = _pages().get(name); p0 = max(0, last[1] - 1) if go == 0 and isinstance(last, list) and last[0] == f else 0
        for q in range(p0): swipe(540, 1400, 540, 1400 - 2 * GDY, 700, .15 if q < p0 - 1 else .9)
        for p in range(p0, pages or 3 + n // 8):
            s, x, y = locate(im if p == 0 else shot(rows=LROWS), name)
            if s > .85 and y < 1470:
                for q in range(2):
                    tap(x, y, 1.0)
                    if any(opened(name) or time.sleep(.4) for _ in range(4)): tap(540, 1615, .8); _pages({name: [f, p]}); return True      # 上場之後由呼叫端看佈陣格確認
                    im = shot(); s, x, y = locate(im, name)          # 還在清單上（那一下沒點到）就再點一次；開成別張卡或別的畫面就停下來
                    if state(im) != 'list' or s < .85: break
                im.save(OUT + 'err_pick.png'); return False
            swipe(540, 1400, 540, 1400 - 2 * GDY, 700, .9)
        for _ in range(4 + n // 10): swipe(540, 700, 540, 1500, 350, .4)
        time.sleep(.8)
    return False


# ---- 用固定介面圖樣判斷目前畫面 ----（地圖只認「排行榜」按鈕：刷新、重置後面的次數會變，比整排會認不出來）
MARK = {'win': ('d1_b4', (440, 610, 650, 750)), 'saved': ('c022', (400, 925, 710, 990)), 'ins': ('d2_1', (400, 812, 690, 868)),
        'confirm': ('c006', (460, 730, 640, 800)), 'strat': ('c011', (390, 400, 690, 480)), 'list': ('c017', (390, 400, 690, 480)),
        'editor': ('c014', (450, 340, 630, 425)), 'stage': ('c009', (480, 635, 790, 725)), 'map': ('c008', (380, 545, 535, 600)),
        'inslist': ('d2_5', (390, 390, 690, 475)), 'battle': ('d1_03', (60, 1675, 260, 1745))}
_ref = {}


def _patch(im, box): return np.asarray(im.crop(box).convert('L').resize(((box[2] - box[0]) // 4, (box[3] - box[1]) // 4), Image.BOX)).astype(np.float32)


def state(im, detail=False):
    """回傳畫面代號；比對相關 >0.9 且亮度接近才算（彈窗底下變暗的頁面不算）。"""
    if not _ref:
        for k, (f, b) in MARK.items(): _ref[k] = _patch(Image.open(OUT + f + '.png').convert('RGB'), b)
    sc = {}
    for k, (f, b) in MARK.items():
        a, r = _patch(im, b), _ref[k]; x, y = a - a.mean(), r - r.mean()
        c = float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6)); g = float(a.std() / (r.std() + 1e-6))
        sc[k] = (round(c, 2), round(g, 2))
    if detail: return sc
    for k in MARK:
        if sc[k][0] > .9 and sc[k][1] > .72: return k
    return '?'
