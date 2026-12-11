# 用法: python zf_fight.py 節點x 節點y 標籤 ；點關卡→存佈陣截圖→挑戰→自動→2倍速→等回到地圖
import subprocess,sys,time,shutil
from PIL import Image, ImageChops, ImageStat
D='E:/sanguo-you-ruhe-local/shots-20261211/'
def g(*a): subprocess.run(['sh',D+'g.sh',*map(str,a)],stdout=subprocess.DEVNULL)
def shot(): g('shot'); return Image.open(D+'v.jpg').convert('RGB')
def diff(a,b,box): return sum(ImageStat.Stat(ImageChops.difference(a.crop(box),b.crop(box))).mean)
REF=Image.open(D+'zf/map_ref.jpg').convert('RGB')
x,y,tag=sys.argv[1],sys.argv[2],sys.argv[3]
g('tap',x,y,4); shot(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-prep.jpg')
g('tap',405,768,8); g('tap',455,857,2); g('tap',85,855,1); prev=shot(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-start.jpg')
t0=time.time(); still=0; n=0
while time.time()-t0<480:
    time.sleep(6); im=shot()
    if diff(im,REF,(40,140,130,172))<15: print(tag,'回到地圖',round(time.time()-t0)); break
    if diff(im,prev,(0,180,540,820))<4: still+=1
    else: still=0
    if still>=2:
        n+=1; shutil.copy(D+'v.jpg',D+f'zf/{tag}-pop{n}.jpg'); g('tap',270,100,3); still=0
    prev=im
else: print(tag,'timeout')
