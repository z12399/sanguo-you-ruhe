"""一次計算的進度（網頁上的進度條）與「不等了，用目前最好的」。
同一時間只有一個前景工作；背景規劃（know.Bg）用同一台手機，前景一開始它就在下一批停下來讓路。
所有模組都透過 rogsim.run 上手機，所以在這裡包一層就能數場數、讓路、提早收。"""
import contextlib, json, math, os, statistics, threading, time
from concurrent.futures import ThreadPoolExecutor
import rogsim as R


class Halt(Exception):
    """使用者按了「不等了」：停掉目前這段搜尋，用手上最好的收尾。"""


TL = threading.local()                                      # TL.bg＝True 的執行緒是背景
NOW = None                                                  # 目前的前景工作
BG = dict(fights=0, pause=False)                             # 背景打了幾場；pause＝手機要充電時整個停住
_run, LK = R.run, threading.Lock()
F = R.WORK / 'timing.json'
R.STOP = lambda: NOW is not None and NOW.want and not getattr(TL, 'bg', False)      # 手機沒接上時按「不等了」：不用再等
clock = lambda: time.time() - R.lost()                      # 手機停擺的時間不算進度


def run(jobs, n, **k):
    if getattr(TL, 'bg', False):
        while NOW is not None or BG['pause']: time.sleep(.05)
        r = _run(jobs, n, **k); BG['fights'] += len(jobs) * n; return r
    j = NOW
    if j and j.want and not j.hold: raise Halt
    r = _run(jobs, n, **k)
    if j: j.fights += len(jobs) * n
    return r


WR = threading.Lock()


def store(f, o, must=False):
    """存檔：先寫暫存檔再換上。Windows 上別的程式正好在讀時會擋，等一下再試；must＝存不進去要報錯。"""
    with WR:
        t = f.with_name(f.name + '.tmp'); t.write_text(json.dumps(o, ensure_ascii=False), encoding='utf-8')
        for k in range(20):
            try: t.replace(f); return True
            except PermissionError:
                if k == 19 and must: raise
                time.sleep(.05 * (k + 1))
        return False


def fake(jobs, n, seed0=1, **k):
    """測試流程用（環境變數 SG_FAKE=1）：不連手機，勝負用卡的統率、銘文階級和關數亂編，只看程式會不會出錯。"""
    import random, zlib
    out = []
    for d, sid, _, T, l in jobs:
        s = sum(R.COST[c] * .06 + (R.INS[i] * .12 if i else 0) + (zlib.crc32(b'%d,%d' % (c, l)) % 100 - 50) / 90 for c, _, i in d) + (sid * 7 + l) % 5 * .1; p = 1 / (1 + math.exp(-(s - 4.2 - T / 45))); r = random.Random(zlib.crc32(repr((d, sid, T, l, seed0)).encode())); w = sum(r.random() < p for _ in range(min(n, 40))) * n // min(n, 40)
        out.append(dict(win=w, n=n, round=9., wall_down=0., wall_up=0., left_down=4 * p, left_up=4 * (1 - p), over=0, got=n, bits=''))
    time.sleep(.002 * len(jobs) ** .5); return out


if R.FAKE: _run = fake
R.run = run


def pool(n):
    """執行緒池，把「我是背景」這個記號帶進去。"""
    background = getattr(TL, 'bg', False)
    visibility = (None, ()) if background else R.visible()

    def init():
        TL.bg = background
        R.see(*visibility)

    return ThreadPoolExecutor(n, initializer=init)


def times():
    try: return json.loads(F.read_text(encoding='utf-8'))
    except Exception: return {}


class Job:
    """steps＝[(名稱, 大約幾秒)]；同名步驟做過就用最近幾次的實際秒數，進度條才會準。"""
    def __init__(s, kind, title, steps):
        h = times(); s.kind, s.title = kind, title; s.steps = [[n, statistics.median(h.get(kind + '/' + n) or [t])] for n, t in steps]
        s.i = -1; s.t0 = s.ts = clock(); s.fights = 0; s.best = ''; s.want = False; s.hold = 0; s.state = 'run'; s.result = None; s.error = ''; s.used = {}; s.note = ''; s.end = None

    def step(s, i, secs=None):
        """開始第 i 步（0 起）。secs＝這次打算用幾秒（有預算的搜尋用）。"""
        t = clock()
        if s.i >= 0 and not s.want: s.used[s.steps[s.i][0]] = t - s.ts
        s.i, s.ts = i, t
        if secs is not None: s.steps[i][1] = secs

    def over(s, end=0): return s.want or bool(end) and time.time() > end

    @contextlib.contextmanager
    def last(s):
        """收尾用：按了「不等了」以後，這一段（最後的複驗）還是要打完。"""
        with LK: s.hold += 1
        try: yield
        finally:
            with LK: s.hold -= 1

    def finish(s, result):
        s.step(len(s.steps)); s.result = result; s.end = clock(); s.state = 'done'; h = times()
        for n, t in s.used.items(): h.setdefault(s.kind + '/' + n, []).append(round(t, 1)); h[s.kind + '/' + n] = h[s.kind + '/' + n][-5:]
        if s.used and not s.want: store(F, h)

    def fail(s, why): s.error, s.state, s.end = why, 'error', clock()

    def frac(s):
        if s.state != 'run': return 1.
        T = [max(.5, t) for _, t in s.steps]; i = min(max(s.i, 0), len(T) - 1); x = (clock() - s.ts) / T[i]; f = x if x < .8 else .8 + .19 * (1 - math.exp(-(x - .8) / .19)); return min(.99, (sum(T[:i]) + f * T[i]) / sum(T))

    def view(s):
        i = min(max(s.i, 0), len(s.steps) - 1); T = [t for _, t in s.steps]; left = max(1, T[i] - (clock() - s.ts)) + sum(T[i + 1:])
        return dict(kind=s.kind, title=s.title, state=s.state, step=i + 1, steps=len(s.steps), name=s.steps[i][0], names=[n for n, _ in s.steps], pct=round(100 * s.frac()), left=round(left) if s.state == 'run' else 0, secs=round((s.end or clock()) - s.t0), fights=s.fights, best=s.best, note=s.note, stopping=s.want and s.state == 'run', early=s.want, error=s.error, result=s.result)


def start(j, fn):
    """在另一個執行緒跑 fn(j)；fn 回傳結果。前一個還在跑就丟錯。"""
    global NOW
    if NOW is not None: raise RuntimeError('上一個計算還沒結束')
    NOW = j

    def go():
        global NOW
        why, r = '', None
        try: r = fn(j)
        except SystemExit as e: why = str(e) if '再按一次開始' in str(e) else '手機沒有回應：%s' % str(e)[:200]
        except Halt: why = '還沒算出任何結果就停了，請再按一次開始'
        except BaseException as e:
            import traceback
            why = '程式出錯：%s' % repr(e)[:200]
            with contextlib.suppress(OSError):
                (R.WORK / 'error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        try:
            if why: j.fail(why)
            else: j.finish(r)
        finally:
            NOW = None
    t = threading.Thread(target=go, daemon=True); t.start(); return t
