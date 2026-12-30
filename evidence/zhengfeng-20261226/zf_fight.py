# 用法: python zf_fight.py 節點x 節點y 標籤 ；點關卡→存佈陣截圖→挑戰→自動→2倍速→等回到地圖
import subprocess,sys,time,shutil
from PIL import Image, ImageChops, ImageStat
D='E:/sanguo-you-ruhe-local/shots-20261211/'
def g(*a): subprocess.run(['sh',D+'g.sh',*map(str,a)],stdout=subprocess.DEVNULL)
def shot(): g('shot'); return Image.open(D+'v.jpg').convert('RGB')
def wall(im):
    return sum(1 for x in range(125,250) for y in (803,804) if (lambda p:p[0]>170 and p[1]<80 and p[2]<80)(im.getpixel((x,y))))/250
LIMIT=float(__import__('os').environ.get('WALL_LIMIT','0.22'))
def diff(a,b,box): return sum(ImageStat.Stat(ImageChops.difference(a.crop(box),b.crop(box))).mean)
SPD={n:Image.open(D+f'zf/speed{n}.png').convert('RGB') for n in (1,2,3)}
def speed(im):  # 讀左下角倍速字樣，回傳 1/2/3；認不出回傳 0
    c=im.crop((88,844,108,870)); d={n:sum(ImageStat.Stat(ImageChops.difference(c,r)).mean) for n,r in SPD.items()}
    n=min(d,key=d.get); return n if d[n]<45 else 0
def speed3():  # 只在不是 3 倍速時才按，避免每場盲按輪替
    im=shot()
    for _ in range(4):
        n=speed(im)
        if n==3: break
        if n: g('tap',85,855,1)
        im=shot()
    print('倍速',speed(im)); return im
REF=Image.open(D+'zf/map_ref.jpg').convert('RGB')
DLG=Image.open(D+'zf/dlg.jpg').convert('RGB')
def closed(im): return diff(im,DLG,(180,460,360,500))<15
x,y,tag=sys.argv[1],sys.argv[2],sys.argv[3]
g('tap',x,y,4); shot(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-prep.jpg')
g('tap',405,768,8); g('tap',455,857,2); prev=speed3(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-start.jpg')
import os
REC=os.environ.get('ZF_REC')  # 錄影：每張戰鬥截圖存到 REC 目錄，供死亡／復活畫面校準
if REC: os.makedirs(REC,exist_ok=True)
import numpy as np
NAMES=os.environ.get('ZF_NAMES','').split()
W=None
if NAMES:
    from zf_watch import Watch; W=Watch(Image.open(D+f'zf/{tag}-prep.jpg'),NAMES)
def fast():  # 直接讀原始畫面，約 1.2 秒一張
    r=subprocess.run(['adb','-s','emulator-5582','exec-out','screencap'],capture_output=True).stdout
    w,h=int.from_bytes(r[:4],'little'),int.from_bytes(r[4:8],'little')
    return Image.frombuffer('RGBA',(w,h),r[16:16+w*h*4],'raw','RGBA',0,1).convert('RGB').resize((540,960))
def quit_game(why,im):
    im.save(D+f'zf/{tag}-abort.jpg')
    subprocess.run(['adb','-s','emulator-5582','shell','am','force-stop','org.longs.cardgame.google'])
    print(tag,why,'已大退',round(time.time()-t0),flush=True)
t0=time.time(); tc=t0; n=0; k=0; info=''
while time.time()-t0<300:
    im=fast()
    if REC: k+=1; im.save(f'{REC}/{k:04d}.jpg',quality=80)
    w=wall(im)
    if 0<w<LIMIT and 0<wall(prev)<LIMIT+0.05: quit_game(f'城牆過低 {w}',im); break
    if closed(im): g('tap',270,100,2); continue  # 地圖上的「已經通關」提示，點空白關掉
    if diff(im,REF,(40,140,130,172))<15: print(tag,'回到地圖',round(time.time()-t0),'最後讀到：',info); break
    p=im.getpixel((310,780))
    if p[2]>150 and p[0]<90: g('tap',455,857,2); continue  # 手動模式
    if W and speed(im):  # 倍速鈕亮著＝戰鬥中
        q,info=W.step(im)
        if '疑死' in info: print(info,flush=True)
        if q and os.environ.get('ZF_DEATH','1')=='1': quit_game('有卡陣亡且救不回：'+info,im); break
    if diff(im,prev,(0,180,540,820))>=4: tc=time.time()
    if time.time()-tc>=(6 if not speed(im) else 12):
        n+=1; im.save(D+f'zf/{tag}-pop{n}.jpg'); g('tap',270,100,1); i2=fast()
        if diff(i2,REF,(40,140,130,172))>=15 and not closed(i2): g('tap',270,465,1)  # 已回地圖就不點中央，免得點到關卡
        tc=time.time()
    prev=im
else: print(tag,'timeout')
