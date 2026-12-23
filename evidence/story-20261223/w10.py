from w4 import *
v=sys.argv[1]; src=Path('outputs/cx84/base'); d=OUT/('cfg_send'+v)
if d.exists(): shutil.rmtree(d)
d.mkdir(); shutil.copytree(src/'config',d/'config')
b=(d/'config/CardSkill.xml').read_bytes(); old=hashlib.sha256(b).hexdigest(); on=len(b)
i=b.index('Name="传送3"'.encode()); j=b.index(b'<param1 Value="85"/>',i); assert j-i<700
b=b[:j]+('<param1 Value="%s"/>'%v).encode()+b[j+len(b'<param1 Value="85"/>'):]
(d/'config/CardSkill.xml').write_bytes(b)
t=(src/'boot.txt').read_bytes(); a=('CardSkill.xml %d %s'%(on,old)).encode(); assert t.count(a)==1
(d/'boot.txt').write_bytes(t.replace(a,('CardSkill.xml %d %s'%(len(b),hashlib.sha256(b).hexdigest())).encode()))
st.CFG=d
Y=[5,145,191,213,220,229,100,175]
run('w10_'+v,K,[(Y,3,3)],71900000,2048)
r=summary('w10_'+v,show=False)[0]; print('送還',v,'%d/%d %.1f%%±%.1f 回%.1f 破牆%.0f%%'%(r['wins'],r['n'],100*r['rate'],100*r['ci'],r['rnd'],100*r['wallbreak']/r['n']))
