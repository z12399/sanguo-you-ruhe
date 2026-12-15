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
REF=Image.open(D+'zf/map_ref.jpg').convert('RGB')
x,y,tag=sys.argv[1],sys.argv[2],sys.argv[3]
g('tap',x,y,4); shot(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-prep.jpg')
g('tap',405,768,8); g('tap',455,857,2); g('tap',85,855,1); prev=shot(); shutil.copy(D+'v.jpg',D+f'zf/{tag}-start.jpg')
import os
REC=os.environ.get('ZF_REC')  # 錄影：每張戰鬥截圖存到 REC 目錄，供死亡／復活畫面校準
if REC: os.makedirs(REC,exist_ok=True)
t0=time.time(); still=0; n=0; k=0
while time.time()-t0<480:
    time.sleep(0.3 if REC else 3); im=shot()
    if REC: k+=1; im.save(f'{REC}/{k:04d}.jpg',quality=80)
    w=wall(im)
    if 0<w<LIMIT and 0<wall(prev)<LIMIT+0.05:
        shutil.copy(D+'v.jpg',D+f'zf/{tag}-abort.jpg')
        subprocess.run(['adb','-s','emulator-5582','shell','am','force-stop','org.longs.cardgame.google'])
        print(tag,'城牆過低，已大退',w,round(time.time()-t0)); break
    if diff(im,REF,(40,140,130,172))<15: print(tag,'回到地圖',round(time.time()-t0)); break
    p=im.getpixel((310,780))
    if p[2]>150 and p[0]<90:  # 釋放鈕在＝手動模式
        g('tap',455,857,2); g('tap',85,855,1) if im.getpixel((60,857))[2]>0 and False else None; continue
    if diff(im,prev,(0,180,540,820))<4: still+=1
    else: still=0
    if still>=(8 if REC else 2):  # 結算、獲得令牌／龍鱗／卡牌等彈窗：點上方空白與彈窗中央關掉
        n+=1; shutil.copy(D+'v.jpg',D+f'zf/{tag}-pop{n}.jpg'); g('tap',270,100,2); g('tap',270,465,2); still=0
    prev=im
else: print(tag,'timeout')
