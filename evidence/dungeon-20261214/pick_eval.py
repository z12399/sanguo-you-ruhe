"""探地牢實戰選卡／選銘文評估。
make:  python pick_eval.py make <局面.json> <spec.json>
report: python pick_eval.py report <手機結果目錄>
局面.json:
 {"stage": 下一階段代表關數, "level_ids": [敵陣 id...]（預設 100..112）, "seeds": 12, "sids": [16],
  "lineup": [["卡名","銘文名或空"], ...]   目前上場陣容（依出牌順序）,
  "bench": [["卡名","銘文"], ...]          已持有但沒上場的卡,
  "offer": ["卡名", ...]                   這次可選的卡（8 選 2）；選銘文時改給 "ins_offer": ["銘文名",...]}
每張候選卡分別試：換掉陣容中每一張、或加成第 N+1 張（不超過統率上限）；銘文則試裝到每張上場卡。
報告列出每個選項的最佳用法與相對目前陣容的勝率差。"""
import collections, csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
pool = {r['名稱']: r for r in csv.DictReader(open(HERE / 'pool-lv56.csv', encoding='utf-8'))}
INS = {}
for line in open(HERE.parent / 'dungeon-20261212/inscriptions.txt', encoding='utf-8'):
    p = line.split(' ', 3)
    if len(p) >= 3: INS.setdefault(p[2], (int(p[0]), int(p[1].replace('rare', '').rstrip('!') or 0)))
INS_COST = [0, 0, 1, 1, 2, 2, 3, 3, 4]

def cost(cards):
    return sum(int(pool[n]['統率']) + (INS_COST[INS[i][1] - 1] if i else 0) for n, i in cards)

def enc(cards):
    return [[int(pool[n]['id']), int(pool[n]['星']), INS[i][0] if i else 0] for n, i in cards]

def make(src, out):
    st = src['stage']; cap = src.get('cap', 124 + 2 * ((st - 1) // 5))
    L = [tuple(x) for x in src['lineup']]
    opts = {'目前陣容': L}
    for c in list(src.get('offer', [])) + [b[0] for b in src.get('bench', [])]:
        ins = next((b[1] for b in src.get('bench', []) if b[0] == c), '')
        tag = '持有' if ins or any(b[0] == c for b in src.get('bench', [])) else '新'
        for i, (n, _) in enumerate(L):
            opts[f'{tag}:{c}|換{n}'] = L[:i] + [(c, ins)] + L[i + 1:]
        opts[f'{tag}:{c}|加第{len(L)+1}張'] = L + [(c, ins)]
    for ins in src.get('ins_offer', []):
        for i, (n, _) in enumerate(L):
            opts[f'銘:{ins}|給{n}'] = L[:i] + [(n, ins)] + L[i + 1:]
    keep = {k: v for k, v in opts.items() if cost(v) <= cap and len(v) <= 8
            and len({n for n, _ in v}) == len(v)}
    print(f'統率上限 {cap}，目前陣容 {cost(L)}；{len(keep)} 個方案（略過超統率／重複 {len(opts)-len(keep)}）')
    variants = {f'{k}#s{s}': {'cards': enc(v), 'sid': s} for k, v in keep.items() for s in src.get('sids', [16])}
    json.dump({'stages': [st], 'level_ids': src.get('level_ids', list(range(100, 113))),
               'seeds': list(range(1, src.get('seeds', 12) + 1)), 'variants': variants},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False)

def report(d):
    g = collections.defaultdict(lambda: [0, 0])
    for l in open(Path(d) / 'phone-results.jsonl', encoding='utf-8'):
        if not l.startswith('{'): continue
        r = json.loads(l)
        if 'error' in r: continue
        k = r['label'].rsplit('/', 1)[0].split('@')[0]
        g[k][0] += r['down_win']; g[k][1] += 1
    rate = {k: w / n for k, (w, n) in g.items()}
    base = max([v for k, v in rate.items() if k.startswith('目前陣容')] or [0])
    best = {}
    for k, v in rate.items():
        opt, sid = k.rsplit('#', 1)
        name = opt.split('|')[0]
        if name not in best or v > best[name][0]: best[name] = (v, opt, sid)
    print(f'目前陣容最佳 {base*100:.1f}%')
    for name, (v, opt, sid) in sorted(best.items(), key=lambda x: -x[1][0]):
        print(f'{v*100:5.1f}% ({(v-base)*100:+5.1f})  {opt}  兵法{sid}')

if __name__ == '__main__':
    if sys.argv[1] == 'make': make(json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')), sys.argv[3])
    else: report(sys.argv[2])
