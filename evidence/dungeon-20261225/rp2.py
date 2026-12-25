"""已定的開局 8 張＋照規則隨機補牌（帶雜訊偏好強卡），量第 75／110 關每張卡進最佳隊的比率。
用法：python rp2.py <關數> <標籤> <秒數>；附加到 WORK/rp2.jsonl"""
import json, math, random, sys, time
import rogsim as R, opt, rp

O8 = '甘宁 孟优 朵思大王 于禁 张宝 卢植 皇甫嵩 孙匡'.split()
W = {}
for n, v in {'张温': .8, '左慈': .8, '司马徽': .7, '庞德': .7, '于吉': .7, '南华': .6, '庞统': .5, '鞠义': .5, '王越': .45, '甄姬': .5, '辛宪英': .5, '法正': .4, '严颜': .4, '童渊': .4,
             '贾诩': .4, '诸葛亮': .35, '周泰': .4, '曹仁': .4, '徐庶': .35, '马腾': .4, '孙坚': .35, '周瑜': .4, '太史慈': .35, '伏皇后': .8, '朱然': .7, '诸葛果': .7, '小乔': .4, '董袭': .35}.items(): W[n] = v


def collection(rng, stage):
    own = [R.CID[n] for n in O8]
    w = lambda i: W.get(R.NAME[i], .22) * math.exp(rng.gauss(0, .6))
    for s in range(5, stage, 5):
        k, m = (8, 2) if s < 100 else (5, 1)
        own += sorted([i for i in rng.sample(R.POOL[rp.poolof(s)], k) if i not in own], key=w, reverse=True)[:m]
    out = []
    for i in own:
        opts = set()
        for _ in range(3):
            x = rng.choice(rp.TIER[rng.choice([5] if stage <= 55 else [5, 5, 6])])
            if x not in rp.C[i]: opts.add(x)
        out += [(i, x) for x in (opts or {0})]
    return own, out


if __name__ == '__main__':
    st, tag, secs = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    rng = random.Random(sum(map(ord, tag)) * 104729 + st); t0 = time.time(); lids = R.level_ids(st)
    while time.time() - t0 < secs:
        own, ent = collection(rng, st); l = rng.choice(lids)
        o = opt.Opt(ent, st, [l], tag='r2' + tag, sids=[16, 8, 5, 1, 3, 6, 7, 2, 12, 15, 14, 13, 9])
        r = o.search(iters=7, wide=260, per0=8, secs=13, final=200, quiet=True); p, c = r[0]
        near = [x for q, x in r if q >= p - .06]
        with open(R.WORK / 'rp2.jsonl', 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(dict(st=st, l=l, p=p, own=[R.NAME[i] for i in own], sid=c[1],
                                     decks=[[[R.NAME[o.enc[i][0]], R.INAME.get(o.enc[i][2], '')] for i in x[0]] for x in near]), ensure_ascii=False) + '\n')
