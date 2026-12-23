"""逐筆比較兩版 XML 設定（以 ID 為鍵）。用法：cfgdiff.py 舊 新 檔名"""
import sys,xml.etree.ElementTree as ET
from pathlib import Path
import opencc; T=opencc.OpenCC('s2t').convert
a,b,f=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
def load(p):
    d={}
    for e in ET.parse(p/f).getroot().iter():
        if e.get('ID'): d.setdefault((e.tag,e.get('ID')),(dict(e.attrib),[(c.tag,dict(c.attrib),(c.text or '').strip()) for c in e]))
    return d
x,y=load(a),load(b)
print(f,'舊',len(x),'新',len(y))
for k in sorted(set(x)|set(y),key=lambda k:(k[0],int(k[1]) if k[1].isdigit() else 0)):
    if x.get(k)==y.get(k): continue
    n=(y.get(k) or x.get(k))[0].get('Name') or ''
    if k not in x: print('新增',k,T(n),{q:T(v)[:90] for q,v in y[k][0].items() if v and q not in('ID','Name')},[ (t,A) for t,A,_ in y[k][1]][:8]); continue
    if k not in y: print('刪除',k,T(n)); continue
    A,B=x[k],y[k]; out=[f'{q}: {T(A[0].get(q,""))[:110]} → {T(B[0].get(q,""))[:110]}' for q in sorted(set(A[0])|set(B[0])) if A[0].get(q)!=B[0].get(q)]
    if A[1]!=B[1]: out.append(f'參數 {[c for c in A[1] if c not in B[1]][:6]} → {[c for c in B[1] if c not in A[1]][:6]}')
    print('改',k,T(n),' ｜ '.join(out))
