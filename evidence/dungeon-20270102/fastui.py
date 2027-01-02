"""讓畫面操作快一點（2027-01-02）：import 之後，../dungeon-20261225/ui.py 的點擊和認卡就換成這裡的版本，其他照舊。
1. 點擊：用常駐在模擬器裡的小工具（Tap.java，做法和系統的 input tap 完全一樣），每下省約 0.6 秒。小工具沒回應就自動改回原本的做法；不確定有沒有點到時絕不重送，由呼叫端看畫面決定。
   截圖：同樣用常駐的小工具（Shot.java），一張 0.04～0.17 秒（原本 0.15～0.45 秒），內容和 screencap 一樣；沒回應就改回原本的做法。
2. 認卡：同一格只裁一次圖，和所有候選一次比完（原本每個候選都重裁一次），算法和分數不變。
3. 換牌（set_team、pick、set_filter）和開打（fight）：步驟和 auto.py／ui.py 一樣，只是「點完固定等一秒多」改成「畫面一出來就往下做」；保存前的整隊核對照舊。"""
import queue, socket, subprocess, sys, threading, time
from pathlib import Path
import numpy as np
from PIL import Image
OLD = Path(__file__).resolve().parent.parent / 'dungeon-20261225'
if str(OLD) not in sys.path: sys.path.insert(0, str(OLD))
import ui, auto as A, rogsim as R


class Resident:
    CMD = 'CLASSPATH=/data/local/tmp/sgtap.jar exec app_process /system/bin Tap'
    p, bad, n = None, 0, 0

    def start(s):
        s.p = subprocess.Popen([*ui.ADB, 'shell', s.CMD], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', bufsize=1); q = s.q = queue.Queue()
        def read(f):
            for x in f: q.put(x.strip())
        threading.Thread(target=read, args=(s.p.stdout,), daemon=True).start(); return s.wait(8) == 'ready'

    def wait(s, secs):
        try: return s.q.get(timeout=secs)
        except queue.Empty: return None

    def stop(s):
        s.bad += 1
        try: s.p.kill()
        except OSError: pass
        s.p = None

    def send(s, line, secs=6.):
        """True＝做完了；False＝確定沒做，可以改用原本的方法；None＝不知道有沒有做，不要重送。"""
        if s.p is None or s.p.poll() is not None:
            if s.bad >= 5: return False
            if not s.start(): s.stop(); return False
        while not s.q.empty(): s.q.get()
        try: s.p.stdin.write(line + '\n'); s.p.stdin.flush()
        except OSError: s.stop(); return False
        r = s.wait(secs)
        if r == 'ok': s.n += 1; return True
        print(time.strftime('%H:%M:%S'), '  點擊小工具回應 %r，改用原本的方法' % r, flush=True); s.stop(); return None if r is None else False


T = Resident(); _emu, _shot = ui.emu, ui.shot


class Eyes:
    """常駐截圖：get(y0, y1) 回傳那幾列的 RGBA；拿不到回 None（呼叫端用原本的截圖）。"""
    CMD, PORT = 'CLASSPATH=/data/local/tmp/sgshot.jar exec app_process /system/bin Shot 1080', 27501
    p = c = None; bad = n = 0

    def link(s):
        subprocess.run([*ui.ADB, 'forward', 'tcp:%d' % s.PORT, 'localabstract:sgshot'], capture_output=True, timeout=10, check=True); s.c = socket.create_connection(('127.0.0.1', s.PORT), 5); s.c.settimeout(4); s.c.sendall(b'0 1\n')
        if int.from_bytes(s.read(4), 'big') != 4320: raise OSError('長度不對')
        s.read(4320)

    def start(s):
        try: return s.link()                                # 上次開的還在（程式重開過）就接著用
        except (OSError, subprocess.SubprocessError): pass
        s.p = subprocess.Popen([*ui.ADB, 'shell', s.CMD], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); q = queue.Queue(); threading.Thread(target=lambda: q.put(s.p.stdout.readline()), daemon=True).start()
        if b'ready' not in q.get(timeout=8): raise OSError('沒有啟動')
        s.link()

    def read(s, n):
        v = bytearray(n); m = memoryview(v); k = 0
        while k < n:
            x = s.c.recv_into(m[k:])
            if not x: raise OSError('斷線')
            k += x
        return bytes(v)

    def stop(s):
        for x in (s.c and s.c.close, s.p and s.p.kill):
            try: x and x()
            except OSError: pass
        s.p = s.c = None

    def get(s, y0, y1):
        if s.bad >= 5: return None
        try:
            if s.c is None: s.start()
            s.c.sendall(b'%d %d\n' % (y0, y1)); n = int.from_bytes(s.read(4), 'big')
            if n != (y1 - y0) * 4320: raise OSError('長度不對 %d' % n)
            b = s.read(n); s.n += 1; return b
        except (OSError, queue.Empty, subprocess.SubprocessError) as e: s.bad += 1; s.stop(); print(time.strftime('%H:%M:%S'), '  截圖小工具：%r，這張用原本的方法' % e, flush=True); return None


E = Eyes()


def shot(name=None, rows=None):
    y0, y1 = rows or (0, 1920); b = E.get(y0, y1)
    if b is None: return _shot(name, rows)
    im = Image.frombuffer('RGBA', (1080, y1 - y0), b, 'raw', 'RGBA', 0, 1).convert('RGB')
    if rows: v = Image.new('RGB', (1080, 1920)); v.paste(im, (0, y0)); im = v
    if name: im.save(ui.OUT + name + '.png', compress_level=1)
    return im


def emu(*a, secs=25):
    if a[:2] == ('shell', 'input') and len(a) > 2 and a[2] in ('tap', 'swipe') and T.send(' '.join(a[2:]), 6 + (int(a[7]) / 1000 if a[2] == 'swipe' else 0)) is not False: time.sleep(.03); return b''
    return _emu(*a, secs=secs)


_bank = {}


def bank(k):
    """一張參考圖：去掉各色平均、長度化成 1，攤平成一列（換過參考圖會重算）。"""
    t = ui._art[k]
    if k not in _bank or _bank[k][0] is not t: z = t.astype(np.float32); z = (z - z.mean((0, 1))).transpose(2, 0, 1).ravel(); _bank[k] = (t, z / (np.sqrt((z ** 2).sum()) + 1e-9))
    return _bank[k][1]


def windows(big, h=44, w=35):
    """big 裡每個 h×w 的小窗，同樣去平均、長度化成 1：回傳 (小窗數, 攤平) 和原本的 (列, 欄)。"""
    W = np.lib.stride_tricks.sliding_window_view(big, (h, w), axis=(0, 1)); Z = (W - W.mean((3, 4), keepdims=True)).reshape(W.shape[0] * W.shape[1], -1); return Z / (np.sqrt(np.einsum('ij,ij->i', Z, Z))[:, None] + 1e-6), W.shape[:2]


def who(img, box, names, slack=9):
    c = img.crop(box).resize((188, 284), Image.LANCZOS); x0, y0, x1, y1 = ui.AR; a = np.asarray(c.crop((x0 - slack, y0 - slack, x1 + slack, y1 + slack)).convert('RGB').resize((35 + 2 * slack // 3, 44 + 2 * slack // 3), Image.BOX)).astype(np.float32)
    K = [(k, n) for n in names if n in ui._art for k in (n, n + '@') if k in ui._art]
    if not K: return []
    Z, _ = windows(a); r = (Z @ np.stack([bank(k) for k, _ in K], 1)).max(0); g = {}
    for (k, n), v in zip(K, r): g[n] = max(g.get(n, -9.), float(v))
    return sorted(((v, n) for n, v in g.items()), reverse=True)


def locate(img, name, y0=530, y1=1530, cols=4):
    """和 ui.locate 同算法：在選卡清單找某張卡，回傳 (分數, 中心x, 中心y)。"""
    best = (-1, 0, 0); V = np.stack([bank(k) for k in (name, name + '@') if k in ui._art], 1)      # 「卡名@」＝另一張參考圖
    for c in range(cols):
        x = ui.GX + ui.GDX * c + ui.AR[0]; Z, sh = windows(np.asarray(img.crop((x - 6, y0, x + 105 + 6, y1)).convert('RGB').resize((39, (y1 - y0) // 3), Image.BOX)).astype(np.float32)); r = (Z @ V).max(1); i = int(r.argmax())
        if r[i] > best[0]: best = (float(r[i]), ui.GX + ui.GDX * c + 94, y0 + i // sh[1] * 3 - ui.AR[1] + 142)
    return best


_learn = ui.learn


def learn(name, img, box):
    """選到卡時存參考圖；已經有的不要蓋掉。2027-01-02 第 306 關前：魔*孟獲的大圖比清單小圖暗很多，蓋掉以後清單裡就找不到他。"""
    if name not in ui._art: _learn(name, img, box)


ui.learn = learn


# ---------------------------------------------------------------- 畫面一出來就往下做
LAP = {}; _t = [time.time()]


def lap(k=None):
    """記下從上一次 lap 到現在用了幾秒，算在 k 這一步；看換牌的時間花在哪。"""
    t = time.time()
    if k: LAP[k] = LAP.get(k, 0) + t - _t[0]
    _t[0] = t


def until(f, secs, gap=.05):
    """一直看到 f() 成立為止，最多 secs 秒。"""
    t = time.time()
    while True:
        v = f()
        if v or time.time() - t > secs: return v
        time.sleep(gap)


def see(kinds, secs=3., rows=None, least=.2):
    """等畫面變成 kinds 之一（只用固定圖樣認，不做文字辨識）。回傳 (代號, 圖)。"""
    time.sleep(least); o = [None, None]
    def f(): o[1] = ui.shot(rows=rows); o[0] = ui.state(o[1]); return o[0] in kinds
    until(f, secs); return o


def menu(): return 'menu' in ui._filt and ui._near(ui.shot(rows=(600, 770)), (460, 648, 620, 720), 'menu') > .9


def set_filter(im, f):
    for go in range(4):
        k = ui.state(im)
        if k in ('list', 'inslist'):
            if ui.which_filter(im) == f: return im
            ui.tap(906, 438, .15)
            if until(menu, 1.5): time.sleep(.12); ui.tap(*ui.FPOS[f], .15)
        elif 'menu' in ui._filt and ui._near(im, (460, 648, 620, 720), 'menu') > .9: ui.tap(*ui.FPOS[f], .15)
        elif go < 2: time.sleep(.8)
        else: return None
        o = [None]
        def ok(): o[0] = ui.shot(rows=ui.LROWS); return ui.state(o[0]) in ('list', 'inslist') and ui.which_filter(o[0]) == f
        if until(ok, 1.6): time.sleep(.3); return ui.shot(rows=ui.LROWS)      # 字先換、清單慢一點才重排
        im = o[0]
    return None


def pick(name, pages=0, wait=0):
    for go in range(2):
        _, im = see({'list'}, 3, ui.LROWS); lap('開清單'); f = ui.faction(name) if go == 0 else '全部'; a = set_filter(im, f); lap('篩選')
        if a is None and go == 0: f = '全部'; a = set_filter(ui.shot(), f)
        im = a or ui.shot(rows=ui.LROWS); n = len(ui._art) if f == '全部' else sum(ui.faction(x) == f for x in ui._art); last = ui._pages().get(name); p0 = max(0, last[1] - 1) if go == 0 and isinstance(last, list) and last[0] == f else 0
        for q in range(p0): ui.swipe(540, 1400, 540, 1400 - 2 * ui.GDY, 700, .15 if q < p0 - 1 else .6)
        for p in range(p0, pages or 3 + n // 8):
            s, x, y = locate(im if p == 0 else ui.shot(rows=ui.LROWS), name)
            if s > .85 and y < 1470:
                lap('翻頁找卡')
                for q in range(2):
                    ui.tap(x, y, .2)
                    if until(lambda: ui.opened(name), 1.8): time.sleep(.12); ui.tap(540, 1615, .15); ui._pages({name: [f, p]}); lap('開卡上場'); return True
                    im = ui.shot(); s, x, y = locate(im, name)
                    if ui.state(im) != 'list' or s < .85: break
                im.save(ui.OUT + 'err_pick.png'); return False
            ui.swipe(540, 1400, 540, 1400 - 2 * ui.GDY, 700, .6)
        for _ in range(4 + n // 10): ui.swipe(540, 700, 540, 1500, 350, .4)
        time.sleep(.8)
    return False


def slot(k, name):
    """點佈陣格，等這張卡的大圖出來。"""
    for go in range(2):
        ui.tap(*ui.SLOT[k], .15)
        if until(lambda: ui.opened(name), 1.6): time.sleep(.12); return
        if ui.state(ui.shot()) != 'editor': return              # 不是還停在佈陣頁，就當作開了（認不出大圖也照原本的做法往下）


def set_team(want, sid, own, stage):
    """同 auto.set_team：把陣容改成 want（卡名依上場順序）與兵法 sid，核對、保存後回到關卡頁。"""
    LAP.clear(); lap(); ui.tap(302, 1440, .2); k, im = see({'editor'}, 4)
    if k != 'editor': k, im, _ = A.wait({'editor'})
    if k != 'editor': A.bail(im, '進不了佈陣')
    time.sleep(.2); im = ui.shot(); cost = {n: R.cost(R.deck([(n, i)])) for n, i in own}; names = [n for n, _ in own]; cur = ui.lineup(im, names); chg = False; fac = None; num = lambda L: sum(x is not None for x in L)
    out = sorted((n for n in cur if n and n not in want), key=lambda n: -cost[n]); add = sorted((n for n in want if n not in cur), key=lambda n: cost[n]); cap = R.cap(stage)
    lap('進佈陣')
    while out or add:
        chg = True; room = cap - sum(cost[n] for n in cur if n)
        P = [(o, n) for o in out for n in add if cost[n] - cost[o] <= room] if len(out) <= len(add) else []; pair = max(P, key=lambda z: 2.4 * (ui.faction(z[1]) == fac) + 3.5 * (len(want) == 8 and None not in cur and cur.index(z[0]) == want.index(z[1])), default=None)
        if pair: o, n = pair; out.remove(o); add.remove(n); s = cur.index(o); slot(s, o); ui.tap(195, 1615, .15)
        elif out: o, n = out.pop(0), None; s = cur.index(o); slot(s, o); ui.tap(875, 1615, .15)      # 要拿掉的比較多，或直接換會超統率：先卸下最貴的
        else: n = next((x for x in add if ui.faction(x) == fac), add[0]); add.remove(n); s = cur.index(None); ui.tap(*ui.SLOT[s], .15)
        lap('點格子')
        if n:
            if not pick(n): A.bail(ui.shot('err_list'), '清單裡找不到 %s' % n)
            fac = ui.faction(n)
        K = [x for x in names if x in want or x in cur]; now = [None] * 8; t = time.time(); again = 0
        while True:
            now = ui.lineup(ui.shot(rows=ui.EROWS), K)
            if now[s] == n and num(now) == num(cur) + (n is not None) - (cur[s] is not None): break
            if n and not again and time.time() - t > 1.2 and ui.opened(n): again = 1; ui.tap(540, 1615, .3)      # 「上場」那一下沒點到，大圖還開著
            if time.time() - t > 4:
                im = ui.shot(); now = ui.lineup(im, names)
                if now[s] != n: A.bail(im, '第 %d 格應為 %s，實際 %s' % (s + 1, n, now))
                break
            time.sleep(.05)
        cur = now; lap('等上場')
    occ = [i for i in range(8) if cur[i]]
    for j, i in enumerate(occ):
        if cur[i] != want[j]:
            q = cur.index(want[j]); chg = True; ui.swipe(*ui.SLOT[q], *ui.SLOT[i], 600, .25)
            def moved(): nonlocal cur; cur = ui.lineup(ui.shot(rows=ui.EROWS), want); return cur[i] == want[j] and len(set(cur) - {None}) == len(want)
            if not until(moved, 3) and cur[i] != want[j]: A.bail(ui.shot(), '換位失敗 %s' % cur)
    lap('換位'); time.sleep(.2)
    if A.label(ui.shot()) != A.SNAME[sid]: set_strategy(sid); chg = True
    lap('兵法')
    im = ui.shot(); cur = [n for n in ui.lineup(im, names) if n]
    if cur != list(want) or A.label(im) != A.SNAME[sid]: time.sleep(1); im = ui.shot(); cur = [n for n in ui.lineup(im, names) if n]      # 剛換完位置還在動：再看一次才算錯
    if cur != list(want) or A.label(im) != A.SNAME[sid]: A.bail(im, '佈陣核對不符 %s' % cur)
    A.chk_level(im, stage, sum(cost[n] for n in want))
    if chg:
        ui.tap(810, 1527, .2); k, im = see({'saved'}, 3)
        if k != 'saved': k, im, _ = A.wait({'saved'}, 4)
        if k != 'saved': A.bail(im, '保存沒有成功訊息')
        ui.tap(540, 1650, .2); see({'editor'}, 2)
    time.sleep(.15); ui.tap(172, 384, .2); k, im = see({'stage'}, 3)
    if k != 'stage': k, im, _ = A.wait({'stage'})
    if k != 'stage': A.bail(im, '佈陣後回不到關卡頁')
    time.sleep(.2); lap('核對保存')


def set_strategy(sid):
    """同 auto.set_strategy，點完改成等畫面出來。"""
    im = ui.shot(); nm = A.SNAME[sid]
    if A.label(im) == nm: return
    m, y = ((0, 677 + 257 * (sid - 1)) if sid <= 3 else (1, 677 + 257 * (sid - 1) - 832) if sid <= 7 else (2, 677 + 257 * (sid - 1) - 1664) if sid <= 10 else (3, 677 + 257 * (sid - 1) - 2496) if sid <= 12 else (5, 1399 - 257 * (16 - sid)))
    def seek():
        a = [(ui.T2S(z[0]), *z[1:]) for z in ui.ocr(ui.shot())]; mid = lambda t: t[2] + t[4] // 2
        bt = [mid(t) for t in a if t[1] > 700 and any(w in t[0] for w in ('选择', '更换', '更換', '選擇'))]; z = [mid(t) + 73 for t in a if nm in t[0] and t[1] < 520]
        for v in z:
            if 600 < v < 1500: return min(bt, key=lambda b: abs(b - v)) if bt and min(abs(b - v) for b in bt) < 60 else v
        return None if z or not bt or min(abs(b - y) for b in bt) > 90 else -min(bt, key=lambda b: abs(b - y))
    for go in range(3):
        if ui.state(ui.shot()) == 'strat': ui.tap(172, 440, .2); see({'editor'}, 2)
        ui.tap(176, 1496, .2); see({'strat'}, 2.5); time.sleep(.2)
        for k in range(m if go < 2 else 0): ui.swipe(400, 1450, 400, 600, 900, .35 if k < m - 1 else .8)
        v = seek()
        for _ in range(0 if go < 1 else 3 if go < 2 else 9):
            if v and v > 0: break
            ui.swipe(400, 1300, 400, 850, 900, .9); v = seek()
        ui.tap(905, abs(v) if v else y, .2); o = [None]
        def ok(): o[0] = ui.shot(); return ui.state(o[0]) == 'editor' and A.label(o[0]) == nm
        if until(ok, 2): return
    A.bail(o[0], '兵法選不到 %s（目前 %s）' % (nm, A.label(o[0])))


def equip(d, stage, i, n, opts):
    """同 auto.equip（選卡清單裡把已鎖定的銘文 i 裝給卡 n），點完改成等畫面出來。"""
    old = dict((x, y) for x, y in d['owned'])[n]; m = 4 + len(d['owned']) // 8
    if ui.set_filter(ui.shot(), ui.faction(n)) is None: A.say('  勢力篩選切不過去，改用全部慢慢找' if ui.show_all(ui.shot()) else '  勢力篩選切不過去')
    for q in range(2 * m):
        a = ui.shot(); s, x, y = ui.locate(a, n)
        if s > .85 and 600 < y < 1480: break
        ui.swipe(*((540, 1400, 540, 1400 - 2 * ui.GDY) if q < m else (540, 800, 540, 800 + 2 * ui.GDY)), 700, .7)
    else: A.bail(a, '裝銘文時找不到 %s' % n)
    b0 = a; ui.tap(x, y, .2); k, a = see({'confirm'}, 2.5); time.sleep(.15); a = ui.shot(); t = ''.join(ui.T2S(z[0]) for z in ui.ocr(ui.white(a.crop((120, 850, 960, 960)), 2, 190)))
    if '确定' not in t and '装上' not in t: A.bail(a, '沒有出現裝銘文確認：%s' % t)
    z = t.replace('确定为', '').split('装上')[0]; rr, nn = ui.match(z, [c for c, _ in d['owned']])
    if nn != n:
        ok = lambda q: z and all(ch in q for ch in z); f = lambda q: ui.same(b0, (x - 94, y - 142, x + 94, y + 142), q)
        if not (ok(n) and f(n) > .85 and all(f(q) < f(n) - .15 for q, _ in d['owned'] if q != n and ok(q))): A.bail(a, '確認視窗卡名不符：要 %s，讀到 %s' % (n, t))
    ui.tap(350, 1094, .2); see({'map', 'stage'}, 2.5)
    for c in d['owned']:
        if c[0] == n: c[1] = i
    d['log'].append(dict(stage=stage, ins=i, to=n, old=old, opts=opts)); A.B.save(d)


def battling(im=None):
    """現在是戰鬥畫面或已經分出勝負？（3 倍速的戰鬥畫面只認得出右下角的字）"""
    im = im or ui.shot(); k = ui.state(im)
    if k == '?': t = ''.join(ui.T2S(z[0]) for z in ui.ocr(im.crop((760, 1655, 1070, 1770)))); k = 'battle' if '跳过' in t or '自动' in t else k
    return k in ('battle', 'win', 'lose')


def fight(start=True, stage=None):
    """同 auto.fight，差別：按了挑戰以後，戰鬥畫面一出來就按；勝負畫面被跳過鍵關掉、從地圖判斷是輸的時候，隔一秒再看一次才算。"""
    if start: ui.tap(742, 1440, .5); until(battling, 3.5)
    t = time.time(); seen = not start; odd = 0; fight.live = None
    while time.time() - t < 150:
        k, im, a = A.look()
        if k in ('win', 'lose'): return k, im
        if k == 'nostam': A.bail(im, '體力不足')
        if k == 'battle': seen = True; fight.live = im if fight.live is None else fight.live; ui.tap(904, 1710, .7)
        elif k == 'map' and stage and A.maxstage(im, stage) == stage: return 'win', im
        elif k == 'map' and stage and seen and A.maxstage(im, stage - 1) == stage - 1:
            time.sleep(1); k2, im2, _ = A.look()
            if k2 == 'map' and A.maxstage(im2, stage) != stage and A.maxstage(im2, stage - 1) == stage - 1: return 'lose', im2
        elif k in ('stage', 'map') and time.time() - t > 12:
            odd += 1
            if odd >= 6: A.bail(im, '沒有進入戰鬥')
            time.sleep(1)
        else: time.sleep(.3)
    A.bail(im, '戰鬥逾時')


ui.emu, ui.shot, ui.who, ui.locate, ui.set_filter, ui.pick, A.set_team, A.fight, A.set_strategy, A.equip = emu, shot, who, locate, set_filter, pick, set_team, fight, set_strategy, equip
if __name__ == '__main__':                                  # 自己核對：和原本的算法比分數、比時間（只截圖，不點）
    im = ui.shot(); names = [n for n in ui._art if '@' not in n]; old = lambda box: sorted(((ui.same(im, box, n), n) for n in names), reverse=True); ta = tb = 0; worst = 0
    for k in range(8):
        t = time.time(); a = old(ui.slot_box(k)); ta += time.time() - t; t = time.time(); b = who(im, ui.slot_box(k), names); tb += time.time() - t; worst = max([worst] + [abs(x - dict((n, v) for v, n in b)[n]) for x, n in a]); print(k, '原本 %s %.3f、新的 %s %.3f' % (a[0][1], a[0][0], b[0][1], b[0][0]))
    print('八格 × %d 張：原本 %.2f 秒，新的 %.2f 秒，分數最多差 %.5f' % (len(names), ta, tb, worst)); t = time.time(); print('小工具', T.send('ping'), '啟動 %.2f 秒' % (time.time() - t)); t = time.time(); [T.send('ping') for _ in range(20)]; print('一來一回 %.0f 毫秒' % ((time.time() - t) * 50))
