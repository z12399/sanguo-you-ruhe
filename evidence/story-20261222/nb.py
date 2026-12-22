import io,contextlib
from lib import *
P=[145,213,191,208,229,152,82,211,150,39,206,187,220,61,325,90,67,98,32,210,192,202,215,204,111,122,203,193,189,188,277,52,103,232,81,144,45,73,69,149,140,49,175,87,8,100,109,119,226,142,44,57,231,94]
def go(tag,k,b,s,g,start,n=48,pool=P,**kw):
    f=OUT/('%s.log'%tag)
    V=neigh(b,k,[x for x in pool if x!=0],s,g,**kw)
    print(tag,len(V),flush=True)
    run(tag,k,V,start,n); return top(tag,8)
if __name__=='__main__':
    a=sys.argv
    go(a[1],a[2],json.loads(a[3]),int(a[4]),int(a[5]),int(a[6]),int(a[7]) if len(a)>7 else 48)
