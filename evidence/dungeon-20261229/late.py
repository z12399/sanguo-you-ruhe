"""真手機：最後那段（第 301 關後 39 組敵陣）從空隊庫開始，多久全部算到；接著在第 371～398 關各選幾次，看視窗截到第 400 關會不會改變選擇。"""
import json, os, socket, sys, time, urllib.request
E_ = 'E:/sanguo-you-ruhe/.claude/worktrees/beautiful-galileo-9aae89/tools/dungeon/engine'; sys.path.insert(0, E_); os.chdir(E_)
B = 'http://127.0.0.1:8778/api/'; T0 = time.time()
def call(p, d=None):
    r = urllib.request.Request(B + p, json.dumps(d).encode() if d is not None else None, {'Content-Type': 'application/json'} if d is not None else {}); return json.loads(urllib.request.urlopen(r, timeout=60).read())
def busy():
    with socket.socket() as s: s.settimeout(.3); return s.connect_ex(('127.0.0.1', 8777)) == 0
def say(*a): print('%5.0f 秒' % (time.time() - T0), *a, flush=True)
def guard():
    if busy(): say('使用者開了助手，停止測試'); sys.exit(3)
own = [[c, i] for c, i in json.load(open('E:/sanguo-you-ruhe/outputs/phone-native/dungeon-test/page-20261228-081724.json', encoding='utf-8'))['owned'] if c != '魔*孟获']
def jump(s): return call('do', dict(act='edit', stage=s, owned=own, left=dict(reset=3, refresh=9)))
s = jump(371); say('跳到第', s['stage'], '關', s['phase'], len(s['owned']), '張卡（沒有魔孟獲），隊庫是空的'); last = None; full = None
while time.time() - T0 < 150:
    guard(); s = call('state'); r = s.get('route') or {}; x = [(q['known'], q['n']) for q in r.get('sections', [])]
    if x != last: say('已算到的敵陣', x, '還缺', len(r.get('miss', [])), '｜平均', [q['avg'] for q in r.get('sections', [])]); last = x
    if x and x[0][0] == x[0][1] and full is None: full = time.time(); say('39 組都有了')
    if full and time.time() - full > 45: break
    time.sleep(1)
import know, picks, rogsim as R
O = {c: i for c, i in own}
for st in (371, 398, 386):
    guard(); s = jump(st); o = call('practice')['opts']; call('do', dict(act='opts', opts=o)); call('do', dict(act='calc'))
    while True:
        time.sleep(1); guard(); s = call('state')
        if not s['job'] or s['job']['state'] != 'run': break
    rec = s['rec']; time.sleep(4); K = know.Know(); card = s['phase'] == 'card'; H = picks.horizon(st, card); a, b = know.points(st, H), know.points(st, min(H, 401 - st))
    if not card: a, b = picks.slim(a), picks.slim(b)
    def g(pts, q): b0 = K.base(pts, O); return K.spend(pts, b0) - K.spend(pts, K.base(pts, {**O, **q}))
    rows = [({x['cards'][0]: ''}, x['cards'][0], x['gain']) for x in rec['rows']] if card else [({x['to']: x['ins']}, x['ins'] + '→' + x['to'], x['gain']) for x in rec['rows'] if x['to']]
    v = [(n, gn, g(a, q), g(b, q)) for q, n, gn in rows]; m = max(range(len(v)), key=lambda k: v[k][2]); n_ = max(range(len(v)), key=lambda k: v[k][3])
    say('第', st, '關', '選卡' if card else '選銘文', '助手選', v[0][0], '｜視窗到第', st + H - 1, '關最好：', v[m][0], '｜截到第 400 關最好：', v[n_][0], '｜一樣' if m == n_ else '｜不同，截掉後的分數差 %.3f 次' % (v[n_][3] - v[m][3])); [print('        %-16s 助手 %.2f　重算：全視窗 %.3f　截到 400：%.3f' % x) for x in v]
say('結束')
