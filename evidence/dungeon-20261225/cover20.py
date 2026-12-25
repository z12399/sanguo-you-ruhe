"""對每組早期敵陣各自搜尋最佳陣容（20 張全開），輸出各敵陣的好陣容清單，供挑 8 張。"""
import sys, json, rogsim as R, opt
O = ['华佗','甘宁','皇甫嵩','孟优','花曼','孙策','董卓','张宝','朵思大王','乐进','貂蝉','卢植','太史享','凌统','文鸳','于禁','张春华','孙匡','孙静','朱俊']
jobs = [(9, l) for l in range(1, 11)] + [(19, l) for l in range(51, 61)]
part, k = int(sys.argv[1]), int(sys.argv[2])
out = {}
for st, l in jobs[part::k]:
    o = opt.Opt([(n, '') for n in O], st, [l], tag='c%d' % part, sids=[16, 1, 8, 7, 3, 6, 5, 2])
    r = o.search(iters=4, wide=260, per0=10, secs=40, final=300, quiet=True)
    good = [c for c in o.top(400) if o.stat[c][1] >= 50]
    out[l] = [[o.stat[c][0], o.stat[c][1], c[0], c[1]] for c in good]
    print(st, l, R.ROG[l].get('name'), '最佳 %.0f%%' % (100 * r[0][0]), o.text(r[0][1]), flush=True)
json.dump(out, open(R.WORK / ('cover20-%d.json' % part), 'w'))
