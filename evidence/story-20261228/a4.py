from nh import *
tag=sys.argv[1]; k=int(sys.argv[2]); n=int(sys.argv[3])
P={}
for i in map(int,sys.argv[4].split(',')):
    for t in json.loads((OUT/('s1_%d.json'%i)).read_text())[2][:k]: P[json.dumps(t[:2])]=t
V=[tuple(t) for t in P.values()]
run(tag,K,V,300000000,n); rep(tag,12)
