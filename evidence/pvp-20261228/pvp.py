"""玩家對玩家的手機模擬：雙方都是完整陣容（卡、星、等級、銘文、兵法、首放回合、城牆）。

規則依據（原生程式 0.43.3，見 docs/pvp-20261228.md）：
  進攻方＝down，固定先手；防守方＝up。競技場防守城牆 ×1.2、跨服 ×1.5、血戰雙方 999999。
  內部 80 步＝40 回合，超時算進攻方輸。競技場走 initPlayersDef、跨服走 initPlayers(-1,-1,-1)，
  兩者傳給 BattlePlayer 的參數相同，所以都用 sgrun 的一般對戰路線（pos=-1）。
隊伍 side＝{'cards':[…], 'sid', 'lvl', 'gate', 'level'}；城牆由 level 查 ExpConfig 的 hp。
手機共用：每批開跑前等到沒有別人的模擬在跑，看電量與溫度，跑完刪掉自己的資料夾；只用 USB 裝置，不記序號。
"""
import json, os, random, re, shutil, socket, subprocess, sys, time
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/phone-native'), str(ROOT / 'src')]
os.chdir(ROOT)
import guild_instance as G  # noqa: E402

ADB = str(Path.home() / 'AppData/Local/Android/Sdk/platform-tools/adb.exe')
WORK = ROOT / 'outputs/pvp'
SMASH = {int(n.get('id')): n for n in ET.parse(G.CFG / 'SmashInfo.xml').getroot().findall('Level') if n.find('Battle') is not None}
WALL, CAP = {}, {}
for _e in ET.parse(ROOT / 'evidence/client-resources/game-google-0.43.3/assets/config/ExpConfig.xml').getroot().iter('Level'):
    _l = int(_e.get('lv').split('-')[1]); WALL[_l] = int(_e.get('hp')); CAP[_l] = int(_e.get('cost'))
MODE = {'arena': 1.2, 'cross': 1.5, 'even': 1.0, 'blood': None}
WAIT = float(os.environ.get('PVP_WAIT', 90)); CHUNK = 3000
EVOLVE = lambda lv: 7 if lv > 80 else 6 if lv > 70 else 5 if lv > 60 else 4


def card(cid, star, level, ins=0, rune=0):
    a, h = G.panel(cid, level)
    return {'uid': 0, 'id': cid, 'attack': a, 'hp': h, 'level': level, 'exp': 0, 'stars': star, 'locked': 0, 'bless': 0,
            'lucky': 0, 'evolve': EVOLVE(level), 'inscription': ins, 'rune': rune, 'skin': 0}


def mine(text, sname, gate, level=76):
    """使用者持卡：寫法同 guild_instance.team（會檢查同名、張數、統率、銘文衝突）。"""
    cards, cost = G.team(text)
    for c in cards:
        c['skin'] = 0
    return {'cards': cards, 'sid': G.SID[sname], 'lvl': 60, 'gate': gate, 'level': level, 'cost': cost}


def proxy(gid, level, plv, gate=3, seed=0):
    """闖天關敵陣當「玩家隊」替身：卡、星、銘文照設定檔，等級改成 level，兵法 60 級、首放 gate。"""
    n = SMASH[gid]; rng = random.Random(seed * 1000003 + 7); cs = []
    for c in n.find('Battle'):
        rc = c.findall('RandomCard')
        q = rng.choices(rc, [int(x.get('rate')) for x in rc])[0] if rc else c
        ins = int(q.get('ins') or 0); op = [] if rc else c.findall('Inscription')
        if op:
            ins = int(rng.choices(op, [int(x.get('rate')) for x in op])[0].get('id'))
        lv = int(q.get('level'))
        cs.append(card(int(q.get('id')), int(q.get('star')), level if lv > 1 else 1, ins))
    return {'cards': cs, 'sid': int(n.get('StrategyID')), 'lvl': 60, 'gate': gate, 'level': plv}


def body(att, dfn, mode, seed):
    m = MODE[mode]
    wa = 999999 if m is None else WALL[att['level']]
    wd = 999999 if m is None else int(WALL[dfn['level']] * m)
    b = G.payload({'info': None}, att['cards'], att['sid'], att['gate'], seed, lvl=att['lvl'], wall=wa)
    b['playerinfodown']['level'] = att['level']
    b['playerinfoup'] = {'name': 'anonymous-up', 'playerid': 0, 'level': dfn['level'], 'icon': 4, 'hp': wd,
                         'strategystartturn': dfn['gate'], 'serverid': 0,
                         'strategy': {'uid': 0, 'id': dfn['sid'], 'level': dfn['lvl'] if dfn['sid'] else 0, 'exp': 0, 'locked': 0},
                         'card': [dict(c, uid=0) for c in dfn['cards']]}
    return b


def _sh(*a, **k):
    return subprocess.run([ADB, '-d', *a], check=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'), **k)


def helper_on():
    """探地牢助手（本機 127.0.0.1:8777）開著＝使用者正在用手機，要讓。"""
    with socket.socket() as k:
        k.settimeout(0.3)
        return k.connect_ex(('127.0.0.1', 8777)) == 0


def ready():
    """探地牢助手沒開、手機上沒有別人的模擬（sgrun／sgbatch，隔 0.8 秒看兩次）、電量 ≥40%、低於 42 度才回傳；讀不到就等。"""
    t0 = time.time(); said = False
    q = "ps -A -o NAME | grep -E 'sgrun|sgbatch' | wc -l"
    while True:
        o = _sh('shell', "dumpsys battery | grep -E 'level|temperature'; %s; sleep 0.8; %s" % (q, q), stdout=subprocess.PIPE, timeout=20).stdout.decode()
        v = re.search(r'level: (\d+)\s+temperature: (\d+)\s+(\d+)\s+(\d+)', o)
        if v and int(v[1]) >= 40 and int(v[2]) < 420 and v[3] == v[4] == '0' and not helper_on():
            return int(v[1])
        if not said:
            print('等手機：電量/溫度/別人的程式', v and v.groups(), '探地牢助手開著' if helper_on() else '', flush=True); said = True
        if time.time() - t0 > WAIT:
            raise SystemExit('手機忙，這批先不跑')
        time.sleep(0.4)


def run(jobs, n, seed0, tag='p', procs=4):
    """jobs=[(進攻 side, 防守 side 或 種子→side 的函式, mode)]。同批同種子。回傳 [{win, rounds, wround, timeout}]。"""
    d = WORK / ('pvp_' + tag); shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    shutil.copytree(G.BOOT / 'config', d / 'config'); shutil.copy(G.BOOT / 'boot.txt', d)
    st = {'pos': -1, 'hp': 0, 'base': 0, 'max_turns': 80}
    lines = []
    for j, (a, u, mode) in enumerate(jobs):
        for q in range(n):
            x = seed0 + q; A = a(x) if callable(a) else a; U = u(x) if callable(u) else u
            lines.append(G.case_line(j * n + q, str(j), st, body(A, U, mode, x), A['cards'], U['cards']))
    parts = [lines[i:i + CHUNK] for i in range(0, len(lines), CHUNK)]
    for i, x in enumerate(parts):
        (d / ('p%d' % i)).mkdir()
        (d / ('p%d' % i) / 'cases.tsv').write_text('\n'.join(x) + '\n', encoding='utf-8', newline='\n')
    rem = G.DEST + '/' + d.name; t = 0.0
    _sh('shell', 'rm -rf ' + rem)
    try:
        _sh('push', str(d), G.DEST + '/', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        _sh('shell', 'cd %s && for p in p*; do ln -s ../config $p/config; ln -s ../boot.txt $p/boot.txt; done' % rem)
        with open(d / 'result.jsonl', 'wb') as fh:
            for i in range(len(parts)):  # 每段約 10 秒，每段都重新確認手機空閒
                ready(); t0 = time.time()
                _sh('shell', 'cd %s && nice -n 19 ./sgrun libMyGame.so %s/p%d -j %d' % (G.DEST, d.name, i, procs),
                    stdout=fh, stderr=subprocess.DEVNULL, timeout=170)
                fh.flush(); t += time.time() - t0
    finally:
        _sh('shell', 'rm -rf ' + rem)
    R = [{'win': 0, 'rounds': 0, 'wround': 0, 'timeout': 0, 'n': 0} for _ in jobs]
    for l in open(d / 'result.jsonl', encoding='utf-8', errors='ignore'):
        if l[0] != '{':
            continue
        o = json.loads(l)
        if 'error' in o:
            raise SystemExit(str(o)[:300])
        r = R[o['index'] // n]; r['n'] += 1; r['win'] += o['down_win']; r['rounds'] += o['ui_round']
        r['timeout'] += o['time_over']; r['wround'] += o['ui_round'] * o['down_win']
    assert all(r['n'] == n for r in R), '場數不齊 %s' % [r['n'] for r in R][:20]
    print('%s：%d 場，手機 %.1f 秒' % (tag, len(jobs) * n, t), flush=True)
    return R
