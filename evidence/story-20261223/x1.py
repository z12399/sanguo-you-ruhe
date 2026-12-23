from climb import *
k=sys.argv[1]; rounds=int(sys.argv[2]); s0=int(sys.argv[3])
extra=[[5,145,191,213,220,229,100,175],[145,191,213,220,229,100,175,277],[206,220,150,90,82,187,145,210],[206,145,150,187,220,152,325,211],[206,254,187,220,202,325,215,192],[229,187,215,211,103,143,67,90],[145,220,213,229,211,187,150,82],[206,220,187,82,145,150,90,229]]
seeds=[]
for t in list(T.values())+extra:
    try:
        if valid(k,t) and t not in seeds: seeds.append(t)
    except KeyError: pass
climb('x1_'+k,k,seeds,[8,11,3,5] if need(k)[0]!=7 else [0],rounds,s0)
