"""探地牢模擬（2026-12-25 版）。範本在電腦組好，亂數帶與彙整在手機端（sgbatch）做。

本版更正的設定（依據見 docs/dungeon-eval-20261214.md）：
  敵方等級＝關數＋39；敵城牆＝ExpConfig hp[等級−1]，90 級後 87000＋3000×(等級−90)；
  敵方兵法首次回合取 RogInfo 的 AI 欄位（舊版用 0，太早）；雙方 evolve＝0（與實戰紀錄相同）；
  我方等級＝50＋(關數−1)//5，上限 90；我方城牆＝ExpConfig hp[等級]；統率上限＝ExpConfig cost[等級]。
卡名、銘文名一律簡體（與設定檔相同）。
"""
import csv, json, os, random, re, subprocess, time, xml.etree.ElementTree as ET
import base64, gzip, threading, hashlib
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LIVE = Path(os.environ.get('SG_LIVE') or 'E:/sanguo-you-ruhe/outputs/live-config-20261225/config')      # 從實機抓的設定檔；遊戲改版後重抓，改這個環境變數
WORK = Path(os.environ.get('SG_WORK') or 'E:/sanguo-you-ruhe/outputs/phone-native/dungeon')               # 這一輪的紀錄、隊庫、計畫都在這裡，和舊的推關程式（rog）分開
FAKE = os.environ.get('SG_FAKE') == '1'
if FAKE and not os.environ.get('SG_WORK'):
    WORK = WORK.with_name('dungeon-fake')
WORK.mkdir(parents=True, exist_ok=True)
EXP = REPO / 'evidence/client-resources/game-google-0.43.3/assets/config/ExpConfig.xml'
ADB = [os.environ.get('SG_ADB') or 'C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb.exe', '-s', os.environ.get('SG_PHONE') or 'R5CT120ZJLY']
DEST = '/data/local/tmp/sg/dungeon'
TURNS = 80
INS_COST = {1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 3, 8: 3}      # CommonConfig.xml 的 InscriptionCost；7＝帶「#」、8＝帶「*」

_card = {}
for c in ET.parse(LIVE / 'CardBaseInfo.xml').getroot().iter('Card'):
    _card[int(c.get('ID'))] = c.attrib
_skill = {}
for s in ET.parse(LIVE / 'CardSkill.xml').getroot().iter('Skill'):
    _skill.setdefault(int(s.get('ID')), s.attrib)
_root = ET.parse(LIVE / 'Inscription.xml').getroot()
INS = {int(x.get('id')): int(x.get('rare')) for x in _root.find('InscriptionList') if x.get('id') != '0'}
INAME = {i: _skill[i]['Name'] for i in INS if i in _skill}
IID = {}
for i, n in INAME.items(): IID.setdefault(n, i)
POOL = {int(p.get('type')): [int(x.get('id')) for x in p] for p in ET.parse(LIVE / 'CardPool.xml').getroot().findall('Rog')}
POOL_IDS = sorted({i for v in POOL.values() for i in v})
NAME = {i: _card[i]['Name'] for i in _card}
CID = {}
for i in POOL_IDS: CID.setdefault(NAME[i], i)
STAR = {i: int(_card[i].get('maxstar') or 5) for i in _card}
COST = {i: int(_card[i]['cost']) for i in _card}

# ExpConfig：row 'i-(i+1)' → cost/hp，索引＝等級
_EXPROW = {}
for e in ET.parse(EXP).getroot().iter():
    a = e.attrib
    if 'hp' in a and 'cost' in a:
        key = a.get('lv')
        if key: _EXPROW[int(str(key).split('-')[0])] = (int(a['cost']), int(a['hp']))


def wall_index(i):
    return _EXPROW[i][1] if i <= 89 and i in _EXPROW else 87000 + 3000 * (i - 89)


def data(n):
    """數值表：工作資料夾裡有新算的就用新的，沒有就用專案裡附的。"""
    f = WORK / n; return f if f.exists() else HERE / 'data' / n


def poolno(s): return 0 if s < 20 else 1 if s < 50 else 2 if s < 100 else 3 if s < 300 else 4      # s＝已過關數；第 301 關起是池 4（2026-12-27 實際看到關平、曹植）


class _Red:
    """手機電量太低或太燙時的停止記號：這個助手自己的，或上週推關程式的看門狗（那支還在跑才算數，免得留下舊記號把這邊卡死）。"""
    MINE, OLD, ALIVE = WORK / 'charging-hard', WORK.parent / 'rog' / 'charging-hard', WORK.parent / 'rog' / 'guard.json'

    def exists(s):
        if s.MINE.exists(): return True
        try: return s.OLD.exists() and time.time() - s.ALIVE.stat().st_mtime < 600
        except OSError: return False


RED = _Red()
LVCAP = int((WORK / 'lvcap').read_text()) if (WORK / 'lvcap').exists() else 90      # 遊戲程式裡的上限是 90；實機若發現停在別的等級，把數字寫進 WORK/lvcap 就會整套改用
CORES = os.environ.get('SG_CORES', 'big')                 # 手機核心分工（2026-12-26 量測）：big＝4 顆大核心 5,500 場／秒、淨電流 -480 mA；little＝4 顆省電核心 1,830 場／秒、+365 mA（邊算邊充）；all＝8 核 6,000 場／秒、-660 mA
PRE = {'big': ('taskset f0 ', 4), 'little': ('taskset 0f ', 4), 'all': ('', 8)}
NICE = 'nice -n %s ' % os.environ['SG_NICE'] if os.environ.get('SG_NICE') else ''      # 次要的搜尋設 SG_NICE=10，讓全局計畫和挑選先用到核心


def my_level(stage): return min(LVCAP, 50 + (stage - 1) // 5)
def my_wall(stage): return _EXPROW[min(my_level(stage), max(_EXPROW))][1]      # 我方城牆查表，表只到 Lv89；第 201 關起 Lv90 畫面仍是 87,000，不是 90,000（2026-12-27 對過第 260、304、306 關的畫面）
def cap(stage): return _EXPROW[min(my_level(stage), max(_EXPROW))][0]


def enemy_level(stage):
    """敵方等級：第 101 關前每關 +1（關數＋39），第 102 關起每關 +2（2×關數－62）。2026-12-26 逐張勝利截圖核對第 60～165 關都相符
    （設定檔裡一律寫 70，成長是伺服器算的）。第 200 關後可能再變陡：畫面讀到的等級記在 WORK/enemylv.json，由 real_level／virtual 換算，這裡永遠是公式。"""
    return stage + 39 if stage <= 101 else 2 * stage - 62


def real_level(stage):
    """實際第 stage 關的敵方等級：量到和公式不同就用量到的，之後照最後兩筆的斜率往後推。"""
    if ELV and stage > max(ELV):
        a = max(ELV); k = ELV[a] - ELV[a - 1] if a - 1 in ELV else 2; return ELV[a] + max(2, k) * (stage - a)
    return ELV.get(stage, enemy_level(stage))


def virtual(stage):
    """把實際第 stage 關換成「同樣敵方等級」的公式關數。模擬、隊庫、規劃一律用公式關數；第 201 關後我方固定 Lv90，所以只看敵方等級就等價。
    沒有量到不同的等級時就是原本的關數。"""
    return stage if stage <= 200 or not ELV else max(201, -(-(real_level(stage) + 62) // 2))


ELV, _elv = {}, [None]


def reload_levels():
    """重讀實測的敵方等級（推關程式發現和公式不同時會寫進 enemylv.json）；有變就清掉暫存，回傳 True。"""
    f = WORK / 'enemylv.json'; t = f.stat().st_mtime if f.exists() else None
    if t == _elv[0]: return False
    _elv[0] = t; ELV.clear(); ELV.update({int(k): v for k, v in json.loads(f.read_text()).items()} if t else {}); _enemy.cache_clear(); return True


def saw_level(stage, lv):
    """第 stage 關畫面上敵方是 Lv lv：和公式不同就連同前一關的等級一起記下，之後照新的斜率往後推。回傳有沒有改。"""
    if lv == real_level(stage): return False
    d = {**ELV, stage: lv}; d.setdefault(stage - 1, real_level(stage - 1)); (WORK / 'enemylv.json').write_text(json.dumps({str(k): d[k] for k in sorted(d)})); return reload_levels()


def enemy_wall(stage): return wall_index(enemy_level(stage) - 1)


ROG, SECTIONS = {}, []          # SECTIONS＝[(起, 訖, [敵陣 id])]，RogInfo 原文
_rr = ET.parse(LIVE / 'RogInfo.xml').getroot()
for n in _rr.iter('Level'):
    if n.find('Battle') is not None: ROG[int(n.get('id'))] = n
for sec in _rr.findall('Section'):
    SECTIONS.append((int(sec.get('start')), int(sec.get('end')), [int(n.get('id')) for n in sec.findall('Level')]))


def level_ids(stage):
    """第 stage 關會遇到的敵陣。設定的區段是用「已過關數」算：2026-12-25 第 10 關實際遇到第一段的公孫瓚。"""
    return next(v for a, b, v in SECTIONS if a <= max(1, stage - 1) <= b)


# 只向同一個工作的執行緒傳遞眼前可見的格子，背景規劃一律按未知處理。
_visibility = threading.local()


def visible():
    return getattr(_visibility, 'slots', (None, ()))


def see(lid=None, ids=None):
    _visibility.slots = (lid, tuple(ids)) if lid is not None and any(ids or ()) else (None, ())


def seen_slots(lid):
    target, ids = visible()
    return ids if lid == target else ()


def slot_ids(lid):
    """每一格可能出現的卡牌編號。"""
    return [{int(x.get('id')) for x in (c.findall('RandomCard') or [c])} for c in ROG[lid].find('Battle')]


def weighted(nodes):
    if not nodes:
        return [(None, Fraction(1))]
    rates = [int(x.get('rate')) for x in nodes]
    total = sum(rates)
    return [(x, Fraction(w, total)) for x, w in zip(nodes, rates) if w]


@lru_cache(512)
def variants(lid, seen=()):
    """按設定列舉卡片及銘文，合併完全相同的版本。可見卡只限制該格。"""
    result = {(): Fraction(1)}
    for pos, card in enumerate(ROG[lid].find('Battle')):
        choices = card.findall('RandomCard')
        if choices and seen and seen[pos]:
            choices = [c for c in choices if int(c.get('id')) == seen[pos]]
            if not choices:
                raise ValueError('指定的卡不在這個隨機格內')
        slot = defaultdict(Fraction)
        for alt, p in weighted(choices):
            src = card if alt is None else alt
            for inscription, q in weighted(src.findall('Inscription')):
                ins = int(inscription.get('id') if inscription is not None else src.get('ins') or 0)
                slot[int(src.get('id')), int(src.get('star')), ins] += p * q
        result = {t + (c,): p * q for t, p in result.items() for c, q in slot.items()}
    return tuple(result.items())


def enemy_versions(lid):
    return tuple(t for t, _ in variants(lid, seen_slots(lid)))


@lru_cache(4096)
def allocation(lid, seen, n, seed):
    """按權重分層取樣。同批各隊共用版本，小批隨種子輪換。總場數不變。"""
    if n < 1:
        raise ValueError('場數必須為正')
    panel = variants(lid, seen)
    if len(panel) == 1:
        return ((0, n),)
    rng = random.Random(seed * 1000003 + lid)
    order = list(range(len(panel)))
    rng.shuffle(order)
    remainder = Fraction(rng.getrandbits(32), 2**32)
    counts = []
    for i in order:
        remainder += n * panel[i][1]
        m = int(remainder)
        remainder -= m
        if m:
            counts.append((i, m))
    return tuple(counts)


def config_id():
    """不同戰鬥設定、取樣版本及測試模式不共用舊勝率。"""
    digest = hashlib.sha256(f'panel-v2:{LVCAP}:{TURNS}:{FAKE}'.encode())
    for f in [EXP, *sorted(LIVE.glob('*.xml'))]:
        digest.update(f.name.encode())
        digest.update(f.read_bytes())
    return digest.hexdigest()


CONFIG_ID = config_id()


def _cards_json(cards, lv):
    return '[' + ','.join('{"uid":0,"id":%d,"attack":0.0,"hp":0.0,"level":%d,"exp":0,"stars":%d,"locked":0,"bless":0,"lucky":0,'
                          '"evolve":0,"inscription":%d,"rune":0,"skin":0}' % (i, lv, s, n) for i, s, n in cards) + ']'


def _fields(cards, lv):
    return [str(len(cards))] + ['%d\t%d\t%d\t%d\t0\t0' % (i, lv, s, n) for i, s, n in cards]


@lru_cache(None)
def _enemy(lid, cards, stage):
    node, lv = ROG[lid], enemy_level(stage)
    js = ('"playerinfoup":{"name":"rog","playerid":0,"level":%d,"icon":%d,"hp":%d,"strategystartturn":%d,"serverid":0,'
          '"strategy":{"uid":0,"id":%d,"level":%d,"exp":0,"locked":0},"card":%s}' % (
              lv, int(node.get('icon')), enemy_wall(stage), int(node.get('AI') or 0), int(node.get('StrategyID')),
              int(node.get('StrategyLevel')), _cards_json(cards, lv)))
    return js, '\t'.join(_fields(cards, lv))


reload_levels()


TAIL = (',"randinfo":{"vectorrandom":[@TAPE@]},"specialinfo":{"listextracard":[],"listvictoryconditon":[]},'
        '"time":{"year":0,"month":0,"day":0,"hour":0,"minute":0,"second":0},"turnofstrategy":[]}')
PATH = 'attributed/replay/' + '0' * 64 + '.json'


def deck(cards):
    """[(卡名或id, 銘文名或id或空)] → ((id, 星, 銘文id), ...)"""
    out = []
    for c in cards:
        n, i = (c if isinstance(c, (tuple, list)) else (c, 0))[:2]
        cid = n if isinstance(n, int) else CID[n]
        out.append((cid, STAR[cid], (i if isinstance(i, int) else IID[i]) if i else 0))
    return tuple(out)


def cost(d): return sum(COST[i] + (INS_COST[INS[n]] if n else 0) for i, _, n in d)
def show(d): return '、'.join(NAME[i] + ('[%s]' % INAME[n] if n else '') for i, _, n in d)


def _adb(*a, **k): return subprocess.run([*ADB, *a], check=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'), **k)


def template(idx, d, sid, gate, stage, lid, v, seed0, n):
    lv = my_level(stage)
    ej, ef = _enemy(lid, variants(lid, seen_slots(lid))[v][0], stage)
    js = ('{"playerinfodown":{"name":"anonymous-down","playerid":0,"level":%d,"icon":4,"hp":%d,"strategystartturn":%d,"serverid":0,'
          '"strategy":{"uid":1,"id":%d,"level":60,"exp":0,"locked":0},"card":%s},%s%s' % (
              lv, my_wall(stage), gate, sid, _cards_json(d, lv), ej, TAIL))
    return '\t'.join(['%d\t%d\t%d\t-\t%s\t-1\t0\t0\t%d' % (seed0, n, idx, PATH, TURNS), *_fields(d, lv), ef, js])


_SH, _LK = {}, threading.Lock()
LINK = dict(bad=None, lost=0.)                              # 連線狀況：bad＝從什麼時候開始連不上（或在充電）；lost＝以前總共停了幾秒，進度條要扣掉
STOP = lambda: False                                        # 上層換掉用：回傳 True 就別再等手機


def lost(): b = LINK['bad']; return LINK['lost'] + (time.time() - b if b else 0)


def _link(ok):
    with _LK:
        if ok and LINK['bad']: LINK['lost'] += time.time() - LINK['bad']; LINK['bad'] = None
        elif not ok and not LINK['bad']: LINK['bad'] = time.time()


def _nap(t):
    e = time.time() + t
    while time.time() < e:
        if STOP(): raise SystemExit('手機現在不能算，已經先停。手機接好（或充好電）後再按一次開始。')
        time.sleep(.3)


def _call(tag, data, jobs_n):
    """用常駐的 adb shell 跑一批（每個 tag 一條連線），省掉每次重開 adb 的半秒。回傳 (狀態文字, 結果)。連線斷了就重開再試一次。"""
    tag = '%s_%d' % (tag, os.getpid())                                     # 檔名帶行程編號：不同程式就算用同一個 tag 也不會互相蓋掉（2026-12-26 04:02 發生過）
    z = base64.b64encode(gzip.compress(data, 1))                          # Windows 的 adb 標準輸入遇到 0x1A 會斷，所以轉成 base64
    with _LK: q = _SH.setdefault(tag, [None, threading.Lock(), 0])
    with q[1]:
        for go in range(40):
            try:
                if q[0] is None or q[0].poll() is not None:
                    q[0] = subprocess.Popen([*ADB, 'shell', '-T', 'sh'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'), bufsize=0)
                q[2] += 1; end = '==END%d==' % q[2]; p = q[0]; f = '%s_%d' % (tag, q[2])      # 每次都用新檔名，斷線留下的舊程式寫不到這次的檔
                w = threading.Timer(1500, p.kill); w.daemon = True; w.start()                 # 25 分鐘還沒回來就當連線卡死，砍掉重連
                cmd = ('cd %s; echo ==RDY==; head -c %d | base64 -d | zcat > %s.tsv; %s./sgbatch_p ../libMyGame.so base-live %s.tsv -j %d > %s.out 2> %s.err < /dev/null; echo rc=$?; tail -1 %s.err; grep error %s.err; echo ==OUT==; cat %s.out; rm -f %s.tsv %s.out %s.err; echo %s\n'
                       % (DEST, len(z), f, NICE + PRE[CORES][0], f, min(jobs_n, PRE[CORES][1]), f, f, f, f, f, f, f, f, end)).encode()
                p.stdin.write(cmd); p.stdin.flush(); buf = b''; e = end.encode()
                while b'==RDY==' not in buf:                                  # 等對方準備好才送資料，免得 shell 把資料當指令先讀走
                    b = p.stdout.read(4096)
                    if not b: raise OSError('連線中斷')
                    buf += b
                buf = b''; m = memoryview(z)
                while m: m = m[p.stdin.write(m[:1 << 16]):]
                p.stdin.flush()
                while e not in buf[-64:]:
                    b = p.stdout.read(1 << 16)
                    if not b: raise OSError('連線中斷')
                    buf += b
                w.cancel(); _link(True); a, o = buf.decode('utf-8', 'replace').replace('\r', '').split('==OUT==\n', 1); return a, o[:o.rindex(end)]
            except (OSError, ValueError) as x:
                if q[0] is not None: q[0].kill()
                q[0] = None
                _link(False)
                if go == 39: raise SystemExit('手機連線失敗：%s' % x)
                _nap((1, 2, 5, 10, 20)[min(go, 4)])


def run(jobs, n, seed0=1, tag='b', jobs_n=8, quiet=True):
    """jobs＝[(deck, sid, gate, stage, lid)]；每個 job 共 n 場（有隨機格的敵陣把 n 分給各版本）。
    回傳 [{win, n, round, wall_down, wall_up, left_down, left_up, bits}]，同 lid 用同一組種子。"""
    lines, own = [], []
    for j, (d, sid, gate, stage, lid) in enumerate(jobs):
        for v, m in allocation(lid, seen_slots(lid), n, seed0):
            lines.append(template(len(own), d, sid, gate, stage, lid, v,
                                  seed0 * 1000003 + lid * 1009 + v * 10007, m))
            own.append(j)
    t = time.time(); got, todo, bad, r = {}, list(range(len(lines))), 0, ''
    for go in range(14):                                  # 看門狗（guard.py）亮紅燈時先等；算到一半被它停掉的那批，解除後重跑
        while RED.exists(): _link(False); _nap(5)
        if LINK['bad'] and not go: _link(True)
        r, out = _call(tag, ('\n'.join(lines[i] for i in todo) + '\n').encode('utf-8'), jobs_n); O = {int(c[0]): c for c in (l.split('\t') for l in out.splitlines() if l)}
        if 'rc=0' in r and len(O) == len(todo): got.update(O); break
        hung = {int(x) for x in re.findall(r'"index":(\d+)[^\n]*microstep', r)}      # 互相反彈、召喚不停的隊：戰鬥跑不完，沒算完的場次當輸；同一個工作行程裡被牽連的別隊重跑
        if hung and len(O) == len(todo):
            for i in todo:
                if i in hung or O[i][2] == O[i][3] or go >= 8: got[i] = O[i]
            for i in hung:
                q = jobs[own[i]]
                with open(WORK / 'hang.txt', 'a', encoding='utf-8') as f: f.write('%s 第%d關 敵%d 兵法%d 少%d/%s場 %s\n' % (time.strftime('%m-%d %H:%M'), q[3], q[4], q[1], int(O[i][2]) - int(O[i][3]), O[i][2], show(q[0])))
            todo = [i for i in todo if i not in got]
            if not todo: break
            continue
        time.sleep(3); bad += 1
        if bad > 3 or not RED.exists() and 'rc=0' not in r and bad > 1: raise SystemExit('手機端失敗：' + r[-1500:])
    if not quiet: print(r.split('\n')[1], '全程 %.1f 秒' % (time.time() - t), flush=True)
    if len(got) != len(lines): raise SystemExit('範本不齊')
    res = [dict(win=0, n=0, round=0., wall_down=0., wall_up=0., left_down=0., left_up=0., over=0, got=0, bits='') for _ in jobs]
    for i, c in sorted(got.items()):
        o = res[own[i]]; g = int(c[3])
        o['win'] += int(c[4]); o['over'] += int(c[5]); o['n'] += int(c[2]); o['got'] += g; o['bits'] += c[11].replace('x', '0')
        for key, x in zip(('round', 'wall_down', 'wall_up', 'left_down', 'left_up'), c[6:11]): o[key] += float(x) * g
    for o in res:
        for key in ('round', 'wall_down', 'wall_up', 'left_down', 'left_up'): o[key] /= max(1, o['got'])
    return res


def conflicts():
    """卡池每張卡（最高星）× 全部銘文的原生衝突表，快取在 WORK/conflict.json。"""
    p = data('conflict.json')
    if not p.exists():
        q = WORK / 'pairs.txt'
        q.write_text('\n'.join('%d %d %s' % (i, STAR[i], ' '.join(map(str, INS))) for i in POOL_IDS) + '\n', newline='\n')
        _adb('push', str(q), DEST + '/pairs.txt', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        r = _adb('shell', 'cd %s && ./sgbatch ../libMyGame.so base-live conflict pairs.txt' % DEST, capture_output=True, text=True)
        out = {}
        for l in r.stdout.split('\n'):
            w = l.split()
            if len(w) >= 2: out[w[0]] = [int(x) for x in w[2:]]
        assert len(out) == len(POOL_IDS), len(out)
        p.write_text(json.dumps(out))
    return {int(k): set(v) for k, v in json.loads(p.read_text()).items()}


if __name__ == '__main__':
    print('關 等級 城牆 統率 | 敵等 敵牆')
    for s in (1, 34, 36, 50, 60, 70, 80, 100, 120, 150, 200, 255):
        print(s, my_level(s), my_wall(s), cap(s), '|', enemy_level(s), enemy_wall(s))
    print({k: len(v) for k, v in POOL.items()}, len(POOL_IDS), len(INS))
    c = conflicts(); print('衝突數', {NAME[i]: len(c[i]) for i in list(c)[:8]})
