"""唯讀抓兵法、卡魂、丹藥、禮券、銘文背包與資源欄位，寫成本機 extra.json（含帳號編號，不入 Git）。

用法：python evidence/roster-20261225/read_tables.py <本機私有資料夾>   （裡面要先有當次遊戲程序的 image.json）
約 2 秒。只讀記憶體，不點畫面、不寫入遊戲。
"""
import json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'src'))
from sanguo.read_only_memory import AdbReadOnlyMemory
P=Path(sys.argv[1]); im=json.loads((P/'image.json').read_text('utf8'))
C=im['base']+0x126D590
ADB=str(Path.home()/'AppData/Local/Android/Sdk/platform-tools/adb.exe')
def tree(rd,off,size,keyoff,bits):
    h=C+off; begin,root,count=struct.unpack('<QQQ',rd(h,24))
    if count==0 and root==0 and begin==h+8: return []
    if not(0<count<20000): return None
    out,todo=[],[(root,h+8)]
    while todo:
        n,par=todo.pop(); d=rd(n,size); l,r,p=struct.unpack_from('<QQQ',d)
        if p!=par or len(out)>count: raise ValueError('壞樹 %x'%off)
        out.append((struct.unpack_from('<q' if bits==64 else '<i',d,keyoff)[0],d)); todo+=[(c,n) for c in (l,r) if c]
    assert len(out)==count; return sorted(out,key=lambda x:x[0])
res={}
with AdbReadOnlyMemory(ADB,im['process'],deadline_seconds=20) as rd:
    res['ints']=rd(C,0x140).hex()
    st=tree(rd,0x13D8,0x40,0x20,64); res['strategies']=[(k,d[0x28:0x40].hex()) for k,d in st]
    for off in (0x13F0,0x1408,0x1420,0x1438,0x1450,0x1468,0x1480,0x1498,0x14B0):
        try: t=tree(rd,off,0x30,0x1c,32); res[hex(off)]=None if t is None else [(k,d[0x20:0x30].hex()) for k,d in t]
        except Exception as e: res[hex(off)]='錯誤 '+type(e).__name__
(P/'extra.json').write_text(json.dumps(res,indent=0),encoding='utf8')
for k,v in res.items(): print(k, len(v) if isinstance(v,list) else (v if k!='ints' else ''), (v[:3] if isinstance(v,list) and k!='strategies' else ''))
b=bytes.fromhex(res['ints'])
print({hex(o):struct.unpack_from('<i',b,o)[0] for o in range(0x40,0x140,4) if struct.unpack_from('<i',b,o)[0]})
