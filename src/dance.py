"""Dab FX. Procedural animation rig in OLED pixel coordinates."""
from math import sin,cos,pi,radians,atan2,hypot,floor
from PIL import Image,ImageDraw
import numpy as np
from scipy.interpolate import PchipInterpolator

S=9
def rot(a): return complex(cos(radians(a)),sin(radians(a)))
def pair(z):return (round(z.real*S),round(z.imag*S))
def mix(a,b,t):return a*(1-t)+b*t
def pt(x,y):return complex(x,y)
# pelvis x,y, spine lean, head pitch, upper and lower arm angles,
# leading and trailing knee, ankle and shoe roll, torso hunch, cap turn.
rest=[0,33.5,0,2, 117,76,63,104, -9,44,-13,55,0,9,44,13,55,0, 0,0]
pulse=[0,35,0,4, 123,64,57,116, -10,45,-13,55,0,10,45,13,55,0, 0,0]
load=[3,38,-10,10, 139,37,37,147, -7,46,-13,55,0,13,46,14,55,0, 1,0.4]
sweep=[1,36,9,23, 166,-18,14,38, -9,45,-13,55,0,11,45,14,55,0, .5,.85]
classic=[-1,37,29,51, 181,-23,-25,-29, -12,45,-15,55,0,10,46,18,55,0, 1,1]
deep=[-5,42,38,58, 183,-31,-34,-38, -16,46,-16,55,0,8,48,19,55,0, 1.5,1]
jump=[0,29,21,46, 177,-25,-13,-16, -14,34,-9,44,-44,10,38,18,47,26, 1,1]
freeze=[-4,35,23,46, 182,-27,-23,-24, -13,43,-13,55,0,7,36,14,44,48, .5,1]
drop=[-3,43,19,48, 171,-27,-30,-31, -14,45,-9,55,0,8,51,19,52,-25, 1.3,1]
cock=[2,38,-12,8, 128,39,47,136, -9,45,-13,55,0,12,46,13,55,0, 1,.5]
fold=[-2,37,11,26, 144,-63,48,-123, -12,45,-13,55,0,9,44,13,55,0, 1,.7]
high=[-1,36,22,42, 176,-26,-30,-36, -10,45,-14,55,0,10,45,16,55,0, 1,1]
swing=[0,36,5,10, 149,17,31,163, -11,44,-13,55,0,10,45,13,55,0, 1,.4]
def adjust(p,**kv):
    keys='x y lean nod la lb ra rb kx ky fx fy lf jx jy gx gy rf bend turn'.split()
    return [kv.get(k,v) for k,v in zip(keys,p)]
def echo(p):
    return adjust(p,lean=p[2]-4,y=p[1]-.9, nod=p[3]-8,la=p[4]-3,lb=p[5]-4,ra=p[6]+5,rb=p[7]+2)
def settle(p):
    return adjust(p,lean=p[2]+1,y=p[1]+.35,nod=p[3]+1,la=p[4]+2,ra=p[6]-2)
def launch(p):
    return adjust(sweep,x=1,y=36,la=171,lb=-8,ra=8,rb=21,lean=10)
choreo=[]
def track(*keys):
    times,poses=zip(*keys)
    choreo.append(PchipInterpolator(times,poses,axis=0))
track((0,rest),(.11,load),(.185,sweep),(.265,settle(classic)),(.39,echo(classic)),(.56,classic),(.695,settle(classic)),(.78,echo(classic)),(.89,fold),(1,rest))
track((0,rest),(.10,cock),(.18,sweep),(.29,deep),(.46,echo(deep)),(.59,drop),(.73,settle(drop)),(.85,adjust(fold,y=40,la=158,lb=-25,ra=0,rb=-5)),(1,rest))
track((0,rest),(.10,adjust(load,y=40)),(.185,launch(jump)),(.33,jump),(.45,adjust(jump,y=31,nod=49,gy=51,fy=46)),(.56,deep),(.76,classic),(.88,fold),(1,rest))
track((0,rest),(.1,cock),(.19,sweep),(.26,freeze),(.45,echo(freeze)),(.59,adjust(freeze,gy=41,jy=34,rf=58)),(.73,classic),(.885,fold),(1,rest))
track((0,rest),(.105,cock),(.19,sweep),(.27,high),(.41,echo(high)),(.51,swing),(.63,classic),(.78,echo(classic)),(.89,fold),(1,rest))
track((0,rest),(.25,pulse),(.5,rest),(.75,pulse),(1,rest))

def pose(k,t):return choreo[k](min(1,max(0,t))).tolist()

# Joint-local contours. Each piece inherits the same transformation, including
# the hat, shoe soles, pocket piping and hand silhouette. No rescaled sprites.
def ink(p,origin=64+0j,scale=1,side=1,time=0):
    image=Image.new('L',(128*S,64*S),0)
    d=ImageDraw.Draw(image)
    def world(z):
        return pair(origin+scale*(z if side==1 else -z.conjugate()))
    def shape(o,v=1):
        def poly(*ls,c=255):
            d.polygon([world(o+v*complex(a,b)) for a,b in zip(*[iter(ls)]*2)],fill=c)
        def line(*ls,c=0,w=.72):
            d.line([world(o+v*complex(a,b)) for a,b in zip(*[iter(ls)]*2)],fill=c,width=max(1,round(w*S*scale)),joint='curve')
        return poly,line
    def disc(z,r):
        x,y=world(z);r=scale*r*S
        d.ellipse((x-r,y-r,x+r,y+r),255)
    x,y,lean,nod,la,lb,ra,rb,kx,ky,fx,fy,lf,jx,jy,gx,gy,rf,bend,turn=p
    waist=pt(x,y); up=rot(-lean)
    neck=waist-1j*(18.55-bend)*up
    head=neck+pt(-3.85*turn,-5-.35*turn)*up
    # Far arm and hand follow through behind the hoodie.
    def arm(a,q,h,folded=False):
        e=a+rot(q)*(10.9 if folded else 11.25)
        w=e+rot(h)*9.75
        s=1 if folded else -1
        v=rot(q)
        poly,line=shape(a,v)
        disc(a,3.26)
        poly(-1,-3,1,-3.35,4,-3.2,6,-2.75,8,-3,11.8,-2.45,12.7,-1.1,12.9,1.45,11,2.56,8,2.52,6,3.05,1,3.42,-1,3.21)
        disc(e,2.5)
        poly,line=shape(e,rot(h))
        poly(-1.5,-2,2,-2.4,4.8,-2.38,5.8,-2.02,7.2,-2.23,8.5,-1.46,9.5,-1.35,9.5,1.53,8.8,1.63,7.3,2.2,5.7,2.16,3,2.43,-1.5,2.27)
        # Ribbed cuff and the triangular space separating an extended thumb.
        poly,line=shape(w,rot(h+(5 if folded else -4)+3*sin(time*.28)))
        poly(-.5,-1.06,1,-1.25,3.3,-1.38,5.1,-1.25,5.9,-.82,5.6,-.48,4.7,-.37,5.47,.04,5.21,.43,3.68,.83,1.2,1.24,-.5,1.05)
        if not folded:poly(0,.7,1.8,.6,2.85,1.99,2.36,2.3,1.36,1.98,0,1.14)
        line(-1,-1.12,-1,.83,w=.74)
        if folded:line(0,-1,2,-1.15,w=.38)
        return a,e,w
    shoulder=neck+up*(5.2+1.6j)
    back=arm(shoulder,ra,rb)
    if scale>1.2:
        # Piping and tapered folds visible in the tight camera shot.
        po,li=shape(shoulder,rot(ra))
        po(1,-2.35,7,-1.98,9,-2.08,6,-1.47,2,-1.59,c=0)
        li(2.8,-1,5.8,-.83,w=.43)
        po,li=shape(back[1],rot(rb))
        po(-.9,1.96,2,.14,.94,1.62,c=0)
        li(1,-1.64,4.84,-1.6,6.97,-1.33,w=.54)
        li(9.75,.17,9.38,1.04,w=.42)
    def leg(a,b,f,roll,sign):
        def norm(z):return z/abs(z)
        def segment(o,v):
            m=norm(v)
            return shape(o,m*sign) if sign==1 else shape(o,m)
        v=norm(b-a)
        length=abs(b-a);l=length
        poly,line=shape(a,v)
        poly(-2,-3.45,1,-4.4,l*.43,-4.1,l*.7,-3.62,l-1.6,-3.72,l+1.5,-3.38,l+2.6,-1.49,l+2.8,2.17,l+1,3.01,l-.9,3.51,l-2,3.32,l*.3,4.16,-2,3.94)
        disc(b,3.28)
        leg=norm(f-b);l=abs(f-b)
        poly,line=shape(b,leg)
        poly(-1,-3.3,1,-3.56,3,-3.09,l*.53,-3.25,l-2.9,-2.36,l-1.95,-2.74,l,-1.91,l+.35,2.14,l-2.4,2.7,l-3.8,2.59,l*.43,3.3,1,3.28,-1,2.9)
        # Edge of each baggy pant hem and knee creases.
        line(l-1.6,-2.1,l-1.4,.4,l-1.6,1.86,w=.82)
        line(.05,sign*2.85,1.2,sign*.5,w=.55)
        if sign==-1:
            line(3.5,-2.3,l*.66,-1.58,w=.58)
        else:
            line(1.5,-2.5,l*.65,-1.93,w=.54)
        poly,line=shape(a,v)
        line(length*.48,sign*3.05,length-2.9,sign*2.3,w=.63)
        if sign==-1:line(length*.52,-3.45,length*.56,-1.85,w=.68)
        # High tops. Draw in a handed coordinate frame.
        sh=rot(roll)
        def shoe(*pts,c=255):
            po,li=shape(f,sh)
            po(*[a*sign if i%2==0 else a for i,a in enumerate(pts)],c=c)
        shoe(-2.2,-.6,2,-.75,2.65,.87,5.82,1.74,6.79,2.35,6.9,3.73,5.95,4,-2.23,4,-2.62,2.16)
        po,li=shape(f,sh)
        li(-.4*sign,2.65,2.9*sign,2.65,5.8*sign,2.42,w=.68)
        li(.4*sign,1.5,2*sign,.4,w=.7)
    leg(waist+up*(3+1.2j),pt(jx,jy),pt(gx,gy),rf,1)
    leg(waist+up*(-3+1.2j),pt(kx,ky),pt(fx,fy),lf,-1)
    poly,line=shape(waist,up)
    poly(-6,-4,5.7,-3,6.6,2.2,4.7,4,.75,5,-3.1,4.6,-6.2,2.5)
    # Loose oversize windbreaker, hood outside the seam.
    po,li=shape(neck,up)
    po(-6.4,1.2,-3.2,-.5,-2.8,-3.1,2.6,-3.7,5.26,-2.81,6.2,-2,6,-.7,7.18,1.16,7.2,5,6.32,8.83,6.55,11.48,6.16,12.3,7.2,14.4,6.8,15.4,7.35,16.5,6.55,18.87,2.54,19.41,-3.8,19.69,-6.4,18.83,-6.75,16.58,-7.45,15.83,-6.56,13.4,-6.8,11,-6.23,8,-7.1,3.2)
    po(-1,-2,2.6,-3.9,5.38,-4.1,6.54,-2.42,6.23,.44,-3,.59)
    # Slivers of white light describe the folds.
    li(5,7,5.55,10.68,4.26,12.36,w=.62)
    li(6.53,13.6,3.61,15.64,w=.57)
    li(-6.35,17.34,-3.5,18.15,2.12,18.16,5.2,17.7,w=.84)
    li(-4.72,12.3,-3.45,14.28,w=.5)
    li(-1.75,1.3,.31,3.08,3.8,.07,w=.73)
    li(.2,3.33,.5+sin(time*.24)*.64,7.45,w=.55)
    li(-1.55,2.7,-1.66+sin(time*.24)*.7,5.56,w=.52)
    # Head, ear, jaw, cap dome and bill.
    hv=rot(-nod)*1.09
    po,li=shape(head,hv)
    po(-4.3,-1.3,-3.6,-2.8,1.6,-3.2,4,-1.75,4.22,.76,3.6,2.4,2.35,3.48,2.5,5.64,-1.98,5.54,-3.36,4.13,-3.58,2.75,-4.21,2.29,-4.15,1.44,-4.86,1.28,-4.04,.18)
    po(-4.7,-.88,-4.45,-2.85,-3.26,-4.34,-1.46,-5.13,1.05,-5.04,2.97,-4.43,4.11,-3.18,4.75,-.5,4.41,.15,.91,-.34)
    po(4.25,-1.2,7.08,-.22,7.83,.66,7.56,1.05,3.49,.12,1.4,-.2,2,-1.42)
    po(-.85,-4.8,-.89,-5.53,.63,-5.56,.91,-4.83)
    li(-3.57,-.62,-.83,-.75,3.1,.12,w=.68)
    li(1.96,1.5,2.6,.86,2.9,1.63,2.33,2.49,w=.64)
    if scale>1.2:
        li(1.57,-4.81,2.52,-3.39,2.62,-1.41,w=.43)
        po(-2.8,-2.59,-2.75,-1.51,-1.85,-1.76,-1.76,-2.55,c=0)
    if turn<.7:
        li(-3.27,3.32,-2,4.17,-.5,4.3,w=.65)
    front=arm(neck+up*(-5.3+1.8j),la,lb,True)
    # Keep the near sleeve recognizable when it passes across the lowered face.
    if turn>.48:
        po,li=shape(front[1],rot(lb))
        li(3.7,-2.18,7,-2.08,8.7,-1.65,w=.84)
        li(4.5,2.07,6.21,1.95,7.9,1.46,10.1,1.44,12.8,.79,w=.76)
    po,li=shape(front[0],rot(la))
    li(.74,2.51,4.2,2.16,6.07,2.09,w=.67)
    if scale>1.2:
        po,li=shape(front[0],rot(la))
        li(3.15,-2.5,6.44,-2,8.14,-1.95,w=.53)
        po,li=shape(front[1],rot(lb))
        li(1.04,-1.65,3.16,-1.17,5.3,-1.13,w=.5)
        po,li=shape(neck,up)
        li(-4.92,7.14,-5.56,9.89,-4.98,10.77,w=.5)
        li(1.15,15.09,3.2,14.12,3.92,12.39,w=.43)
    # Convert area coverage to a clean 1-bit mask.
    return np.asarray(image.resize((128,64),Image.Resampling.BOX))>=128

def sheet(ims,w=3,factor=3):
    result=Image.new('L',(w*130,66*((len(ims)+w-1)//w)),92)
    for i,im in enumerate(ims):
        result.paste(Image.fromarray(np.asarray(im,dtype='uint8')*255),((i%w)*130+1,(i//w)*66+1))
    return result.resize((result.width*factor,result.height*factor),Image.Resampling.NEAREST)

if __name__=='__main__':
    sheet([~ink(p) for p in (rest,cock,sweep,classic,deep,jump,drop,freeze,high,fold)]+[~ink(classic,93-9j,2.1),~ink(classic,103-16j,2.9)]).save('build/poses.png')
