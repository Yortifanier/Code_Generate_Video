"""Seamless noise, folded ocean and the gold via atlas."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, random
from scipy.ndimage import map_coordinates
from pathlib import Path
out=Path(__file__).resolve().parent/'cache'
out.mkdir(exist_ok=True)
rng=np.random.default_rng(421)
w=2048
def noise(first,octaves,fall=.6):
    a=np.zeros((w,w),np.float32)
    for i in range(octaves):
        n=first*2**i
        p=rng.standard_normal((n,n),np.float32)
        a+=np.asarray(Image.fromarray(np.pad(p,2,mode='wrap')).resize((w,w),Image.Resampling.BICUBIC,box=(2,2,n+2,n+2)))*fall**i
    return a
y,x=np.indices((w,w),np.float32)
def warp(a,b,c):
    return map_coordinates(a,[y+b,x+c],order=1,mode='grid-wrap')
n=noise(8,9,.62)
n=warp(n,noise(7,8)*31,noise(7,8)*45)
n-=n.mean()
n/=n.std()
n2=noise(12,8,.68)
n2=warp(n2,32*np.cos(n*.92),n*39)
h=np.maximum(n2,.15)
lit=(h-np.roll(h,2,1))*.5+(h-np.roll(h,3,0))*.14
r=random.Random(281)
canvas=Image.new('L',(w*2,w*2),0)
D=ImageDraw.Draw(canvas)
def rect(x,y,width,height,fill=None,outline=None,weight=1):
    D.rectangle((x,y,x+width,y+height),fill=fill,outline=outline,width=weight)
for j in range(16):
    for i in range(16):
        x,y=i*256,j*256
        rect(x+3,y+3,250,250,r.randint(8,50),62)
        dx,dy=r.randint(-35,35),r.randint(-35,35)
        for k in range(43):
            a,b=r.randrange(60,190)+dx,r.randrange(60,190)+dy
            rect(x+a,y+b,r.randrange(9,35),r.randrange(9,35),r.randint(20,93),r.randint(30,96))
        for X,Y,ex,ey in [(0,126,1,0),(125,0,0,1),(256,126,-1,0),(126,256,0,-1)]:
            nlines=r.randint(5,15)
            for l in range(nlines):
                u=(l-nlines/2)*6
                sx=X+x+u*ey
                sy=Y+y+u*ex
                dist=26+l*2
                shift=dx*ey+dy*ex
                tx,ty=sx+dist*ex,sy+dist*ey
                D.line([(sx,sy),(tx,ty),(tx+abs(shift)*ex+shift*ey,ty+abs(shift)*ey+shift*ex),
                        (sx+122*ex+shift*ey,sy+122*ey+shift*ex)],fill=r.randint(85,255),width=r.choice([2,3,3,5]))
                if l%4==0:
                    D.ellipse((tx-3,ty-3,tx+3,ty+3),fill=244)
        a,b=x+128+dx,y+128+dy
        for q in [44,39,28,25]:
            rect(a-q,b-q,2*q,2*q,21,r.randint(112,250),2)
        for z in range(39):
            rect(a+r.randint(-18,16),b+r.randint(-18,16),4,4,r.randint(37,193))
for i in range(8):
    for j in range(4):
        D.line((0,i*512+2+j*7,w*2,i*512+2+j*7),fill=234,width=2+j%2)
        D.line((i*512+2+j*7,0,i*512+2+j*7,w*2),fill=209,width=j%3+1)
board=np.array(canvas.resize((w,w),Image.Resampling.LANCZOS))
A=np.stack([128+n*45,114+n2*43,123+lit*289,board],axis=-1)
A=np.clip(A,0,255).astype(np.uint8)
A.tofile(out/'atlas.raw')
