"""全主線未拿星關卡：依星級條件產生候選陣容 SPEC。
用法：python allstar_gen.py OUTDIR NSEEDS
條件型別（2026-12-16 UI 讀取）：3=勝利時我方城牆≥N%、4=N 回合內勝利、7=不裝備兵法、9=蜀≥N、10=吳≥N、12=女性≥N（173 困難 UI 確認）；
8=魏≥N、11=群≥N 為類推（待驗證假設）。
陣容：條件陣營卡依優先序取 N 張，其餘由目前主線核心（群雄）補滿；統率超過 166 時從核心尾端刪卡（可少於 8 張）。"""
import json, sys, subprocess
from pathlib import Path
OUT = Path(sys.argv[1]); NS = sys.argv[2]; OUT.mkdir(exist_ok=True)
H = Path(__file__).resolve().parent
# 目前主線核心（鞠義、高順 12/16 已洗成還魂 2208；董襲神速 2201）
CORE = ['card145', 'card82', 'card150:i2208', 'card90:i2208', 'card210', 'card206:s3', 'card220:i2201', 'card187']
CORE_ALT = ['card145', 'card82', 'card150:i2208', 'card90:i2208', 'card188', 'card189', 'card210', 'card213']
FAC = {
 '魏': ['card122', 'card211', 'card203', 'card217', 'card58', 'card64', 'card66', 'card114', 'card229', 'card81', 'card86', 'card110', 'card158', 'card74', 'card123'],
 '蜀': ['card72', 'card48', 'card98', 'card152', 'card143', 'card155', 'card227', 'card140', 'card4', 'card160', 'card115', 'card32', 'card39', 'card25'],
 '吳': ['card119', 'card151', 'card192', 'card202', 'card215', 'card94', 'card92', 'card204', 'card187', 'card220:i2201', 'card52', 'card139'],
 '群': ['card145', 'card82', 'card150:i2208', 'card90:i2208', 'card210', 'card188', 'card189', 'card193', 'card208', 'card13', 'card45', 'card213', 'card120', 'card144', 'card78', 'card212'],
 '女': ['card193', 'card208', 'card211', 'card192', 'card94', 'card143'],
}
FALT = {f: v[:] for f, v in FAC.items()}
for f in FALT: FALT[f] = FALT[f][1:] + FALT[f][:1]   # 換掉第一優先的另一組
MISS = [  # (story, diff, cond)  cond=(陣營,N) / 'nostrat' / None
 (138,3,('魏',8)),(146,3,('蜀',6)),(151,3,('蜀',8)),(154,3,('蜀',8)),(155,3,('蜀',8)),(156,3,('魏',8)),
 (157,2,('群',3)),(157,3,('女',3)),(158,2,('魏',4)),(158,3,('魏',8)),(159,2,('魏',4)),(159,3,('群',4)),
 (160,3,('蜀',8)),(161,2,('吳',6)),(161,3,('吳',8)),(162,3,('蜀',8)),(163,2,('魏',6)),(163,3,('群',8)),(164,1,None),
 (165,2,('魏',5)),(165,3,('魏',6)),(166,3,('魏',6)),(167,3,('蜀',6)),(168,2,'rounds20'),(168,3,('蜀',6)),
 (169,2,'nostrat'),(169,3,('吳',6)),(170,2,'nostrat'),(170,3,('吳',6)),(171,3,('群',7)),(172,3,('魏',7)),
 (173,1,None),(173,2,'wall50'),(173,3,('女',3)),
]
def base(t): return t.split(':')[0]
ADJ = {'card150': 0, 'card90': 1, 'card220': 0}  # 洗銘文後統率差（還魂五階 +2；高順原四階 +1→+2）
def build(fpick, core, n):
    L = []
    for i, t in enumerate(fpick):
        if len(L) >= n or base(t) in {base(x) for x in L}: continue
        rest = sorted(cost[base(x)] for x in fpick[i + 1:] if base(x) not in {base(y) for y in L})[:n - len(L) - 1]
        if c(L) + cost[base(t)] + sum(rest) <= 166: L.append(t)
    for t in core:
        if len(L) >= 8: break
        if base(t) not in {base(x) for x in L}: L.append(t)
    return L
COSTX = None
cost = {r['instance']: r['cost'] for r in json.load(open(H.parents[1] / 'outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']}
def c(L): return sum(cost[base(t)] + ADJ.get(base(t), 0) for t in L)
def fit(L, keep):
    L = L[:]
    while c(L) > 166:
        for i in range(len(L) - 1, -1, -1):
            if i >= keep: L.pop(i); break
        else: return None
    return L
for st, d, cond in MISS:
    vs = {}
    sids = [8]
    if cond == 'nostrat': sids = [0]
    if isinstance(cond, tuple):
        f, n = cond
        for tag, fp, core in (('A', FAC[f], CORE), ('B', FALT[f], CORE), ('C', FAC[f], CORE_ALT)):
            L = fit(build(fp, core, n), n)
            if L: vs[tag] = L
            if L and tag == 'A': vs['A反'] = L[n:] + L[:n]
    else:
        vs = {'T': CORE, 'T2': CORE_ALT}
    args = []
    for tag, L in vs.items():
        for sid in sids: args.append('%s-s%d=%s' % (tag, sid, ','.join(L)))
    json.dump(vs, open(OUT / ("v%d_%d.json" % (st, d)), "w"))
    tagf = OUT / ('a%d_%d.json' % (st, d))
    r = subprocess.run(['python', str(H / 'mks.py'), str(tagf), str(st), str(d), NS, str(sids[0])] + args, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=H.parents[1], env=dict(__import__('os').environ, PYTHONIOENCODING='utf-8'))
    print(st, d, cond, r.stdout.strip().replace('\n', ' '), {k: c(v) for k, v in vs.items()})
