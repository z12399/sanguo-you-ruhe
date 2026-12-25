import sys, rogsim as R, opt
O = ['华佗','甘宁','皇甫嵩','孟优','花曼','孙策','董卓','张宝','朵思大王','乐进','貂蝉','卢植','太史享','凌统','文鸳','于禁','张春华','孙匡','孙静','朱俊']
for n in O: print(n, R.CID.get(n), '統', R.COST[R.CID[n]], '星', R.STAR[R.CID[n]], '池', ''.join(str(t) for t, v in R.POOL.items() if R.CID[n] in v), end=' | ')
print()
st, tag = int(sys.argv[1]), sys.argv[2]
o = opt.Opt([(n, '') for n in O], st, R.level_ids(st), tag=tag)
r = o.search(iters=6, wide=300, secs=70)
