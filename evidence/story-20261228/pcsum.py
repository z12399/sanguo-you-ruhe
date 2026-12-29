"""電腦端批次彙整：python pcsum.py 資料夾 隊伍檔"""
import sys,re,glob,collections
d=collections.defaultdict(list); L=[l.strip() for l in open(sys.argv[2],encoding='utf8') if l.strip()]
for f in glob.glob(sys.argv[1]+'/*.txt'):
    for l in open(f,encoding='utf8'):
        if '種子' in l: d[int(l.split()[0])].append((float(re.search(r'剩(\d+)萬',l)[1]),float(re.search(r'結束R([\d.]+)',l)[1]),len(re.findall('王',re.search(r'吃\[(.*?)\]',l)[1]))))
for k in sorted(d):
    v=d[k]; dm=[5e4-x[0] for x in v]; w=sum(x[0]<=0 for x in v)
    print('%d %d場 平均%.2f億 最高%.2f億 打死%d(%.0f%%) 剩<1億 %d  吃王越平均%.1f %s'%(k,len(v),sum(dm)/len(v)/1e4,max(dm)/1e4,w,100*w/len(v),sum(x[0]<1e4 for x in v),sum(x[2] for x in v)/len(v),L[k]))
