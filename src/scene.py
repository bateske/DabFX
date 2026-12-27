from dance import *
from scipy.ndimage import binary_dilation as expand, binary_fill_holes
import random
Y,X=np.indices((64,128))
stipple=((X+Y)%2)==0
shade=((X%2)==0)&((X+2*Y)%4==0)
def grow(a,n=1):
    return expand(a,iterations=n)
def sky(cx,cy,r,base,t,burst=0,game=False):
    out=np.zeros((64,128),bool)
    # Fixed parallax layers of radio towers and city lights.
    rng=random.Random(232)
    def line(x0,x1,y,c=1):
        if y>=0 and y<min(64,base):out[y,max(0,x0):max(0,x1)]=c
    def star(x,y,l):
        out[max(0,y-l):y+l+1,x]=1
        line(x-l,x+l+1,y)
    for i in range(40):
        x=rng.randrange(128);y=rng.randrange(0,base-10)
        p=(t+17*i)%120
        if p<105: star(x,y,(1 if p<9 else 0)+(1 if p<4 and i%2==1 else 0))
    for i,(x,y) in enumerate([(21,15),(14,24),(115,20),(105,6),(45,7),(123,10)]):
        v=cos((t+i*34)*pi/60)
        star(x,y,(1 if v>-.8 else 0)+(1 if v>.3 else 0))
    # Telegraph wires.
    for x in range(34):
        yy=base-27+int(9*(1-((x-25)/26)**2))
        if x<24: out[yy,x]=1
        if x<18: out[max(1,yy+3),127-x]=1
    # Distant cloud streaks drifting across the sun.
    for x,y,l in [(6,23,9),(107,30,18),(34,26,17),(44,11,11),(121,38,24),(96,31,22),(2,32,17),(56,35,26)]:
        xx=(x+t//7)%163-18
        line(xx,xx+l,y+base-58);line(xx+4,xx+l//2+1,y-1+base-58)
    out|= (Y>base-16)&(Y<base-6)&shade
    rng=random.Random(287)
    for i in range(0,128,4):
        a=rng.randrange(7,18);w=rng.randrange(2,5)
        out[base-a:base-3,i:i+w]=1
        if i%12==0:out[base-a-2:base-a,i+1:i+3]=1
    tower=[(0,7,16),(5,7,23),(11,9,15),(19,8,19),(27,7,11),(33,9,15),(41,7,9),(47,9,13),(55,10,8),(64,9,14),(73,5,10),(77,8,12),(85,6,17),(91,5,10),(96,10,17),(106,8,26),(113,9,18),(121,8,21)]
    for idx,(x,w,h) in enumerate(tower):
        ry=base-h
        if idx in [1,3,15,17]:
            out[ry-3:ry,x+1:x+w-1]=1
            out[ry-4:ry-2,x+3]=1
            out[ry-3:ry,x+2:x+w-1]=0
            out[ry-9:ry,x+w//2]=1
            if (t+35*idx)%120<73: out[ry-11,x+w//2]=1
            if idx in [1,15]:out[ry-6,x+2:x+w-2]=1
        out[ry:base,x:x+w]=0
        out[ry,x:x+w-1]=1
        out[ry:ry+5,x+(w-1 if x<64 else 0)]=1
        for b in range(ry+2,base-2,3):
            for j in range(x+1,x+w-1,2):
                if rng.random()>.59:out[b:b+1+(idx%2),j]=1
    dy=Y+.5-cy;dx=X+.5-cx
    ds=dx**2+dy**2
    circle=(ds<=r*r)&(Y<base)
    halo=(ds<(r+2)**2)&(ds>(r+1)**2)
    out[halo&shade&(Y<base-8)]=1
    out[circle]=1
    # Thin bands low in the disc, with space left around the figure.
    for i in range(4):
        y=int(cy+r*(.45+i*.134))
        if 0<y<min(64,base):
            stop=round((.68-.092*i)*r)
            out[y,circle[y]&(abs(dx[y])>stop)]=0
    if burst:
        # Rays and diamonds expand on impact.
        for i in range(19):
            angle=(i+.31)*pi*2/19
            v=rot(angle*180/pi)
            a=complex(cx,cy)+v*(r+1+(1-burst)*7)
            length=burst*(3+((11*i)%16))
            for j in range(round(length)):
                x,y=round((a+j*v).real),round((a+j*v).imag)
                if 0<=x<128 and 0<=y<base-8:out[y,x]=1
    out[base:]=0
    if base<64:out[base,:]=1
    for j in range(14):
        a=(j*37+14)%138-11
        line(a,a+3+j%5,base-2)
    if base<62:
        for y in range(base+2,64):
            for j in range(0,128,9):
                x=(j*23+(y-base)*3)%129
                if abs(x-cx)<=r*.93:out[y,x:x+(j%4)+2]=1
    return out

def scene(k,a,t,side=1,view='wide',mag=1,impact=0,override=None):
    p=pose(k,a) if override is None else override
    if view=='play':
        cx,cy,r,base,z=64,24.8,24.7,49,.83
    elif view=='menu':
        cx,cy,r,base,z=93,30,29.7,59,1
    else:
        cx,cy,r,base,z=64,30.2,30.1,59,1.
    if view=='close':
        # Zoom and track the shoulder so the hand stays in frame.
        z=mag
        neck=complex(*p[:2])-1j*rot(-p[2])*(18.55-p[-2])
        follow=mix(-2-30j,(-neck.real*.31-1)-1j*(neck.imag+3),min(1,(z-1)/1.35))
        o=complex(cx+follow.real*side*z,30.5+follow.imag*z+max(0,(z-1))*10.9)
        base=min(65,round(o.imag+59*z))
        r*=min(z,1.84)
    else:
        o=complex(cx+side*1.5,base-z*59)
    out=sky(cx,cy,r,base,t,impact,view=='play')
    body=ink(p,o,z,side,t)
    # Rim at the edge of the moon, negative space inside the silhouette.
    rim=grow(binary_fill_holes(body),2)
    out[rim]=1
    out[body]=0
    if base<63:
        out[base+1:]=out[base+1:] & ~rim[base+1:]
        for off in range(2,min(64-base,6)):
            row=body[base-off]
            out[base+off]&=~np.roll(row,off%2)
    return out

def mark():
    im=Image.new('1',(128,64))
    d=ImageDraw.Draw(im)
    def polygon(x,y,p,c=1):
        d.polygon([(x+int((20-j)*.235)+i,y+j) for i,j in p],fill=c)
    def glyph(x,pts,c=1):
        polygon(x,6,pts,c)
    glyph(3,[(0,0),(11,0),(15,4),(15,15),(11,19),(0,19)])
    glyph(3,[(6,4),(8,4),(9,5),(9,14),(8,15),(6,15)],0)
    glyph(20,[(0,19),(0,4),(4,0),(12,0),(16,4),(16,19),(10,19),(10,14),(6,14),(6,19)])
    glyph(20,[(6,5),(7,4),(9,4),(10,5),(10,9),(6,9)],0)
    glyph(38,[(0,0),(12,0),(16,4),(16,7),(14,9),(16,11),(16,16),(13,19),(0,19)])
    for i in [4,12]:glyph(38,[(6,i),(9,i),(10,i+1),(10,i+2),(9,i+3),(6,i+3)],0)
    polygon(25,29,[(0,0),(8,0),(8,1),(3,1),(3,3),(7,3),(7,4),(3,4),(3,7),(0,7)])
    polygon(35,29,[(0,0),(3,0),(5,2),(7,0),(10,0),(7,3),(10,7),(7,7),(5,5),(3,7),(0,7),(3,3)])
    # speed streaks
    for j in range(3):
        d.line((4+j*2,30+j*2,26-j,30+j*2),fill=1)
        d.line((51-j,30+j*2,58-j*2,30+j*2),fill=1)
    logo=np.asarray(im)
    return logo
logo=mark()
def menu(t,results=False):
    idx=(t//60)%4
    a=(t%60)/60
    side=[1,-1,1,-1][idx]
    k=[0,3,2,1][idx]
    burst=max(0,1-abs(a-.285)*6)
    out=scene(k,a,t,side,'menu',impact=burst)
    out[:,:60]=0
    for i in range(8):
        out[i*8:(i+1)*8,:65-i]=0
    if not results:
        out|=logo
        out|=np.roll(logo,(2,0),axis=(0,1)) & (~grow(logo)) & stipple & (Y<29)
        out[1:4,25]=1;out[2,24:27]=1
        out[26:29,1]=1;out[27,:3]=1
    return out

if __name__=='__main__':
    l=[menu(i) for i in [17,78,139]]+[scene(i,.29,14,1,impact=.6) for i in range(3)]+[scene(0,.38,0,-1,'close',z) for z in [1.25,1.9,2.45]]+[scene(i,.33,14,1,'play',impact=.2) for i in (0,3,4)]
    sheet(l,3,3).save('build/stage.png')
