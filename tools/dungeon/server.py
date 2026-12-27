"""探地牢助手：本機網頁的後端。只在這台電腦（127.0.0.1）開，手機只負責模擬，不碰遊戲。
啟動：python tools/dungeon/server.py（或雙擊 探地牢助手.bat）→ http://127.0.0.1:8777"""
import copy, json, os, random, re, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE / 'engine'))
import rogsim as R, brain as B, offer, job, know, picks, open8, names as N
from bg import Bg

PORT = int(os.environ.get('SG_PORT') or 8777); F = R.WORK / 'page.json'; LOCK = threading.RLock(); SHOW = '--no-browser' not in sys.argv and not os.environ.get('SG_NOBROWSER')
new = lambda: dict(v=2, made=time.strftime('%Y-%m-%d %H:%M'), stage=1, phase='open20', owned=[], left=dict(reset=10, refresh=10), opts=[], foe=None, slots=[], team=None, last=None, rec=None, log=[], used=dict(reset=0, refresh=0))
try: S = json.loads(F.read_text(encoding='utf-8'))
except FileNotFoundError: S = new()
except json.JSONDecodeError as e:
    raise ValueError(f'存檔格式錯誤，請先檢查 {F}。原檔未覆寫。') from e
UNDO = []
K = know.Know(); PHONE = dict(ok=None, level=None, temp=None, plug=None, hard=False, why='')
own = lambda: {c: i for c, i in S['owned']}
is_card = lambda s: s > 1 and (s - 1) % 5 == 0               # 第 6、11、16… 關前是選卡，其他是選銘文，第 1 關前沒有
need = lambda: {'open20': (20, 8), 'card': (8, 2) if S['stage'] <= 100 else (5, 1), 'ins': (5, 1)}.get(S['phase'], (0, 0))
poolno = R.poolno


def save():
    job.store(F, S, True)


def snap():
    UNDO.append(copy.deepcopy({**S, 'log': len(S['log'])})); del UNDO[:-300]


def cand():
    """這個畫面可以點的東西（簡體鍵）。"""
    s, have = S['stage'], own()
    if S['phase'] == 'open20': return [R.NAME[i] for i in R.POOL[0]]
    if S['phase'] == 'card': return [R.NAME[i] for i in R.POOL[poolno(s - 1)] if R.NAME[i] not in have]
    if S['phase'] == 'ins': return list(offer.off_names(s).values())
    return []


def valid_team(t):
    if not t or t.get('sid') not in N.SID: return False
    cards = t.get('team', [])
    have = own()
    return (1 <= len(cards) <= 8 and len({c for c, _ in cards}) == len(cards)
            and all(have.get(c) == i for c, i in cards)
            and R.cost(R.deck(cards)) <= R.cap(S['stage']))


def reconcile():
    """保留戰鬥紀錄。上一隊只用目前還持有的卡和現有銘文。"""
    have = own()
    if S['last']:
        kept = [[c, have[c]] for c, _ in S['last']['team'] if c in have]
        S['last'] = {**S['last'], 'team': kept} if kept else None
    S.update(team=None, rec=None)
    if S['phase'] == 'fight': S['phase'] = 'foe'
    if S['phase'] != 'lost': S.update(foe=None, slots=[])
    allowed = set(cand())
    S['opts'] = [x for x in S['opts'] if x in allowed]


if S.get('v', 1) < 2:
    # 舊版推薦缺少版本覆蓋和樣本來源。已經輸掉的場次仍須記錄重置或刷新。
    reconcile()
    S['v'] = 2


def inputs():
    return json.dumps([S[k] for k in ('stage', 'phase', 'owned', 'opts', 'foe', 'slots', 'last')])


def after_win():
    S['stage'] += 1; S.update(phase='card' if is_card(S['stage']) else 'ins', opts=[], foe=None, slots=[], rec=None, team=None); R.see()


# ---------------------------------------------------------------- 使用者的動作
def compute(more=0):
    """依目前畫面開始一個計算。"""
    o, s, ph = own(), S['stage'], S['phase']; opts = list(S['opts']); n, k = need()
    original = inputs()
    lid, slots = S['foe'], tuple(S['slots'])
    if ph != 'open20' and not o: raise ValueError('請先補登持牌')
    if n and (len(set(opts)) != len(opts) or not set(opts).issubset(cand())): raise ValueError('候選已變更，請重新選擇')
    if ph in ('open20', 'card', 'ins') and len(opts) != n: raise ValueError('要點滿 %d 個，現在 %d 個' % (n, len(opts)))
    if ph == 'open20': j = job.Job('open8', '開局 20 選 8', open8.STEPS); fn = lambda j: open8.solve(j, K, opts)
    elif ph == 'ins': dep = [c for c, _ in (S['last'] or {}).get('team', []) if c in o]; j = job.Job('ins', '第 %d 關前：銘文 5 選 1' % s, picks.INS_STEPS); fn = lambda j: picks.pick_ins(j, K, o, opts, s, dep)
    elif ph == 'card': j = job.Job('card%d' % k, '第 %d 關前：%d 張選 %d 張' % (s, n, k), picks.CARD_STEPS); fn = lambda j: picks.pick_cards(j, K, o, opts, s, k)
    elif ph in ('foe', 'fight') and lid:
        prev = (S['last'] or {}).get('team'); j = job.Job('foe', '第 %d 關：%s' % (s, N.foe(lid)), picks.FOE_STEPS); fn = lambda j: picks.lineup(j, K, o, s, lid, prev, more)
    else: raise ValueError('還沒選好要算什麼')

    def go(j):
        R.see(lid, slots)
        try:
            r = fn(j)
        finally:
            R.see()
        with LOCK:
            if inputs() != original: raise ValueError('輸入已更新，請重新計算')
            if ph in ('foe', 'fight'):
                if not valid_team(r['best']): raise ValueError('推薦隊伍與持牌或統率不符，請重新計算')
                S.update(team=r['best'], phase='fight')
            S['rec'] = dict(phase=ph, opts=opts, secs=round(job.clock() - j.t0), early=j.want, **r)
            save()
        K.save(); return True
    S['rec'] = None if ph != 'fight' else S['rec']; job.start(j, go)


def act(d):
    global S
    a = d.get('act'); busy = job.NOW is not None
    if a == 'stop':
        current = job.NOW
        if current: current.want = True
        return
    if a == 'bg': BG.on = bool(d.get('on')); return
    if busy: raise ValueError('還在計算，先等它跑完或按「不等了」')
    if a == 'opts':
        if not need()[0]: raise ValueError('目前不是選卡或銘文的步驟')
        c = set(cand()); L = [x for x in dict.fromkeys(d['opts']) if x in c][:need()[0]]; S['opts'] = L; S['rec'] = None if S['rec'] and sorted(S['rec'].get('opts', [])) != sorted(L) else S['rec']; save(); return
    if a == 'calc':
        if 'opts' in d and d['opts'] != S['opts']: raise ValueError('候選已變更，請重新確認')
        compute(float(d.get('more') or 0)); save(); return
    if a == 'undo':
        if not UNDO: raise ValueError('沒有上一步了')
        x = UNDO.pop(); log = S['log'][:x['log']]; S = {**x, 'log': log}; _R[0] = BG.sig = LASTJ[0] = None; save(); return
    snap()
    try:
        if a == 'new':
            (R.WORK / ('page-%s.json' % time.strftime('%Y%m%d-%H%M%S'))).write_text(json.dumps(S, ensure_ascii=False), encoding='utf-8'); S = new(); UNDO.clear(); K.reset(); _R[0] = BG.sig = LASTJ[0] = None
        elif a == 'take8':
            c = list(dict.fromkeys(d['cards']))
            if len(c) != 8 or S['phase'] != 'open20' or not set(c).issubset(S['opts']): raise ValueError('請從候選卡裡選 8 張')
            S['log'].append(dict(stage=0, kind='open', opts=S['opts'], cards=c, rec=bool(S['rec']) and sorted(S['rec']['rows'][0]['cards']) == sorted(c))); S.update(owned=[[x, ''] for x in c], phase='foe', opts=[], rec=None)
        elif a == 'takecards':
            c = list(dict.fromkeys(d['cards'])); k = need()[1]
            if S['phase'] != 'card' or len(c) != k or not set(c).issubset(S['opts']) or any(x in own() for x in c): raise ValueError('要剛好 %d 張、而且是還沒有的卡' % k)
            S['log'].append(dict(stage=S['stage'], kind='card', opts=S['opts'], cards=c, rec=bool(S['rec']) and sorted(S['rec']['rows'][0]['cards']) == sorted(c))); S['owned'] += [[x, ''] for x in c]; S.update(phase='foe', opts=[], rec=None)
        elif a == 'takeins':
            i, c = d['ins'], d.get('to')
            if S['phase'] != 'ins' or i not in R.IID or i not in S['opts']: raise ValueError('請從目前的候選銘文中選擇')
            if c:
                if c not in own(): raise ValueError('沒有這張卡')
                if R.IID[i] in B.C[R.CID[c]]: raise ValueError('%s不能裝%s（和原本的技能衝突）' % (N.c(c), N.i(i)))
            old = own().get(c); S['owned'] = [[x, i if x == c else y] for x, y in S['owned']]; S['log'].append(dict(stage=S['stage'], kind='ins', opts=S['opts'], ins=i, to=c, old=old, rec=bool(S['rec']) and S['rec']['rows'][0]['ins'] == i and S['rec']['rows'][0]['to'] == c)); S.update(phase='foe', opts=[], rec=None)
        elif a == 'skip':                                     # 補登：這一步在遊戲裡已經選完、不想記
            if S['phase'] not in ('ins', 'card'): raise ValueError('這一步不能略過')
            S['log'].append(dict(stage=S['stage'], kind='skip')); S.update(phase='foe', opts=[], rec=None)
        elif a == 'foe':
            if S['phase'] != 'foe': raise ValueError('請先完成上一步')
            l = int(d['lid'])
            if l not in R.level_ids(S['stage']): raise ValueError('這一關不會出現這組敵陣')
            slots = [int(x or 0) for x in d.get('slots') or []]
            allowed = R.slot_ids(l)
            if slots and (len(slots) != len(allowed) or any(x and (S['stage'] > 120 or x not in ids)
                                                         for x, ids in zip(slots, allowed))):
                raise ValueError('敵方可見的格子與本關不符')
            S.update(foe=l, slots=slots, phase='foe', team=None, rec=None); compute()
        elif a == 'useteam':
            r, k = S['rec'], int(d['k'])
            if S['phase'] != 'fight' or not r or not 0 <= k <= len(r['alt']): raise ValueError('請重新選擇隊伍')
            team = ([r['best']] + r['alt'])[k]
            if not valid_team(team): raise ValueError('隊伍已變更，請重新計算')
            S['team'] = team
        elif a in ('win', 'lose'):
            t = S['team']
            if S['phase'] != 'fight' or not valid_team(t): raise ValueError('請按目前持牌重新計算出戰隊伍')
            S['log'].append(dict(stage=S['stage'], kind='fight', lid=S['foe'], team=t['team'], sid=t['sid'], p=t['p'], win=a == 'win')); S['last'] = dict(team=t['team'], sid=t['sid'])
            if a == 'win': after_win()
            else: S['phase'] = 'lost'
        elif a in ('reset', 'refresh'):
            if not S['foe'] or S['phase'] != ('lost' if a == 'reset' else 'fight'):
                raise ValueError('這一步不能重置或刷新')
            if S['left'][a] <= 0: raise ValueError('已經用完了；再按就要花金券，先停下來')
            S['left'][a] -= 1; S['used'][a] += 1; S['log'].append(dict(stage=S['stage'], kind=a, lid=S['foe']))
            if a == 'reset' and valid_team(S['team']): S['phase'] = 'fight'
            else: S.update(phase='foe', foe=None, slots=[], team=None, rec=None); R.see()
        elif a == 'edit':                                     # 直接改持牌、關數、剩餘次數（補登或打錯）
            before = own()
            if 'owned' in d:
                L = [[c, i or ''] for c, i in d['owned']]
                if any(c not in R.CID or (i and i not in R.IID) for c, i in L) or len({c for c, _ in L}) != len(L): raise ValueError('有不認得的卡或重複的卡')
                if any(i and R.IID[i] in B.C[R.CID[c]] for c, i in L): raise ValueError('有銘文和原本的技能衝突')
                S['owned'] = L
            if 'left' in d: S['left'] = {k: max(0, min(99, int(d['left'][k]))) for k in ('reset', 'refresh')}
            if 'stage' in d:
                s = int(d['stage'])
                if not 1 <= s <= R.SECTIONS[-1][1] + 1: raise ValueError('關數超出設定範圍')
                ph = d.get('phase') or ('foe' if s == 1 else 'card' if is_card(s) else 'ins')
                if ph not in ('foe', 'card', 'ins'): raise ValueError('請指定選敵陣、選卡或選銘文')
                S.update(stage=s, phase=ph, last=None, opts=[])
            elif S['phase'] == 'open20' and S['owned']:
                S.update(phase='foe', opts=[])
            if not S['owned'] and S['phase'] != 'open20': raise ValueError('請保留至少一張持牌')
            if 'stage' in d or before != own(): reconcile()
            _R[0] = BG.sig = LASTJ[0] = None
        else: raise ValueError('不認得的動作')
    except Exception:                                         # 有錯就整個退回動作之前，不留一半
        if UNDO: x = UNDO.pop(); S = {**x, 'log': S['log'][:x['log']]}
        raise
    save()


def practice():
    """練習用：照遊戲的規則隨機出題。"""
    n = need()[0]
    if n: return dict(opts=random.sample(cand(), n))
    return dict(lid=random.choice(R.level_ids(S['stage'])))


# ---------------------------------------------------------------- 給畫面的資料
def boot():
    en = {}
    for a, b, ids in R.SECTIONS:
        for l in ids:
            if l not in en: v = R.slot_ids(l); en[l] = dict(name=R.ROG[l].get('name'), slots=[[R.NAME[i] for i in x] for x in v], ids=[list(x) for x in v])
    return dict(cards=N.CARD, ins=N.INS, sid=N.SID, foes=en, sections=[[a, b, ids] for a, b, ids in R.SECTIONS], late={c: round(picks.late(c), 2) for c in N.CARD}, ban={c: [R.INAME[i] for i in B.C[R.CID[c]] if i in R.INAME and R.INAME[i] in N.INS] for c in N.CARD if R.CID.get(c) in B.C})


_R = [None, None]


def view():
    with LOCK:
        o, s = own(), S['stage']
        with K.lock: size = sum(map(len, K.T.values()))
        key = (s, str(S['owned']), S['left']['reset'], S['left']['refresh'], size, int(time.time() / 4))
        if _R[0] != key: _R[:] = [key, picks.route(K, o, s, S['left']) if o else None]
        d = {k: S[k] for k in ('made', 'stage', 'phase', 'owned', 'left', 'opts', 'foe', 'slots', 'team', 'last', 'rec', 'used')}; j = job.NOW or LASTJ[0]
        d.update(need=need(), cand=cand(), foes=R.level_ids(s), me=R.my_level(s), foelv=R.enemy_level(s), cap=R.cap(s), job=j.view() if j else None, bg=dict(on=BG.on, doing=BG.doing, fights=job.BG['fights'], pause=job.BG['pause']), route=_R[1], phone=PHONE, undo=len(UNDO), log=S['log'][-12:], nlog=len(S['log']), wins=sum(e.get('win') is True for e in S['log']), nextcard=next(x for x in range(s + (S['phase'] not in ('card', 'ins')), s + 9) if is_card(x)))
        d['adv'] = picks.advise(_R[1], S['team']['p']) if S['phase'] == 'fight' and S['team'] else None
        if j and j.state == 'done': d['job'] = None
        return d


LASTJ = [None]
_start = job.start
def _keep(j, fn): LASTJ[0] = j; return _start(j, fn)
job.start = _keep


NICE = int(os.environ.get('SG_NICE') or 0)


def fresh(f, sec=600):
    try: return time.time() - f.stat().st_mtime < sec
    except OSError: return False


def phone_loop():
    """每分鐘看一次手機：連線、電量、溫度。低於 35% 背景先停，回到 45% 再繼續；低於 18% 或太燙就全部停，充到 24% 自己接著算（手機關機的話沒人能救）。"""
    R.RED.MINE.unlink(missing_ok=True); hard = False
    while True:
        try:
            t = subprocess.run([*R.ADB, 'shell', 'dumpsys battery'], capture_output=True, timeout=15).stdout.decode('utf-8', 'replace'); g = lambda k: int(re.search(r'^\s*%s: (\d+)' % k, t, re.M)[1]); lv, tm, mv = g('level'), g('temperature') / 10, g('voltage'); plug = bool(re.search(r'(AC|USB|Wireless) powered: true', t))
            R.NICE = 'nice -n %d ' % (NICE + (3 if fresh(R.RED.ALIVE) else 0))      # 上週的推關程式還在用同一支手機時讓它先
            hard = lv < 24 or tm >= 43 if hard else lv <= 18 or tm >= 46 or mv <= 3500 and lv < 50; low = hard or lv < (45 if job.BG['pause'] else 35) or tm >= 44; job.BG['pause'] = low; R.RED.MINE.touch() if hard else R.RED.MINE.unlink(missing_ok=True)
            PHONE.update(ok=True, level=lv, temp=tm, plug=plug, hard=hard, why=('手機太燙，全部先停，降溫後自己繼續' if tm >= 43 else '手機只剩 %d%%，全部先停，充到 24%% 會自己繼續' % lv) if hard else '背景計算先停，讓手機充電' if low else '')
        except Exception as e: PHONE.update(ok=False, why='手機沒接上，或沒開 USB 偵錯')
        time.sleep(60 if PHONE['ok'] and not hard else 8)


def phone_files():
    """手機上沒有模擬程式就補上（上週的執行檔和設定檔都留在這台電腦）。"""
    sh = lambda c: subprocess.run([*R.ADB, 'shell', c], capture_output=True, timeout=30, env=dict(os.environ, MSYS_NO_PATHCONV='1')).stdout.decode('utf-8', 'replace')
    if 'sgbatch_p' in sh('ls %s' % R.DEST) and 'base-live' in sh('ls %s' % R.DEST): return
    src = R.WORK.parent / 'rog'; sh('mkdir -p %s' % R.DEST); [subprocess.run([*R.ADB, 'push', str(src / x), R.DEST + '/'], capture_output=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')) for x in ('sgbatch_p', 'base-live')]; sh('chmod 755 %s/sgbatch_p' % R.DEST)


class H(BaseHTTPRequestHandler):
    server_version = 'dungeon'; protocol_version = 'HTTP/1.1'
    MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8'}

    def log_message(s, *a): pass

    def send(s, code, body, mime='application/json; charset=utf-8'):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode('utf-8'); s.send_response(code); s.send_header('Content-Type', mime); s.send_header('Content-Length', str(len(b))); s.send_header('Cache-Control', 'no-store'); s.send_header('X-Content-Type-Options', 'nosniff'); s.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"); s.end_headers(); s.wfile.write(b)

    def mine(s):
        """只接受這台電腦自己的網頁：擋掉別的網站偷偷送來的要求。"""
        h = {'127.0.0.1:%d' % PORT, 'localhost:%d' % PORT}; o = s.headers.get('Origin'); return s.headers.get('Host') in h and (o is None or o.split('//')[-1] in h)

    def do_GET(s):
        if not s.mine(): return s.send(403, dict(error='只給本機用'))
        p = s.path.split('?')[0]
        if p == '/favicon.ico': return s.send(204, b'', 'image/x-icon')
        if p == '/api/state': return s.send(200, view())
        if p == '/api/boot': return s.send(200, boot())
        if p == '/api/practice': return s.send(200, practice())
        f = (HERE / 'web' / (p.strip('/') or 'index.html')).resolve()
        if f.parent == HERE / 'web' and f.suffix in s.MIME and f.is_file(): return s.send(200, f.read_bytes(), s.MIME[f.suffix])
        s.send(404, dict(error='沒有這一頁'))

    def do_POST(s):
        n = int(s.headers.get('Content-Length') or 0); b = s.rfile.read(min(n, 1 << 20))
        if not s.mine() or 'json' not in (s.headers.get('Content-Type') or ''): return s.send(403, dict(error='只給本機用'))
        try:
            with LOCK: act(json.loads(b.decode('utf-8')))
            s.send(200, view())
        except (ValueError, KeyError, RuntimeError, IndexError, TypeError) as e: s.send(400, dict(error=str(e)))


BG = Bg(K, lambda: (own(), S['stage'] + (S['phase'] in ('fight',))) if S['owned'] else None)


if __name__ == '__main__':
    ThreadingHTTPServer.allow_reuse_address = False           # Windows 上不關掉的話，開第二個不會被擋
    try: srv = ThreadingHTTPServer(('127.0.0.1', PORT), H)
    except OSError:
        print('已經有一個在開了，直接打開網頁')
        if SHOW: webbrowser.open('http://127.0.0.1:%d' % PORT)
        sys.exit()
    srv.daemon_threads = True
    if R.FAKE:
        PHONE.update(ok=True, why='流程測試模式，勝率不可用於實戰')
    else:
        threading.Thread(target=phone_loop, daemon=True).start()
        try: phone_files()
        except Exception as e: print('手機還沒接上：', e)
    BG.start(); print('探地牢助手已啟動：http://127.0.0.1:%d （這個視窗不要關，關掉就停了）' % PORT, flush=True)
    if SHOW: webbrowser.open('http://127.0.0.1:%d' % PORT)
    try: srv.serve_forever()
    except KeyboardInterrupt: save(); K.save()
