"""Render the rooftop arcade from the Dab FX rig. Run with python tools/arcade.py."""
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw
from banner import ink, pose, grow, binary_fill_holes, logo, CREAM, LIME, INK

OUT = Path(__file__).resolve().parents[1] / 'docs' / 'arcade'
VIOLET = (100, 65, 229)
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]) / 16


def gradient(w, h, stops):
    y, x = np.indices((h, w))
    t = (y + BAYER[y%4, x%4]*4) // 5 * 5
    rows, colors = zip(*stops)
    return np.stack([np.interp(t, rows, c) for c in zip(*colors)], axis=2).astype('uint8')


def city():
    rng = Random(12864)
    pick, rand = rng.choice, rng.randrange
    w, h = 512, 180
    img = Image.fromarray(gradient(w,h,[
        (0, (8,6,27)), (38, (22,14,64)), (84, (59,32,137)),
        (117, (139,58,196)), (141, (240,96,178)), (165, (255,156,147))]))
    d = ImageDraw.Draw(img)
    for i in range(510):
        x, y = rand(w), rand(115)
        c = pick(['#544892','#7657cc','#ad94fb','#ffdcff'])
        if i%17 == 0:
            a = pick([1,2])
            d.line((x-a,y,x+a,y), c)
            d.line((x,y-a,x,y+a), c)
            c = CREAM
        d.point((x,y),c)
    for i in range(47):
        x, y = rand(w), rand(72,145)
        color = '#9752cf' if y > 100 else '#53339d'
        for k in range(rand(2,6)):
            u = x + rand(-17, 10)
            d.rectangle((u,y,u+rand(7,43),y+rand(2)),color)
            y += rand(1,4)
        d.line((x-15,y,x+9,y),'#f184d0' if y > 110 else '#7954df')
    # Three depths of towers, each with lit and shaded faces.
    for layer, (base,shade,edge,width,lights) in enumerate([
        ('#ac4ba5','#9143a6','#fa96cb',6,['#ffaccc','#fa8ac0']),
        ('#492794','#35217a','#d96dde',10,['#8951db','#ed80cf','#ffb197']),
        ('#1b1049','#100c32','#9452db',16,['#4e3297','#8659f5','#ff679d','#ffd69c'])]):
        x = -5
        while x < w:
            b = rand(width//2,width+4)
            y = rand(119+7*layer,157+7*layer)
            if layer and rand(5) == 0:
                y -= rand(10,31)
            middle = x + b//3
            if rand(3):
                d.rectangle((middle,y-rand(2,6),x+b-2,y),shade)
            if rand(3) == 0:
                top = y-rand(6,22)
                d.line((middle,y,middle,top),shade)
                d.line((middle-1,top+7,middle+1,top+7),base)
                d.point((middle,top),'#ff8ca7')
            d.rectangle((x,y,x+b,h),base)
            d.rectangle((x,y,middle,h),shade)
            d.line((x,y,x+b,y),edge)
            if layer == 2:
                d.line((x+b,y,x+b,h),'#583baa')
            for row in range(y+2,h,3):
                c = pick(lights)
                for col in range(middle+2,x+b,3):
                    if rand(10)<4:
                        d.line((col,row,min(x+b-1,col+layer//2),row),c)
                if layer==2 and rand(2):
                    d.point((x+1,row),'#6445c1')
            x += b + rand(1,4)
    # Shadowed rooftop service buildings and their sagging power lines.
    for i,x in enumerate(range(-20,w,47)):
        for u in range(47):
            y = 144 + round(12*(1-((u-23)/23)**2))
            d.point((x+u,y),INK)
            d.point((x+u,y+3+u//16),INK)
        d.rectangle((x-1,137,x+1,h),INK)
        d.rectangle((x-5,141,x+5,142),INK)
        for a in [-4,4]:
            d.line((x+a,139,x+a,143),INK)
        top = rand(158,174)
        d.rectangle((x-11,top,x+22,h),INK)
        d.line((x-11,top,x+22,top),'#644ab4')
        for k in range(4):
            d.line((x+6,top+3+2*k,x+18,top+3+2*k),'#38236e')
    img.save(OUT/'sky.png')


def floor():
    w,h = 512,48
    img = Image.fromarray(gradient(w,h,[(0,(48,26,102)),(16,(21,13,54)),(42,INK)]))
    d = ImageDraw.Draw(img)
    for i in range(-16,17):
        d.line((256+i*17,0,256+i*42,h),'#462687')
    for y in (4,9,17,29,46):
        d.line((0,y,w,y),'#4e2d94')
        d.line((0,y+1,w,y+1),INK)
    d.line((0,0,w,0),'#e6b7ff')
    d.line((0,1,w,1),'#975aff')
    d.line((0,2,w,2),'#1c0c42')
    img.save(OUT/'floor.png')


def moon():
    y,x = np.indices((144,144))
    a = np.zeros((144,144,4),'uint8')
    radius = np.hypot(x-71.5,y-71.5)
    a[(radius<64)&(radius>60)&((x+y)%2==0)] = (*CREAM,145)
    a[radius<59] = (*CREAM,255)
    for i in range(6):
        row = 89+i*7
        a[row:row+1+i//2] = 0
    for i in range(32):
        t = i*np.pi/16
        if np.sin(t)>.26:
            continue
        u = (x-71.5)*np.cos(t)+(y-71.5)*np.sin(t)
        v = (x-71.5)*np.sin(t)-(y-71.5)*np.cos(t)
        a[(u>=66)&(u<72-3*(i%2))&(abs(v)<.95)] = (*LIME,255)
    return Image.fromarray(a)


def dancer(t):
    side = 1 if t<20 else -1
    # Hold the hit on the downbeat, then wind up for the opposite side.
    phase = [.38,.39,.40,.42,.44,.46,.48,.50,.52,.54,.56,.59,.64,.72,.84,.95,0,.11,.19,.28][t%20]
    p = pose(0,phase)
    body = np.vstack([ink(p,complex(64,128-59*2-64*k),2,side,t*3) for k in (0,1)])
    a = np.zeros((128,128,4),'uint8')
    a[grow(binary_fill_holes(body),1)] = (*CREAM,255)
    a[body] = (*INK,255)
    return Image.fromarray(a)


def title():
    mask = np.pad(np.kron(logo[6:37,:62],np.ones((3,3),bool)).astype(bool),12)
    a = np.zeros((*mask.shape,4),'uint8')
    for n,c in [(8,INK),(6,(57,27,136)),(3,VIOLET),(0,(192,160,255))]:
        a[grow(np.roll(mask,n,axis=0),2)] = (*c,255)
    a[grow(mask,1)] = (*INK,255)
    a[mask] = (*CREAM,255)
    y,x = np.indices(mask.shape)
    a[mask & (y>=81)] = (*LIME,255)
    return Image.fromarray(a).crop((11,8,194,116))


def marquee(mark, disc, sprite):
    banner = Image.new('RGB',(320,47),INK)
    d = ImageDraw.Draw(banner)
    for flip in (False,True):
        for x in range(0,120,5):
            height = round(4+13*abs(np.sin(x*.074))+4*np.cos(x*.34))
            for k in range(0,height,3):
                color = VIOLET if k<8 else '#af89ff' if k<14 else LIME
                d.rectangle((x,22-k,x+2,23-k),color)
                d.rectangle((x,25+k,x+2,26+k),color)
        banner.paste(disc, (-3,-42),disc)
        banner.paste(sprite,(5,-26),sprite)
        banner = banner.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    small = mark.resize((76,45), Image.Resampling.NEAREST)
    banner.paste(small,(122,1),small)
    banner.save(OUT/'marquee.png')
    icon = Image.new('RGB',(32,32),LIME)
    d = ImageDraw.Draw(icon)
    d.polygon([(5,13),(15,13),(15,6),(18,6),(27,15),(27,17),(18,26),(15,26),(15,19),(5,19)],INK)
    icon.save(OUT/'icon.png')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    city()
    floor()
    mark, disc = title(), moon()
    mark.save(OUT/'logo.png')
    disc.save(OUT/'moon.png')
    strip = Image.new('RGBA',(128,128*40))
    for t in range(40):
        strip.paste(dancer(t),(0,t*128))
    strip.save(OUT/'dance.png')
    marquee(mark,disc,dancer(0))
