"""探地牢助手：本機網頁的後端。只在這台電腦（127.0.0.1）開，手機只負責模擬，不碰遊戲。
啟動：python tools/dungeon/server.py（或雙擊 探地牢助手.bat）→ http://127.0.0.1:8777"""
import copy, json, os, random, re, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE / 'engine'))
import where
if where.missing(): print('助手還不能開：', *('・' + x for x in where.missing()), sep='\n'); sys.exit(1)
import rogsim as R, brain as B, offer, job, kb, know, picks, open8, names as N
from bg import Bg, MANY, SCAN_FROM

VER = str(int(time.time())); PORT = int(os.environ.get('SG_PORT') or 8777); F = R.WORK / 'page.json'; LOCK = threading.RLock(); SHOW = '--no-browser' not in sys.argv and not os.environ.get('SG_NOBROWSER')
new = lambda: dict(v=1, made=time.strftime('%Y-%m-%d %H:%M'), stage=1, phase='open20', owned=[], left=dict(reset=10, refresh=10), opts=[], foe=None, slots=[], team=None, last=None, rec=None, log=[], used=dict(reset=0, refresh=0))
UF = R.WORK / 'page-undo.json'; WARN = ['']


def load():
    """讀上次的紀錄。讀不出來就把原檔改名留著、在畫面上說清楚，不要默默從頭開始。"""
    if not F.exists(): return new(), []
    try:
        d = json.loads(F.read_text(encoding='utf-8')); assert isinstance(d.get('owned'), list) and isinstance(d.get('stage'), int) and isinstance(d.get('left'), dict)
    except Exception:
        b = F.with_name('page-讀不出來-%s.json' % time.strftime('%Y%m%d-%H%M%S')); F.replace(b); WARN[0] = '上次的紀錄讀不出來，原檔留在 %s。這次從開局開始，要接著打請按「改持牌／關數」。' % b.name; return new(), []
    try: u = json.loads(UF.read_text(encoding='utf-8')); u = u if isinstance(u, list) else []
    except Exception: u = []
    return {**new(), **d}, [x for x in u if x.get('made') == d.get('made') and x.get('log', 0) <= len(d.get('log', []))]


S, UNDO = load()
K = know.Know(); PHONE = dict(ok=None, level=None, temp=None, plug=None, hard=False, why='')
own = lambda: {c: i for c, i in S['owned']}
is_card = lambda s: s > 1 and (s - 1) % 5 == 0               # 第 6、11、16… 關前是選卡，其他是選銘文，第 1 關前沒有
poolno = R.poolno


def need():
    """(要點出幾個候選, 要拿幾個)。拿過的卡不會再出現，第 386 關起卡池剩不到 5 張，剩幾張就點幾張。"""
    n, k = {'open20': (20, 8), 'card': (8, 2) if S['stage'] <= 100 else (5, 1), 'ins': (5, 1)}.get(S['phase'], (0, 0))
    if S['phase'] == 'card': m = len(cand()); return min(n, m), min(k, m)
    return n, k


def save():
    job.store(F, S, True); job.store(UF, UNDO[-30:])


def snap():
    UNDO.append(copy.deepcopy({**S, 'log': len(S['log'])})); del UNDO[:-300]


def cand():
    """這個畫面可以點的東西（簡體鍵）。"""
    s, have = S['stage'], own()
    if S['phase'] == 'open20': return [R.NAME[i] for i in R.POOL[0]]
    if S['phase'] == 'card': return [R.NAME[i] for i in R.POOL[poolno(s - 1)] if R.NAME[i] not in have]
    if S['phase'] == 'ins': return list(offer.off_names(s).values())
    return []


_UP = [None, None]


def lifts(o, s, ins):
    """可以直接升級的銘文（picks.lifts），隊庫沒變就不重算。"""
    k = (s, str(S['owned']), sum(map(len, K.T.values())), int(time.time() / 20))
    if _UP[0] != k: _UP[:] = [k, picks.lifts(K, o, s, [(i, c) for i in ins for c in o if o[c] and R.IID[i] not in B.C[R.CID[c]]])]
    return _UP[1]


def useful(ahead=False):
    """選銘文的畫面用（第 51 關起）：背景已經把全部銘文對現在的牌試過，這裡只列用得到的。ahead＝還沒輪到選銘文也先列（右邊的「下次最想要的銘文」）。
    rows＝[[銘文, 裝在, 少用幾次, 會蓋掉什麼, 其中多少是後段才用到的, 1＝同效果的升級版]]，好的在前；left＝還有幾個沒試過（0 才能照這張表選）；wait＝剛換過、還沒重算的卡。"""
    s, o, q = S['stage'] + (ahead and S['phase'] in ('fight', 'foe', 'lost')), own(), K.scan; s += is_card(s) * ahead
    if S['phase'] != 'ins' and not ahead or s < SCAN_FROM: return None
    ins = [i for i in offer.off_names(s).values() if i in R.IID]; wait = [c for c in o if not q or q['own'].get(c) != o[c]]
    if not q or len(wait) > MANY: return dict(rows=[], left=len(ins), total=len(ins), wait=[])
    no = picks.blocked(o, s, () if ahead else [c for c, _ in (S['last'] or {}).get('team', []) if c in o]); up = lifts(o, s, ins); G = {(i, c): g for i, c, g in q['gain'] if i in ins and c in o and c not in wait}; best = {}
    for i, c in {*G, *up}:
        g = G.get((i, c), 0.); late = picks.late_gain((i, c), o, s); u = up.get((i, c))
        if u is not None: g = w = max(picks.LIFT, max(0., g - late) + late)      # 同效果的升級版：沒有理由不裝
        else: w = g - picks.OVER * bool(o[c])
        if w >= picks.SKIP and not no(i, c): best[i] = max(best.get(i, (0, 0)), (w + picks.LIFT * (u is not None), u or 0, w, round(g, 3), c, round(late, 3), int(u is not None)))      # 裝給誰：升級多加一點，和 picks.pick_ins 一樣
    return dict(rows=[[i, c, g, o[c], late, up1] for i, (_, _, _, g, c, late, up1) in sorted(best.items(), key=lambda x: (-x[1][2], -x[1][1]))], left=sum(i not in q['at'] for i in ins), total=len(ins), wait=wait)


def want(o, s):
    """右邊的「現在最想要的」：和左邊選卡、選銘文同一套算法，所以兩邊不會說不同的話（使用者 2027-01-01：右邊列的和左邊算出來的對不起來）。"""
    q = useful(S['phase'] != 'ins'); ins = q['rows'] if q else picks.wanted_ins(K, o, s) if o else []; return dict(cards=picks.wanted(K, o, s + (S['phase'] in ('fight', 'foe', 'lost'))) if o else [], ins=ins[:6], left=q['left'] if q else 0)


def basis(): return json.dumps([S['stage'], S['phase'] if S['phase'] not in ('foe', 'fight', 'lost') else 'foe', S['owned'], sorted(S['opts']), S['foe'], S['slots']], ensure_ascii=False)      # 這次計算用到的東西；算完時和開始時不一樣，結果就不能用


def after_win():
    S['stage'] += 1; S.update(phase='card' if is_card(S['stage']) else 'ins', opts=[], foe=None, slots=[], rec=None, team=None)


# ---------------------------------------------------------------- 使用者的動作
def compute(more=0):
    """依目前畫面開始一個計算。"""
    o, s, ph = own(), S['stage'], S['phase']; opts = list(S['opts']); n, k = need()
    if ph == 'card' and n <= k: raise ValueError('卡池只剩這幾張，不用算，直接拿就好' if n else '卡池的卡都拿完了，按「略過這一步」')
    if ph in ('open20', 'card', 'ins') and len(opts) != n and not (ph == 'ins' and s >= SCAN_FROM and opts): raise ValueError('要點滿 %d 個，現在 %d 個' % (n, len(opts)))      # 第 51 關起，知道沒用的銘文可以不點
    if ph == 'open20': j = job.Job('open8', '開局 20 選 8', open8.STEPS); fn = lambda j: open8.solve(j, K, opts)
    elif ph == 'ins': dep = [c for c, _ in (S['last'] or {}).get('team', []) if c in o]; j = job.Job('ins', '第 %d 關前：銘文 %d 選 1' % (s, len(opts)), picks.INS_STEPS); fn = lambda j: picks.pick_ins(j, K, o, opts, s, dep)
    elif ph == 'card': j = job.Job('card%d' % k, '第 %d 關前：%d 張選 %d 張' % (s, n, k), picks.CARD_STEPS); fn = lambda j: picks.pick_cards(j, K, o, opts, s, k)
    elif ph in ('foe', 'fight', 'lost') and S['foe']:
        lid = S['foe']; prev = [x for x in (S['last'] or {}).get('team', []) if x[0] in o]; v = R.virt(lid, S['slots']); j = job.Job('foe', '第 %d 關：%s' % (s, N.foe(lid)), picks.FOE_STEPS); fn = lambda j: picks.lineup(j, K, o, s, v, prev, more)
    else: raise ValueError('還沒選好要算什麼')

    b0 = basis()

    def go(j):
        r = fn(j)
        with LOCK:
            if basis() != b0: j.note = '算到一半資料改了，這次的結果不算'; return True
            S['rec'] = dict(phase=ph, opts=opts, secs=round(time.time() - j.t0), early=j.want, **r)
            if ph in ('foe', 'fight', 'lost'): S['team'] = r['best']; S['phase'] = 'lost' if ph == 'lost' else 'fight'
            save()
        K.save(); return True
    S['rec'] = None if ph != 'fight' else S['rec']; job.start(j, go)


def act(d):
    global S
    a = d.get('act'); busy = job.NOW is not None
    if a == 'stop':
        if job.NOW: job.NOW.want = True
        return
    if a == 'bg': BG.on = bool(d.get('on')); return
    if a == 'opts':
        c = set(cand()); L = [x for x in dict.fromkeys(d['opts']) if x in c][:need()[0]]
        if busy and sorted(L) == sorted(S['opts']): return
    if busy: raise ValueError('還在計算，先等它跑完或按「不等了」')
    if a == 'opts':
        S['opts'] = L; S['rec'] = None if S['rec'] and sorted(S['rec'].get('opts', [])) != sorted(L) else S['rec']; save(); return
    if a == 'calc': compute(float(d.get('more') or 0)); save(); return
    if a == 'undo':
        if not UNDO: raise ValueError('沒有上一步了')
        x = UNDO.pop(); log = S['log'][:x['log']]; S = {**x, 'log': log}; save(); return
    snap()
    try:
        if a == 'new':
            (R.WORK / ('page-%s.json' % time.strftime('%Y%m%d-%H%M%S'))).write_text(json.dumps(S, ensure_ascii=False), encoding='utf-8')
            try: kb.learn(K.T, S['log'])                      # 這輪的好隊留給下一輪當起點；記不下來也照樣開新的一輪
            except Exception as e: print('這一輪的好隊沒有記下來：%r' % e, flush=True)
            S = new(); UNDO.clear(); K.reset(); WARN[0] = ''
        elif a == 'take8':
            c = list(dict.fromkeys(d['cards']))
            if len(c) != 8 or S['phase'] != 'open20': raise ValueError('要剛好 8 張')
            S['log'].append(dict(stage=0, kind='open', opts=S['opts'], cards=c, rec=bool(S['rec']) and sorted(S['rec']['rows'][0]['cards']) == sorted(c))); S.update(owned=[[x, ''] for x in c], phase='foe', opts=[], rec=None)
        elif a == 'takecards':
            c = list(dict.fromkeys(d['cards'])); k = need()[1]
            if S['phase'] != 'card' or len(c) != k or any(x in own() for x in c): raise ValueError('要剛好 %d 張、而且是還沒有的卡' % k)
            S['log'].append(dict(stage=S['stage'], kind='card', opts=S['opts'], cards=c, rec=bool(S['rec']) and sorted(S['rec']['rows'][0]['cards']) == sorted(c))); S['owned'] += [[x, ''] for x in c]; S.update(phase='foe', opts=[], rec=None)
        elif a == 'takeins':
            i, c = d['ins'], d.get('to')
            if S['phase'] != 'ins' or i not in R.IID: raise ValueError('現在不是選銘文')
            if c:
                if c not in own(): raise ValueError('沒有這張卡')
                if R.IID[i] in B.C[R.CID[c]]: raise ValueError('%s不能裝%s（和原本的技能衝突）' % (N.c(c), N.i(i)))
            old = own().get(c); q = useful() if not S['rec'] else None; ok = bool(S['rec']) and not S['rec'].get('skip') and S['rec']['rows'][0]['ins'] == i and S['rec']['rows'][0]['to'] == c or any([i, c] == x[:2] for x in (q or {}).get('rows', []))
            S['owned'] = [[x, i if x == c else y] for x, y in S['owned']]; S['log'].append(dict(stage=S['stage'], kind='ins', opts=S['opts'] or [i], ins=i, to=c, old=old, rec=ok, **({'list': len(q['rows'])} if q else {}))); S.update(phase='foe', opts=[], rec=None)      # list＝照「用得到的」那張表選的，當時表上有幾個
        elif a == 'noins':                                    # 這次不選銘文（遊戲可以放棄）
            if S['phase'] != 'ins': raise ValueError('現在不是選銘文')
            q = useful() if not S['rec'] else None; S['log'].append(dict(stage=S['stage'], kind='ins', opts=S['opts'], ins='', to=None, old=None, rec=bool(S['rec'].get('skip') if S['rec'] else q and not q['left']), **({'list': len(q['rows'])} if q else {}))); S.update(phase='foe', opts=[], rec=None)
        elif a == 'skip':                                     # 補登：這一步在遊戲裡已經選完、不想記
            if S['phase'] not in ('ins', 'card'): raise ValueError('這一步不能略過')
            S['log'].append(dict(stage=S['stage'], kind='skip')); S.update(phase='foe', opts=[], rec=None)
        elif a == 'foe':
            l = int(d['lid'])
            if l not in R.level_ids(S['stage']): raise ValueError('這一關不會出現這組敵陣')
            S.update(foe=l, slots=[int(x or 0) for x in d.get('slots') or []], phase='foe', team=None, rec=None); compute()
        elif a == 'useteam':
            r = S['rec']; S['team'] = ([r['best']] + r['alt'])[int(d['k'])]
        elif a in ('win', 'lose'):
            t = S['team']
            if S['phase'] != 'fight' or not t: raise ValueError('還沒有這一關的隊')
            if any(own().get(c) != (i or '') for c, i in t['team']): raise ValueError('這隊和現在的持牌對不起來，請重新選敵陣再算一次')
            S['log'].append(dict(stage=S['stage'], kind='fight', lid=S['foe'], team=t['team'], sid=t['sid'], p=t['p'], win=a == 'win')); S['last'] = dict(team=t['team'], sid=t['sid'])
            if a == 'win': after_win()
            else: S['phase'] = 'lost'
        elif a in ('reset', 'refresh'):
            if a == 'reset' and S['phase'] != 'lost': raise ValueError('打輸了才需要重置')
            if a == 'refresh' and (S['phase'] == 'lost' or not S['foe']): raise ValueError('輸了要先按重置，才能刷新' if S['phase'] == 'lost' else '先點這一關的對手，再記刷新')
            if S['left'][a] <= 0: raise ValueError('已經用完了；再按就要花金券，先停下來')
            S['left'][a] -= 1; S['used'][a] += 1; S['log'].append(dict(stage=S['stage'], kind=a, lid=S['foe']))
            if a == 'reset': S['phase'] = 'fight'
            else: S.update(phase='foe', foe=None, slots=[], team=None, rec=None)
        elif a == 'edit':                                     # 直接改持牌、關數、剩餘次數（補登或打錯）
            if 'owned' in d:
                L = [[c, i or ''] for c, i in d['owned']]
                if any(c not in R.CID or (i and i not in R.IID) for c, i in L) or len({c for c, _ in L}) != len(L): raise ValueError('有不認得的卡或重複的卡')
                if L != S['owned']: S.update(owned=L, rec=None, team=None); S.update(phase='foe', foe=None, slots=[]) if S['phase'] in ('fight', 'lost') else None      # 牌換了：舊隊、舊建議都作廢，這一關重新點對手
            if 'left' in d: S['left'] = {k: max(0, min(99, int(d['left'][k]))) for k in ('reset', 'refresh')}
            if 'stage' in d: s = max(1, int(d['stage'])); S.update(stage=s, phase=d.get('phase') or ('foe' if s == 1 else 'card' if is_card(s) else 'ins'), opts=[], foe=None, slots=[], team=None, rec=None)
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
    return dict(ver=VER, cards=N.CARD, ins=N.INS, sid=N.SID, foes=en, sections=[[a, b, ids] for a, b, ids in R.SECTIONS], late={c: round(picks.late(c), 2) for c in N.CARD}, key=picks.keys(), ban={c: [R.INAME[i] for i in B.C[R.CID[c]] if i in R.INAME and R.INAME[i] in N.INS] for c in N.CARD if R.CID.get(c) in B.C})


_R = [None, None, None, None]


def view():
    with LOCK:
        o, s = own(), S['stage']; left = (S['left']['reset'], S['left']['refresh']); key = (s, str(S['owned']), left, sum(map(len, K.T.values())), int(time.time() / 6))
        if _R[0] != key: _R[:] = [key, *(picks.route(K, o, s, left) if o else (None, None)), want(o, s)]
        d = {k: S[k] for k in ('made', 'stage', 'phase', 'owned', 'left', 'opts', 'foe', 'slots', 'team', 'last', 'rec', 'used')}; j = job.NOW or LASTJ[0]; d['ver'] = VER
        d.update(need=need(), cand=cand(), scan=useful(), foes=R.level_ids(s), me=R.my_level(s), foelv=R.enemy_level(s), cap=R.cap(s), job=j.view() if j else None, bg=dict(on=BG.on, doing=BG.doing, fights=job.BG['fights'], pause=job.BG['pause']), route=_R[1], want=_R[3], phone=PHONE, warn=WARN[0], adv=picks.advise(_R[2], S['team']['p'], *left) if S['team'] and S['phase'] == 'fight' and _R[2] else None, undo=len(UNDO), log=S['log'][-12:], nlog=len(S['log']), wins=sum(e.get('win') is True for e in S['log']), nextcard=next(x for x in range(s + (S['phase'] not in ('card', 'ins')), s + 9) if is_card(x)))
        if j and j is not job.NOW and j.state == 'done': d['job'] = None
        return d


LASTJ = [None]
_start = job.start
def _keep(j, fn): LASTJ[0] = j; return _start(j, fn)
job.start = _keep


def phone_loop():
    """每 20 秒看一次手機：連線、電量、電池和機身溫度。低於 35% 背景先停，回到 45% 再繼續；機身 46.5 度（手機自己的過熱第 4 級約 46.7）背景也先停，降到 45 度再繼續；
    低於 18% 或太燙就全部停，充到 24% 自己接著算（手機關機的話沒人能救）。"""
    R.RED.MINE.unlink(missing_ok=True); hard = hot = False
    while True:
        try:
            t = subprocess.run([*R.ADB, 'shell', 'dumpsys battery; dumpsys thermalservice | grep mName=SKIN'], capture_output=True, timeout=15).stdout.decode('utf-8', 'replace'); sk = float(([0] + re.findall(r'mValue=([\d.]+)[^\n]*mName=SKIN', t))[-1]); hot = sk >= (45 if hot else 46.5); g = lambda k: int(re.search(r'^\s*%s: (\d+)' % k, t, re.M)[1]); lv, tm, mv = g('level'), g('temperature') / 10, g('voltage'); plug = bool(re.search(r'(AC|USB|Wireless) powered: true', t))
            hard = lv < 24 or tm >= 43 or sk >= 46 if hard else lv <= 18 or tm >= 46 or sk >= 48.5 or mv <= 3500 and lv < 50; few = lv < (45 if PHONE.get('few') else 35); low = hard or few or hot or tm >= 44; job.BG['pause'] = low; R.RED.MINE.touch() if hard else R.RED.MINE.unlink(missing_ok=True)
            PHONE.update(ok=True, level=lv, temp=tm, skin=sk, few=few, plug=plug, hard=hard, why=('手機太燙，全部先停，降溫後自己繼續' if tm >= 43 or sk >= 46 else '手機只剩 %d%%，全部先停，充到 24%% 會自己繼續' % lv) if hard else '背景計算先停，讓手機充電' if few else '手機有點燙，背景計算先停一下，降溫後自己繼續' if low else '')
        except Exception as e: PHONE.update(ok=False, why='手機沒接上，或沒開 USB 偵錯')
        time.sleep(20 if PHONE['ok'] and not hard else 8)


def phone_files():
    """手機上少了模擬程式就補上（執行檔、設定檔、遊戲的戰鬥程式都有備份在這台電腦）。只動自己的資料夾。"""
    e = dict(os.environ, MSYS_NO_PATHCONV='1'); sh = lambda c: subprocess.run([*R.ADB, 'shell', c], capture_output=True, timeout=30, env=e).stdout.decode('utf-8', 'replace'); up = R.DEST.rsplit('/', 1)[0]
    src = R.WORK.parent / 'rog'; have = sh('mkdir -p %s; ls %s; echo ==; ls %s' % (R.DEST, R.DEST, up))
    if '==' not in have: raise RuntimeError('手機沒接上，或沒開 USB 偵錯')
    mine, top = have.split('=='); need = [(src / x, R.DEST) for x in ('sgbatch_p', 'base-live') if x not in mine.split()] + ([(R.LIB, up)] if 'libMyGame.so' not in top.split() else [])
    for f, to in need:
        if not f.exists(): raise RuntimeError('手機上少了 %s，電腦上的備份也找不到（%s）' % (f.name, f))
        print('手機上少了 %s，補上去…' % f.name, flush=True); r = subprocess.run([*R.ADB, 'push', str(f), to + '/'], capture_output=True, env=e, timeout=300)
        if r.returncode: raise RuntimeError('補 %s 失敗：%s' % (f.name, r.stderr.decode('utf-8', 'replace')[-120:]))
    if need: sh('chmod 755 %s/sgbatch_p' % R.DEST)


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
        except (ValueError, KeyError, RuntimeError, IndexError) as e: s.send(400, dict(error=str(e)))


BG = Bg(K, lambda: (own(), S['stage'] + (S['phase'] in ('fight',))) if S['owned'] else None)


if __name__ == '__main__':
    ThreadingHTTPServer.allow_reuse_address = False           # Windows 上不關掉的話，開第二個不會被擋
    try: srv = ThreadingHTTPServer(('127.0.0.1', PORT), H)
    except OSError:
        print('已經有一個在開了，直接打開網頁')
        if SHOW: webbrowser.open('http://127.0.0.1:%d' % PORT)
        sys.exit()
    srv.daemon_threads = True; threading.Thread(target=phone_loop, daemon=True).start()
    try: phone_files()
    except Exception as e: print('手機還沒接上：', e)
    BG.start(); print('探地牢助手已啟動：http://127.0.0.1:%d （這個視窗不要關，關掉就停了）' % PORT, flush=True)
    if SHOW: webbrowser.open('http://127.0.0.1:%d' % PORT)
    try: srv.serve_forever()
    except KeyboardInterrupt: save(); K.save()
