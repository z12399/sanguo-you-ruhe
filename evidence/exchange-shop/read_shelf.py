"""唯讀：從正在顯示的兌換商店畫面物件讀出架上商品（編號、花費、內容、庫存、更新時間）。

用法：python read_shelf.py <本機私有資料夾>（要有當次遊戲程序的 image.json；遊戲停在兌換商店頁）。約 9 秒，不點畫面。
"""
import json,struct,sys,re,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'src'))
from sanguo.read_only_memory import AdbReadOnlyMemory
P=Path(sys.argv[1]); im=json.loads((P/'image.json').read_text('utf8')); B=im['base']
ADB=str(Path.home()/'AppData/Local/Android/Sdk/platform-tools/adb.exe')
maps=subprocess.run([ADB,'-s','emulator-5582','shell','cat',f"/proc/{im['process']}/maps"],capture_output=True,timeout=20).stdout.decode('utf8','replace')
VT=struct.pack('<Q',B+18650688+16)
seg=[(int(a,16),int(b,16)) for a,b,n in re.findall(r'^([0-9a-f]+)-([0-9a-f]+) rw-p \S+ \S+ \d+ +(\[anon:scudo:primary\])',maps.replace('\r',''),re.M)]
t=time.time(); hits=[]
with AdbReadOnlyMemory(ADB,im['process'],deadline_seconds=20) as rd:
    for a,b in seg:
        for o in range(a,b,1<<20):
            n=min(1<<20,b-o)
            try: d=rd(o,n)
            except Exception: continue
            i=d.find(VT)
            while i>=0: hits.append(o+i); i=d.find(VT,i+1)
    print('掃描',sum(b-a for a,b in seg)//2**20,'MB',round(time.time()-t,1),'秒，物件',[hex(h) for h in hits])
    def cstr(raw,off):
        if raw[off]&1:
            n,p=struct.unpack_from('<QQ',raw,off+8); return rd(p,n).decode('utf8','replace')
        return raw[off+1:off+1+(raw[off]>>1)].decode('utf8','replace')
    for h in hits:
        try: b,e,c=struct.unpack('<QQQ',rd(h+0x1e8,24))
        except Exception: continue
        if not (0<e-b<20000 and (e-b)%8==0): continue
        raw=rd(b,e-b); (P/'shelf-raw.bin').write_bytes(raw)
        for st in (0x90,0x98,0xa0,0xa8,0xb0): 
            if (e-b)%st==0: print('可能每筆大小',hex(st),(e-b)//st)
        st=0x90 if (e-b)%0x90==0 else 0x98
        for i in range((e-b)//st):
            r=raw[i*st:(i+1)*st]; print('\n#',i,'編號',struct.unpack_from('<i',r,0)[0],'標題',cstr(r,8),'其他數字',struct.unpack_from('<6i',r,0x38))
            for nm,o in (('左欄',0x50),('右欄',0x70)):
                vb,ve,_=struct.unpack_from('<QQQ',r,o+8)
                if not 0<=ve-vb<8000: print(nm,'無法讀'); continue
                g=rd(vb,ve-vb) if ve>vb else b''
                for sz in (0xd8,0xe0,0xe8,0xf0,0x100):
                    if len(g)%sz==0 and g:
                        for k in range(len(g)//sz): q=g[k*sz:(k+1)*sz]; print('  ',nm,hex(sz),{hex(x):struct.unpack_from('<i',q,x)[0] for x in range(0,sz-3,4) if 0<abs(struct.unpack_from('<i',q,x)[0])<10**7})
                        break
