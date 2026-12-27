"""Draw docs/social.png, GitHub's 1280x640 link preview, from the game's own art.

Run from the project root: python tools/social.py
"""
import re
from pathlib import Path
import numpy as np
from PIL import Image
from banner import (NIGHT,DEEP,VIOLET,LILAC,CREAM,LIME,INK,
                    sky,ink,pose,grow,binary_fill_holes,logo)

W,H,BASE=256,128,103                # canvas in game pixels, ground line
CX,CY,R=190,54,50                   # moon
ZOOM=1.7
root=Path(__file__).resolve().parent.parent

def font():
    text=(root/'deps/Arduboy2-master/src/Arduboy2Data.cpp').read_text(encoding='utf-8',errors='replace')
    body=text[text.index('font5x7[]'):];body=body[body.index('{')+1:body.index('};')]
    body=re.sub(r'//.*|/\*.*?\*/','',body)
    return [int(v,16) for v in re.findall(r'0x[0-9A-Fa-f]{2}',body)]
FONT=font()

def write(img,x,y,text,colour):
    for ch in text:
        for i,col in enumerate(FONT[ord(ch)*5:ord(ch)*5+5]):
            for j in range(8):
                if col>>j&1:img[y+j,x+i]=colour
        x+=6

def put(img,mask,x,y,colour,bottom=H):
    ys,xs=np.nonzero(mask);ys=ys+y;xs=xs+x
    ok=(ys>=0)&(ys<bottom)&(xs>=0)&(xs<W);img[ys[ok],xs[ok]]=colour

def arrow(right):
    a=np.zeros((9,9),bool)
    for i in range(-4,5):
        half=1 if i<=-1 else 4-i
        a[4-half:5+half,4+(i if right else -i)]=True
    return np.kron(a,np.ones((2,2),bool)).astype(bool)

def draw():
    img=np.zeros((H,W,3),np.uint8);img[:]=NIGHT
    yy,xx=np.indices((H,W))
    bayer=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    img[((yy-24)/(BASE-24)>bayer[yy%4,xx%4]+.12)]=DEEP
    # skyline on the ground line, two more layers of stars above it
    city=sky(-200,-200,1,59,20)[:59]
    wide=np.hstack([city,city[:,::-1]])
    put(img,np.roll(wide[:32],37,axis=1),0,0,LILAC)
    put(img,wide,0,BASE-59,VIOLET)
    # rays, moon and its bands
    d=np.hypot(xx+.5-CX,yy+.5-CY);ang=np.arctan2(yy+.5-CY,xx+.5-CX)
    img[(d>R+5)&(d<R+14)&(np.cos(ang*28)>.9)&(yy<BASE-22)]=LIME
    img[(d<R+3.4)&(d>R+1.8)&((xx+yy)%2==0)&(yy<BASE)]=LILAC
    disc=(d<=R)&(yy<BASE);img[disc]=CREAM
    for i in range(4):
        y=int(CY+R*(.45+i*.134));stop=(.68-.092*i)*R
        for k in(0,1):img[y+k,disc[y+k]&(abs(xx[y]+.5-CX)>stop)]=VIOLET
    # the dancer: the rig draws 64 rows at a time, so take two halves
    p=pose(0,.4);top=BASE-59*ZOOM
    body=np.vstack([ink(p,complex(64,top-64*k),ZOOM,1,20) for k in(0,1)])
    put(img,grow(binary_fill_holes(body),2),CX-64,0,CREAM,BASE)
    put(img,body,CX-64,0,INK,BASE)
    # logo at twice its size
    big=np.pad(np.kron(logo[6:37,:62],np.ones((2,2),bool)).astype(bool),4)
    lx,ly=4,8
    put(img,grow(binary_fill_holes(big),2),lx,ly,INK)
    for k in(3,2,1):put(img,big,lx+k,ly+k,VIOLET)
    fx=big.copy();fx[:4+44]=False
    put(img,big,lx,ly,CREAM);put(img,fx,lx,ly,LIME)
    # what it is
    img[79:101,10:110]=INK;img[80:100,11:109]=LIME;img[81:99,12:108]=INK
    write(img,27,82,'RHYTHM GAME',CREAM);write(img,18,91,'FOR ARDUBOY FX',LIME)
    # note lane, on a hit
    img[BASE:]=INK;img[BASE]=CREAM
    y=BASE+3
    img[y:y+20,12:38]=LIME;put(img,arrow(True),16,y+1,INK)
    for i,x in enumerate((66,112,140,190,232)):put(img,arrow(i in(1,3)),x,y+1,CREAM)
    return img

if __name__=='__main__':
    Image.fromarray(draw()).resize((W*5,H*5),Image.NEAREST).save(root/'docs/social.png',optimize=True)
