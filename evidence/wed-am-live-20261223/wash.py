"""單次混沌洗練。每次洗前確認：洗練頁、無對話框、目前銘文不是橘色兩字的未知銘文。
橘色（五階）兩字銘文：不在 known/ 就停下給人看。替換對話框（只在自己按單次洗練後出現）按確定。"""
import subprocess,time,os,sys,glob
import numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); A=['adb','-s','emulator-5582']; os.makedirs(D+'/known',exist_ok=True)
def cap():
    b=subprocess.run(A+['exec-out','screencap'],capture_output=True).stdout
    return np.frombuffer(b[len(b)-1080*1920*4:],np.uint8).reshape(1920,1080,4)[:,:,:3].astype(int)
def tap(x,y): subprocess.run(A+['shell','input','tap',str(x),str(y)])
def save(a,n): Image.fromarray(a.astype('uint8')).save(f'{D}/{n}.png')
box=lambda a:a[1232:1294,282:417]; luck=lambda a:a[1322:1372,535:680]
page=lambda a:a[395:470,390:690]
def diff(p,q): return np.abs(p-q).mean()
def orange(a):
    b=box(a); m=(b[:,:,0]>190)&(b[:,:,0]-b[:,:,2]>90)&(b[:,:,1]<170)&(b[:,:,1]>60); return m
def info(a):
    m=orange(a); n=m.sum()
    if n<150: return None
    c=np.where(m.any(0))[0]; return int(c.max()-c.min()),int(n),m
def isknown(m):
    for f in glob.glob(D+'/known/*.npy'):
        k=np.load(f); u=(k|m).sum()
        if (k&m).sum()/u>.8: return os.path.basename(f)
os.makedirs(D+'/box',exist_ok=True)
ORG=703
if __name__=='__main__':
    T=float(sys.argv[1]); mx=int(sys.argv[2]); t=time.time(); n=0; five=0
    ref=np.load(D+'/pageref.npy') if os.path.exists(D+'/pageref.npy') else None
    a=cap()
    if ref is None: ref=page(a); np.save(D+'/pageref.npy',ref)
    while time.time()-t<T and n<mx:
        if diff(page(a),ref)>12: save(a,'wstop'); print('STOP page',diff(page(a),ref),n); sys.exit()
        i=info(a)
        if i:
            k=isknown(i[2])
            five+=1
            c=np.where(i[2].any(0))[0].max(); g=i[2][:,c-19:c+1]; f=np.load(D+'/five.npy')
            if (g&f).sum()/(g|f).sum()<.75 and not k: save(a,'wstop'); np.save(D+'/cur.npy',i[2]); print('STOP not5',i[0],(g&f).sum()/(g|f).sum(),'n',n,'five',five); sys.exit()
        old=luck(a); tap(893,1467); q=time.time(); dlg=0
        while True:
            time.sleep(.15); b=cap()
            if diff(page(b),ref)>12:   # 變暗：對話框
                fr=np.r_[b[745:815,460:620].reshape(-1,3),b[1060:1130,280:420].reshape(-1,3),b[1060:1130,660:800].reshape(-1,3)]
                r=b[880:930,205:340]; og=((r[:,:,0]>190)&(r[:,:,1]<140)&(r[:,:,2]<100)).sum()
                if diff(fr,np.load(D+'/dlgframe.npy'))<=6 and og>=ORG and dlg<4: dlg+=1; tap(350,1093); time.sleep(.3); continue
                if b[840:1040,130:225].mean()<140: lim=30
                else: lim=8
                if time.time()-q>lim: save(b,'wdlg'); print('STOP other dialog n',n,og); sys.exit()
                continue
            if diff(luck(b),old)>1: break
            if time.time()-q>12: save(b,'wstop'); print('STOP nochange n',n); sys.exit()
        time.sleep(.12); a=cap(); n+=1
        with open(D+'/washlog.txt','a') as h: h.write('%d %d\n'%(time.time(),n))
        i=info(a)
        if i: Image.fromarray(box(a).astype('uint8')).save(D+'/box/%d.png'%time.time())
    save(a,'wlast'); print('ok n',n,'five',five,round(time.time()-t))
