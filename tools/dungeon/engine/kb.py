"""好隊的骨架：每組敵陣過去找到的好隊（卡的順序、兵法），新的一輪持牌不同時拿來改成現有的卡當起點，不用每次從零找。
build：從 2026-12-25 那輪的隊庫和全卡池搜尋整理成 kb.json；add：把一輪打完的隊庫（know.json）和實際打過的隊（page.json 的紀錄）也加進來，可以一次給好幾個檔。
learn：助手按「新的一輪」時自動把剛打完這輪的好隊記在這台電腦（WORK/kb-own.json），下一輪一起當起點。"""
import collections, glob, json, os, random, sys
from pathlib import Path
import rogsim as R

F = Path(os.environ.get('SG_KB') or R.HERE / 'kb.json'); BK = ((1, 60), (61, 120), (121, 200), (201, 300), (301, 9999))
OWN = R.WORK / 'kb-own.json'


def read(f):
    try: return {int(l): v for l, v in json.loads(f.read_text(encoding='utf-8')).items()}
    except Exception: return {}


KB, MINE = read(F), read(OWN)                               # {敵陣: [[卡名…], 兵法, 關數, 勝率]}：程式附的、這台電腦自己打過的


def rows(l, T):
    """這組敵陣的骨架，關數接近的在前；同一隊只留關數最接近的那筆。"""
    out = {}
    for r in sorted([*KB.get(l, ()), *MINE.get(l, ())], key=lambda r: abs(r[2] - T)): out.setdefault((tuple(r[0]), r[1]), r)
    return list(out.values())


def seeds(own, l, T, C=None, n=36, rng=random):
    """改成現有的牌：少的卡用現有的常用卡補進同一格（補兩種），也試不補。回傳 [(隊, 兵法)]。C＝{卡: 權重}。"""
    out = {}; have = list(own); w0 = [.03 + (C or {}).get(c, 0) for c in have]
    for names, sid, _, _ in rows(l, T)[:n]:
        k = [c for c in names if c in own]
        if len(k) < 3: continue
        out[(tuple((c, own[c]) for c in k), sid)] = 1
        if len(k) == len(names): continue
        for _ in range(2):
            u, used = [], set(k)
            for c in names:
                if c not in own:
                    i = rng.choices(range(len(have)), [0 if h in used else w for h, w in zip(have, w0)])[0] if len(used) < len(have) else None
                    if i is None: continue
                    c = have[i]; used.add(c)
                u.append(c)
            out[(tuple((c, own[c]) for c in u), sid)] = 1
    return list(out)


def pick(L, k=22):
    """L＝[(勝率, 卡名 tuple, 兵法, 關數)]：好的、而且彼此不要太像。"""
    out = []
    for p, t, sid, T in sorted(L, key=lambda x: -x[0]):
        if sum(len(set(t) & set(u[0])) >= len(t) - 1 for u in out) >= 2: continue
        out.append([list(t), sid, T, round(p, 3)])
        if len(out) == k: break
    return out


def save(D, f=None):
    out = {}
    for l, L in D.items():
        v = []
        for a, b in BK:
            z = [r for r in L if a <= r[3] <= b and len(set(r[1])) == len(r[1]) and all(c in R.CID for c in r[1])]
            if z: m = max(r[0] for r in z); v += pick([r for r in z if r[0] >= m * .5 and r[0] > .02])
        if v: out[l] = v
    (f or F).write_text('{\n' + ',\n'.join('"%d": %s' % (l, json.dumps(v, ensure_ascii=False, separators=(',', ':'))) for l, v in sorted(out.items())) + '\n}\n', encoding='utf-8', newline='\n'); return out


def build(W):
    D = collections.defaultdict(list); nm = lambda t: tuple(x if isinstance(x, str) else x[0] if isinstance(x[0], str) else R.NAME[x[0]] for x in t)
    for f in glob.glob(W + 'lib.d/*.json'):
        for t, sid, p, T in json.load(open(f, encoding='utf-8')): D[int(f.replace('\\', '/').split('/')[-1][:-5])].append((p, nm(t), sid, T))
    for f in glob.glob(W + 'draft-*.jsonl'):
        for x in open(f, encoding='utf-8'):
            if x.endswith('\n'): z = json.loads(x); D[z['l']] += [(p, nm(t), sid, z.get('T', 114)) for t, sid, p in z['teams']]
    for f in glob.glob(W + 'fp*-*.json') + glob.glob(W + 'ceil-*.json'):
        T = int(''.join(c for c in f.replace('\\', '/').split('/')[-1].split('-')[0] if c.isdigit()) or 200)
        try: [D[int(l)].append((x[0], nm(x[1][0]), x[1][1], T)) for l, v in json.load(open(f, encoding='utf-8')).items() for x in v.get('top') or v.get('good') or []]
        except Exception as e: print('略過', f, repr(e)[:80])
    for x in open(W + 'openuse.jsonl', encoding='utf-8'): z = json.loads(x); D[z['l']] += [(z['p'], tuple(t), z['sid'], z['st']) for t in z['decks'][:4]]
    for f in glob.glob(W + 'rp*.jsonl'):
        for x in open(f, encoding='utf-8'):
            z = json.loads(x)
            if 'deck' in z: D[z['l']].append((z['p'], nm(z['deck']), z['sid'], z['st']))
    for e in json.load(open(W + 'run.json', encoding='utf-8'))['log']:
        if 'deck' in e: D[e['lid']].append((e['p'], tuple(e['deck']), e['sid'], e['stage']))
    return save(D)


def add(*fs):
    """把一輪的隊庫、打過的隊加進骨架。"""
    D = collections.defaultdict(list); [D[l].append((r[3], tuple(r[0]), r[1], r[2])) for l, v in KB.items() for r in v]; nm = lambda t: tuple(c for c, _ in t)
    for f in fs:
        d = json.load(open(f, encoding='utf-8'))
        for k, v in d.get('T', {}).items(): l, T = map(int, k.split(',')); D[l] += [(w / n, nm(t), sid, T) for t, sid, w, n, *_ in v if n >= 100]
        for e in d.get('log', ()):
            if e['kind'] == 'fight' and e['win']: D[R.base(e['lid'])].append((e['p'], nm(e['team']), e['sid'], e['stage']))
    return save(D)


def learn(T, log):
    """把剛打完的一輪記下來。T＝隊庫 Know.T，log＝這一輪的紀錄。"""
    global MINE
    D = collections.defaultdict(list); [D[l].append((r[3], tuple(r[0]), r[1], r[2])) for l, v in MINE.items() for r in v]; nm = lambda t: tuple(c for c, _ in t)
    for (l, X), v in T.items():
        if l not in R.VIRT: D[l] += [(r[0] / r[1], nm(t), sid, X) for (t, sid), r in v.items() if r[1] >= 100]
    for e in log:
        if e['kind'] == 'fight' and e['win']: D[R.base(e['lid'])].append((e['p'], nm(e['team']), e['sid'], e['stage']))
    if D: MINE = save(D, OWN)


if __name__ == '__main__':
    o = build(sys.argv[2]) if sys.argv[1] == 'build' else add(*sys.argv[2:]); print(len(o), '組敵陣，共', sum(map(len, o.values())), '個骨架')
    for a, b, ids in R.SECTIONS: print(a, b, '有骨架的 %d／%d' % (sum(l in o for l in ids), len(ids)))
