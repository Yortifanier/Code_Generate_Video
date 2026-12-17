"""Bake elevation, dust, paint masks and three astronomical layers. Units are texels."""
import math, random, os, sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as blur
os.makedirs('cache',exist_ok=True)
def save(name,im):
    im=im if isinstance(im,Image.Image) else Image.fromarray(np.clip(im,0,255).astype('uint8'))
    im=im.convert('RGBA')
    w,h=im.size
    with open('cache/'+name,'wb') as f:
        np.array([w,h],'<i4').tofile(f)
        f.write(im.tobytes())
    im.thumbnail((1100,720))
    im.save('cache/'+name+'.png')
def seed(n):
    global rng
    rng=np.random.default_rng(n)
    random.seed(n)
def noise(w,h,k,sy=1):
    a=rng.standard_normal((max(1,int(h/k*sy)),max(1,int(w/k))),dtype='f')
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def fb(w,h,sz=200,l=8,amp=.78,sy=1):
    a=noise(w,h,sz,sy).copy()
    for i in range(1,l):
        a+=amp**i*noise(w,h,sz/2**i,sy)
    return a
def ramp(x):return np.clip(x,0,1)
def steel(w,h):
    n=fb(w,h,300,9,.76)
    dust=ramp((fb(w,h,54,6,.84)+.5*n-2.6)*.85)
    gr=Image.new('L',(w,h))
    d=ImageDraw.Draw(gr)
    for _ in range(7300):
        x=random.randrange(w); y=random.randrange(h)
        d.line((x,y,x+random.gauss(-15,25),y+random.gauss(4,15)),random.randint(25,115),random.choice([1,1,2]))
    for _ in range(51000):
        x=random.randrange(w); y=random.randrange(h)
        r=random.paretovariate(2.6)
        d.ellipse((x-r,y-r,x+r,y+r),random.randrange(80,245))
    m=np.array(gr,dtype='f')/255
    return n,dust,m
def light(h,col,aogain=1):
    v,u=np.gradient(blur(h,.85))
    m=1/np.sqrt(1+v*v+u*u)
    dif=ramp((.44 + v*.39 - u*.81)*m)
    spec=ramp((.91 + v*.18 - u*.374)*m)**40
    ao=1-ramp((blur(h,14)-h)*aogain/9)*.94
    lum=ao*(.12+dif*1.45)
    return np.dstack([col[...,k]*lum*b+spec*q*ao+np.clip(v,0,1)*ao*fill for k,(b,q,fill) in enumerate(((.96,171,0),(1,161,11),(1.06,144,21)))])
def bolt():
    seed(76); w=h=2880
    n,dust,m=steel(w,h)
    y,x=np.mgrid[-h//2:h//2,-w//2:w//2].astype('f')
    r=np.hypot(x,y); a=np.arctan2(y,x)
    hexagon=r*np.cos((a+.24)%(np.pi/3)-np.pi/6)
    z=(ramp((r-1010)/29)-ramp((r-802)/17))*92 + 25*ramp((r-825)/11)
    z+=ramp((990-r)/45)*45 +ramp((795-r)/55)*35
    z-=ramp((352-hexagon)/27)*145
    z+=ramp((240-hexagon)/12)*17
    for i in [427,450,695,728,1107,1125,1182]:
        z-=ramp(1-abs(i-r)/5)*4
    for i in range(12):
        z-=ramp((r-875)/9)*ramp((954-r)/9)*ramp((11-abs(np.sin(a-i*math.pi/12)*r))/5)*9
    z+=ramp((r-404)/30)*ramp((782-r)/15)*(.75*np.sin(r*.62+n*.1)+.14*np.cos(r*1.855))
    z+=n*.95+noise(w,h,1)*.24+dust*2.3+m*4.6
    t=99+13*n+42*m+21*np.sin(a*2.1+r*.0008)*(r<815)-46*ramp((349-hexagon)/14)-62*ramp((r-801)/12)*ramp((860-r)/13)
    col=np.dstack((t+35*dust,t*1.08+12*dust,t*1.13-21*dust))
    pic=light(z,col)
    pic*=(1-.60*ramp((r-1050)/900))[...,None]
    save('bolt',pic)
    save('relief',np.dstack([np.clip(65+z,0,255)]*3))
def panel():
    seed(11); w=3840;h=1920
    n,dust,m=steel(w,h)
    paint=Image.new('RGB',(w,h),(51,61,66));ht=Image.new('L',(w,h),60)
    d=ImageDraw.Draw(paint);e=ImageDraw.Draw(ht)
    dark=(19,25,28);white=(187,183,164);gold=(205,100,30);iron=(80,91,95)
    def deck(x,y,b,h,c,z,rad=12):
        d.rounded_rectangle((x,y,x+b,y+h),rad,c)
        e.rounded_rectangle((x,y,x+b,y+h),rad,z)
    def label(x,y,size,s,c):
        d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',size),fill=c)
    def screw(x,y,r):
        for k,c,z in [(1,dark,80),(.78,iron,155),(.57,(150,156,150),151),(.27,dark,134)]:
            d.ellipse((x-k*r,y-k*r,x+k*r,y+k*r),fill=c);e.ellipse((x-k*r,y-k*r,x+k*r,y+k*r),fill=z)
    for a in range(40):
        x=random.randrange(w);y=random.randrange(h)
        deck(x,y,random.randrange(90,1240),random.randrange(48,390),iron,random.randrange(50,85))
    for j in range(11):
        x=j*380
        for y in [-45,1530]:
            deck(x,y,358,428,dark,81)
            deck(x+12,y+15,335,395,iron,100)
            for i in range(16):
                deck(x+31,y+32+i*21,280,14,dark,91,2)
            for q in [x+15,x+340]:
                for p in [y+18,y+400]:screw(q,p,8)
    deck(175,270,3465,1380,dark,70,86)
    deck(230,300,3320,1260,iron,109,50)
    deck(420,326,2870,1186,dark,104,66)
    deck(453,346,2814,1136,(122,126,121),132,54)
    d.rectangle((455,620,3267,655),gold);d.rectangle((455,670,3267,677),dark)
    label(880,716,440,'72',white)
    label(1535,833,176,'TIDAL',dark)
    label(1551,1060,47,'S   U   R   V   E   Y   /   N   °   2   1   4',white)
    label(996,1285,35,'FAR   SOLAR   ARRAY     +    0326   A     |     680   kPa',dark)
    label(1015,436,63,'SEAL    //    C',white)
    for j in range(100):
        x=1652+j*8;d.line((x,475,x,568),dark,random.randrange(1,7))
    for x in (676,3046):
        for y in [492,960,1334]:
            screw(x,y,85)
    for x in [268,3448]:
        for y in range(385,1490,118):screw(x,y,21)
    for i in range(12):
        x=2420+(i%4)*120;y=795+i//4*132
        deck(x,y,105,109,dark,98);deck(x+14,y+11,77,85,iron,123)
        for k in range(5):deck(x+20,y+17+k*15,64,9,dark,115,3)
    for i in range(20):
        x=2322+i*31
        d.polygon([(x,1277),(x+14,1277),(x+40,1340),(x+26,1340)],fill=gold if i%2 else dark)
    z=blur(np.array(ht,'f'),3)*.6 + n*.5 + 2*m+dust + .12*noise(w,h,1)
    tex=np.asarray(paint).astype('f')
    tex+=(n*9 + 56*m-42*dust)[...,None]
    save('panel',light(z,tex))
if __name__=='__main__':
    bolt();panel()
