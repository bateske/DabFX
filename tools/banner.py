"""Draw docs/banner.gif and docs/social.png from the game's own dancer, skyline and logo.

Run from the project root: python tools/banner.py
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'src'))
from scene import sky,ink,pose,grow,binary_fill_holes,logo

W,H,BASE,LANE=256,90,70,80          # canvas in game pixels, ground line, lane centre
MOON=(190,40,30)
TICKS,STEP=120,4                    # two dabs, one GIF frame per four game ticks
NIGHT,DEEP,VIOLET,LILAC=(13,10,28),(38,24,92),(98,70,224),(166,137,255)
CREAM,LIME,INK=(251,248,232),(204,255,46),(9,7,20)

def arrow(img,x,right,colour,y=LANE):
    for i in range(-4,5):
        half=1 if i<=-1 else 4-i
        cx=x+(i if right else -i)
        if 0<=cx<W:img[y-half:y+half+1,cx]=colour

def frame(t):
    img=np.zeros((H,W,3),np.uint8);img[:]=NIGHT
    yy,xx=np.indices((H,W))
    # dithered glow behind the city
    glow=(yy-18)/(BASE-18)
    bayer=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    img[(glow>bayer[yy%4,xx%4]+.12)&(yy<BASE)]=DEEP
    # the stage's own sky, without its moon, side by side
    city=sky(-200,-200,1,59,t)
    wide=np.hstack([city,city[:,::-1]])[:59]
    top=BASE-59
    stars=wide.copy();stars[36:]=False
    img[top:BASE][wide]=VIOLET
    img[top:BASE][stars]=LILAC
    cx,cy,r=MOON
    d=np.hypot(xx+.5-cx,yy+.5-cy)
    img[(d<r+3)&(d>r+1.6)&(yy<BASE)&((xx+yy)%2==0)]=LILAC
    disc=(d<=r)&(yy<BASE)
    img[disc]=CREAM
    for i in range(4):
        y=int(cy+r*(.45+i*.134));stop=(.68-.092*i)*r
        img[y,disc[y]&(abs(xx[y]+.5-cx)>stop)]=VIOLET
    # the dancer, one dab each way
    side=1 if t<60 else -1
    body=ink(pose(0,((t%60)+4)/60),64+side*1.5+0j,1,side,t)
    rim=grow(binary_fill_holes(body),2)
    ox,oy=cx-64,BASE-59
    for m,c in((rim,CREAM),(body,INK)):
        ys,xs=np.nonzero(m);ys=ys+oy;xs=xs+ox
        ok=(ys<BASE)&(ys>=0);img[ys[ok],xs[ok]]=c
    # logo at twice its size
    big=np.kron(logo[:38,:62],np.ones((2,2),bool)).astype(bool)
    ys,xs=np.nonzero(big);ly=ys-7;lx=xs+12
    fx=ys>=56
    pad=grow(big,2);py,px=np.nonzero(pad);ok=(py-7>=0)&(py-7<BASE);img[py[ok]-7,px[ok]+12]=INK
    for dx in(3,2,1):
        ok=(ly+dx<BASE);img[ly[ok]+dx,lx[ok]+dx]=VIOLET
    img[ly[~fx],lx[~fx]]=CREAM;img[ly[fx],lx[fx]]=LIME
    # ground and note lane
    img[BASE:]=INK;img[BASE]=CREAM
    hit=8<=t%60<20
    x0,y0=20,LANE
    if hit:img[y0-6:y0+7,x0-7:x0+8]=LIME
    for x in range(x0-7,x0+8):img[[y0-7,y0+7],x]=LIME
    for x in(x0-8,x0+8):img[y0-7:y0-3,x]=img[y0+4:y0+8,x]=LIME
    for n in range(-1,6):
        x=round(x0+(n*60+8-t)*64/60)
        if x<x0-1 and not hit:continue
        if x<x0:continue
        if hit and n==t//60:continue
        arrow(img,x,n%2==0,CREAM)
    if hit:arrow(img,x0,t<60,INK)
    return img

if __name__=='__main__':
    out=Path('docs');out.mkdir(exist_ok=True)
    shots=[frame(t) for t in range(0,TICKS,STEP)]
    pal=Image.new('P',(1,1));cols=[NIGHT,DEEP,VIOLET,LILAC,CREAM,LIME,INK]
    pal.putpalette(sum(map(list,cols),[])+list(INK)*(256-len(cols)))
    ims=[Image.fromarray(s).quantize(palette=pal,dither=0).resize((W*5,H*5),Image.NEAREST) for s in shots]
    ims[0].save(out/'banner.gif',save_all=True,append_images=ims[1:],duration=70,loop=0,optimize=True)
    s=Image.new('RGB',(1280,640),INK)
    s.paste(NIGHT,(0,0,1280,95))
    s.paste(Image.fromarray(shots[5]).resize((W*5,H*5),Image.NEAREST),(0,95))
    s.save(out/'social.png',optimize=True)
