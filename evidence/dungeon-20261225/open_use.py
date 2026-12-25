"""開局 20 張全留＋照規則隨機補的牌：第 45／90 關最佳陣容會用到 20 張裡的哪幾張。"""
import json, random, sys, time, rogsim as R, opt, rp
O = ['华佗','甘宁','皇甫嵩','孟优','花曼','孙策','董卓','张宝','朵思大王','乐进','貂蝉','卢植','太史享','凌统','文鸳','于禁','张春华','孙匡','孙静','朱俊']
st, tag, secs = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rng = random.Random(st * 31 + ord(tag[0])); t0 = time.time(); C = rp.C
while time.time() - t0 < secs:
    own = [R.CID[n] for n in O]
    for s in range(5, st, 5):
        k, m = (8, 2) if s < 100 else (5, 1)
        own += rng.sample([i for i in rng.sample(R.POOL[rp.poolof(s)], k) if i not in own], m)
    ent = []
    for i in own:
        opts = {x for x in (rng.choice(rp.TIER[5 if st < 55 or rng.random() < .67 else 6]) for _ in range(4)) if x not in C[i]}
        ent += [(i, x) for x in (opts or {0})]
    l = rng.choice(R.level_ids(st))
    o = opt.Opt(ent, st, [l], tag='ou' + tag, sids=[16, 8, 1, 3, 5, 6, 7, 2])
    r = o.search(iters=5, wide=240, per0=8, secs=12, final=200, quiet=True); p, c = r[0]
    near = [x for q, x in r if q >= p - .06]
    with open(R.WORK / 'openuse.jsonl', 'a', encoding='utf-8') as fh:
        fh.write(json.dumps(dict(st=st, l=l, p=p, own=[R.NAME[i] for i in own[20:]], sid=c[1],
                                 decks=[[R.NAME[o.enc[i][0]] for i in x[0]] for x in near]), ensure_ascii=False) + '\n')
