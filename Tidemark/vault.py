"""Analytic cylindrical dusk environment • no imported photos or textures."""
import numpy as np
import scipy.ndimage as ndi
from PIL import Image,ImageDraw
from math import *
from random import uniform,seed,randint
np.random.seed(319);seed(44)
W,H=8192,1240
S=W/(2*pi)
x=np.arange(W,dtype='f')[None,:]
y=np.arange(H,dtype='f')[:,None]
A=(x-W*.5)/S
u=(H-1-y)
v=u/S
dist=np.sqrt((A-2.32)**2+(v-.152)**2)
def noise(D,Y):
    g=np.random.rand(ceil(H/Y)+1,ceil(W/D)+1).astype('f')
    return ndi.map_coordinates(g,np.array(np.broadcast_arrays(y/Y,x/D)),order=3,mode='wrap')
def grad(x,stops):
    return np.stack([np.interp(x,[z[0] for z in stops],[z[1][k] for z in stops]) for k in range(3)],axis=-1).astype('f')
def mix(a,b,c):
    return a+(b-a)*c[...,None]
def sat(a):
    return np.clip(a,0,1)
def save(out):
    return Image.fromarray(np.clip(out,0,255).astype('uint8'))
sky=grad(v,[(0,(255,171,99)),(.069,(255,186,133)),(.18,(230,163,128)),(.31,(141,125,128)),(.52,(70,87,111)),(.92,(32,46,65))])
n=sum(noise(505/2**k,135/2**k)*.63**k for k in range(8))
n+=.18*noise(140,13)
cloud=sat((n-n.mean()-.09)*6.2)*sat((v-.013)*9)
lit=sat((ndi.shift(n,(-12,8),order=1)-n)*3+.58)
rays=grad(v,[(0,(255,204,135)),(.09,(249,139,81)),(.3,(251,171,115)),(.54,(246,206,177))])
shadows=grad(v,[(0,(224,115,83)),(.18,(123,91,98)),(.52,(69,76,101))])
sky=mix(sky,mix(shadows,rays,lit),cloud)
del n,lit,rays,shadows
halo=np.exp(-dist*6)
sky+=halo[...,None]*[89,72,38]
sky+=np.exp(-dist[...,None]*26)*[145,119,71]
sky+=sat((.015-dist)*S)[...,None]*[60,90,129]
im=save(sky); del sky,dist,v
draw=ImageDraw.Draw(im)
def field(n,std):
    return ndi.gaussian_filter1d(np.random.randn(W),n,mode='wrap')*(2*n)**.5*std
def palm(x,y,h,c):
    u=x+uniform(-.3,.3)*h
    m=y-h
    draw.polygon([(x-h*.033,y),(x+h*.025,y),(u,m),(u-h*.045,m)],fill=c)
    for j in range(9):
        endx=u+uniform(-.5,.5)*h
        endy=m+uniform(-.29,.33)*h
        px,py=u,m
        for q in range(1,8):
            t=q/7
            ax,ay=u+t*(endx-u),m+t*(endy-m)-sin(t*pi)*.16*h
            draw.line((px,py,ax,ay),c,max(1,int((1-t)*h*.091)))
            draw.line((ax,ay,ax-.02*h,ay+uniform(.07,.15)*h),c,1)
            px,py=ax,ay
for i,c in enumerate([(166,111,102),(125,92,93),(84,71,77),(53,51,56),(33,39,42)]):
    hill=field(180,42-i*6)+field(47,12)+field(10,5)+field(2,2)+field(.51,1.6)
    hill=np.maximum(hill+100-i*20,6)*(.95-.45*np.exp(-abs(A[0]-2.32)*4))
    if i==4:hill*=.43
    for a,h in enumerate(hill):
        a=int(a)
        d=H-int(h)
        add=24*exp(-((a-W*.5-2.32*S)/666)**2)+uniform(-1,1)
        col=tuple(int(b+add*j)for j,b in zip([1,.71,.42],c))
        draw.line((a,d,a,H),col,1)
        if i>=3 and randint(1,17)==1:
            r=uniform(1,4 if i==3 else 8)
            draw.ellipse([a-r,d-r,a+r,d+r],fill=col)
        if i==4 and randint(1,71)==1:
            palm(a,d+3,uniform(11,40),col)
    if i==3:
        for a in (4980,5710,6320,6930,7560):
            for j in range(3):
                x=a+j*58
                c=(53,45,51)
                h=H-randint(62,97)
                draw.line((x,h,x,H),c,5)
                draw.line((x-20,h+2,x+70,h-22),c,3)
                draw.line((x-19,h,x-1,h-21,x+62,h-20),c,1)
                draw.line((x-4,h-21,x-4,h),c,1)
                draw.line((x+59,h-19,x+59,h+11),c,1)
                draw.rectangle([x-3,h-22,x,h-20],fill=(252,130,41))
im.save('dusk.jpg',quality=94,subsampling=0)
with open('sky.bin','wb')as f:f.write(im.tobytes())
