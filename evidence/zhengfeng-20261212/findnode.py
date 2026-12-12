from PIL import Image
import sys
def find(path):
    im=Image.open(path).convert('RGB'); W,H=im.size; px=im.load()
    gold=lambda p:p[0]>200 and p[1]>150 and p[2]<110 and p[0]-p[2]>120
    M=[[1 if gold(px[x,y]) else 0 for x in range(0,W,2)] for y in range(0,H,2)]
    best=(0,0,0)
    for cy in range(200,880,6):
        for cx in range(60,500,6):
            s=0
            for d in range(-40,41,4):
                for (x,y) in ((cx+d,cy-42),(cx+d,cy+42),(cx-42,cy+d),(cx+42,cy+d)):
                    if 0<=x<W and 0<=y<H and M[y//2][x//2]: s+=1
            if s>best[0]: best=(s,cx,cy)
    return best
if __name__=='__main__': print(find(sys.argv[1]))
