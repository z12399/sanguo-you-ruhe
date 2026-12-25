"""後期強卡＋開局 20 張一起放進池子，對每組敵陣找最佳陣容，看開局的牌有沒有被選上（含盧植三人組）。"""
import collections, json, sys, rogsim as R, opt
st, part, k = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
LATE = {'左慈':['神速','假死5','多重5'],'庞德':['假死5','神速','冥阵'],'童渊':['神速','假死5','冥阵'],'徐庶':['神速','假死5'],'鞠义':['还魂','神速'],
        '董袭':['神速','假死5'],'曹仁':['冥阵','神速'],'司马徽':['假死5','冥阵'],'庞统':['还魂','花魂'],'张温':['假死5','神速'],'南华':['多重5','冥阵'],
        '于吉':['重生5','豪气'],'王越':['豪气','重生5'],'辛宪英':['多重5','神速'],'甄姬':['多重5','豪气'],'贾诩':['重生5','还魂'],'严颜':['重生5','多重5'],
        '诸葛亮':['神速','多重5'],'周泰':['假死5','神速'],'法正':['多重5','神速']}
O = '华佗 甘宁 皇甫嵩 孟优 花曼 孙策 董卓 张宝 朵思大王 乐进 貂蝉 卢植 太史享 凌统 文鸳 于禁 张春华 孙匡 孙静 朱俊'.split()
C = R.conflicts()
ent = [(n, i) for n, v in LATE.items() for i in v if R.IID[i] not in C[R.CID[n]]]
ent += [(n, i) for n in O for i in ('神速', '冥阵', '多重5') if R.IID[i] not in C[R.CID[n]]]
for l in R.level_ids(st)[part::k]:
    o = opt.Opt(ent, st, [l], tag='cu%d' % part)
    trio = [(tuple(o.owned.index(x) for x in t), s, 0) for s in (16, 8, 1) for t in (
        [('卢植','神速'),('皇甫嵩','神速'),('朱俊','神速'),('庞德','假死5'),('左慈','神速'),('童渊','神速'),('鞠义','还魂'),('徐庶','神速')],
        [('皇甫嵩','神速'),('卢植','神速'),('朱俊','神速'),('左慈','神速'),('庞德','假死5'),('司马徽','假死5'),('鞠义','还魂'),('董袭','神速')])]
    r = o.search(seeds=trio, iters=9, wide=300, per0=8, secs=26, final=300, quiet=True)
    p, c = r[0]; near = [x for q, x in r if q >= p - .06]
    json.dump(dict(st=st, l=l, p=p, decks=[[o.owned[i] for i in x[0]] for x in near], sids=[x[1] for x in near]), open(R.WORK / ('cu%d-%d.json' % (st, l)), 'w', encoding='utf-8'), ensure_ascii=False)
    print(st, l, R.ROG[l].get('name'), '%.0f%%' % (100 * p), o.text(c), '| 三人組最佳 %.0f%%' % (100 * max(o.stat[x][0] / o.stat[x][1] for x in trio)), flush=True)
