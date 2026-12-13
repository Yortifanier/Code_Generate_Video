"""Projection and texture generation for ice worlds, nebulae and the sun."""
from ink import *
from orbs import orb
from scipy.ndimage import map_coordinates
from pathlib import Path
from PIL import Image
CACHE=Path('cache');CACHE.mkdir(exist_ok=True)
def noise(x,y,f,seed):
 grid=np.random.default_rng(seed).standard_normal((192,192),dtype=np.float32)
 return map_coordinates(grid,[x*f,y*f],order=1,mode='grid-wrap')
def fbm(x,y,f,i=6,decay=.53,seed=1):
 z=0
 for j in range(i):
  z=z+noise(x,y,f,seed+j)*decay**j
  x,y=.8*x+.6*y,-.6*x+.8*y;f*=2.05
 return z
def clamp(x):return np.clip(x,0,1)
def rgb(shape,base=0):
 return np.zeros(shape+(3,),np.float32)+np.array(base,np.float32)
def light(z,col):return z[:,:,None]*np.array(col,np.float32)
def save(img,path):
 Image.fromarray(np.clip(img,0,255).astype('uint8')).save(path,compress_level=1)
def nebula(variant,path):
 Y,X=np.mgrid[0:1480,0:2680].astype('f')/1480
 u=X-.88;v=Y-.48
 s0=variant*109+11
 if variant==1: v+=.44*u-.06*np.sin(6*u)
 if variant==2:
  u,v=u*.82+v*.58,(-u*.58+v*.82)*1.84
  r=np.sqrt(u*u+v*v)
  th=1.8*np.log(r+.08)
  u,v=u*np.cos(th)+v*np.sin(th),v*np.cos(th)-u*np.sin(th)
 a=fbm(u,v,3.5,5,.55,s0)
 b=fbm(u,v,6,6,.5,s0+9)
 d=fbm(u+.060*a,v+.060*b,8,7,.63,s0+18)
 e=fbm(u+.03*b,v+.04*d,16,7,.59,s0+27)
 w=v+.069*a+.032*b
 if variant==2:w=v+.012*d+.02*b
 fog=np.exp(-abs(w)*5.7)*clamp(.64+.28*d+.18*e)
 dust=np.exp(-abs(w+.005*d)*13)*clamp(.5+.62*b+.26*e)
 rim=np.exp(-abs(w-.029*a+.01*e+.031)*12)*clamp(.5+.42*e+.3*d)
 far=clamp(1-abs(w+.15)*1.6+.05*d)
 z=rgb(Y.shape,(3,8,19))
 if variant==2:
  fade=np.exp(-3.8*r)
  z+=light(fade,(24,43,83))
  z+=light((2.5+e*.2)*fade*fog,(133,117,183))
  z+=light(2*rim*fade,(208,142,118))
  z*=1-.74*dust[:,:,None]
  z+=light(np.exp(-r*12),(221,122,51))+light(np.exp(-r*32),(249,232,191))
 else:
  z+=light(far,(6,13,23))
  z+=light(fog*(1.14+.26*d), (14,74,101) if variant==1 else (47,44,111))
  z+=light(rim,(48,68,85) if variant==1 else (91,58,52))
  z*=1-.7*dust[:,:,None]
  z+=light(np.exp(-np.abs(u+.61)*3)*np.exp(-abs(v+.18)*3),(22,14,20))
  z+=light(clamp(.45+b*.36)*np.exp(-np.abs(w-.18)*5),(21,12,29))
 rng=np.random.default_rng(s0+40)
 sub=rng.random(Y.shape,dtype='f')
 z+=light((sub**50)*fog*rng.uniform(.3,1,Y.shape).astype('f'),(68,58,47))
 z+=light(rng.standard_normal(Y.shape,dtype='f'),(1.6,1.67,1.8))
 save(z,path)
@lru_cache(None)
def tex(typ,variant):
 if typ!='sky':return orb(variant)
 p=CACHE/(typ+str(variant)+'.png')
 if not p.exists():nebula(variant,p)
 return s.Image.open(str(p)).makeRasterImage()
def starfield(c):
 rng=random.Random(28)
 for i in range(10050):
  x=rng.random()*3200;y=rng.random()*1800
  r=.33+1.4*rng.random()**5
  k=rng.choice([0xffefdb,0xeef9ff,0x89b6f8,0x8fd9ff,0xe4d0d4])
  if i<110:glow(c,x,y,10*r,k,.46)
  if i<24:spark(c,x,y,1.4*r,k,.89,.68)
  circ(c,x,y,r,k,.15+rng.random()*.62)
@lru_cache(None)
def stars():return raster(3200,1800,starfield)
def sky(c,t,dx=0,dy=0,zoom=1,v=1,luma=1):
 wash(c,INK)
 w=2020*zoom
 blit(c,tex('sky',v),800-w*.5+dx,450-w*.27612+dy,w,a=luma)
 blit(c,stars(),800-1260*zoom+dx*1.65,450-708.75*zoom+1.65*dy,2520*zoom,a=.92*luma,mode=ADD)
 for j in range(33):
  x=((j*654+456)%2063-1031)*zoom+800+dx*1.65
  y=((j*j*45+244)%1161-582)*zoom+450+dy*1.65
  if -30<x<1630 and -30<y<930:spark(c,x,y,(1.5+.7*sin(t*2+j*52))*zoom,ICE if j%2 else GOLD,.8)
@lru_cache(None)
def rings():
 def draw(c):
  rng=random.Random(94)
  c.translate(1500,420);c.scale(1,.28)
  for rr,w,a in [(692,49,.095),(745,9,.45),(772,18,.3),(867,115,.39),(976,64,.32),(1045,20,.2),(1104,61,.08),(1180,6,.24),(1300,2,.33),(1400,28,.06)]:
   circ(c,0,0,rr,0x85bccf,a,w)
   for j in range(int(w*1.6)):
    circ(c,0,0,rr+rng.uniform(-.58,.58)*w,rng.choice([0xffe7b6,0x6ca7bd,0x62b6df,0xefffe8,0x071025]),rng.uniform(.08,.65),rng.uniform(.68,2.8))
  for _ in range(5200):
   p=rng.uniform(634,1265);a=rng.random()*tau
   circ(c,cos(a)*p,sin(a)*p,rng.random()*1.45,0xffefca,rng.random())
 return raster(3000,840,draw)
def planet(c,x,y,r,tilt=-19,t=0,rings_on=True):
 c.save();c.translate(x,y);c.rotate(tilt)
 def disk(back):
  c.save();c.clipRect(s.Rect.MakeLTRB(-3*r,-r if back else 0,3*r,0 if back else r))
  blit(c,rings(),-3*r,-.84*r,6*r,a=1 if back else .83)
  c.restore()
 if rings_on:disk(True)
 circ(c,0,0,1.4*r,rad(0,0,r*1.4,[(0x56aeed,0),(0x2578cc,.17),(0x72daff,.56),(0x4aabff,.09),(0x4687af,0)],[0,.67,.709,.768,1]),.8,0,ADD)
 c.rotate(-tilt+1.2*sin(.2*t));blit(c,tex('planet',1),-1.01*r,-1.01*r,2.02*r);c.rotate(tilt-1.2*sin(.2*t))
 if rings_on:disk(False)
 c.restore()
def sun(c,t,x,y,r,fire=1):
 glow(c,x,y,r*4.9,0xff6738,.42*fire)
 glow(c,x,y,r*1.85,0xffb442,.77*fire)
 c.save();c.translate(x,y);c.rotate(5*t)
 blit(c,tex('sun',0),-1.01*r,-1.01*r,r*2.02)
 if r>50:
  for i in range(105):
   c.rotate(137.5)
   f=(.48+.48*sin(i*91))**3
   h=r*(.03+(.5+.5*sin(3*t+i*22))**2*.34)*f
   for j in range(4):
    p=s.Path().moveTo(-.062*r,-.94*r)
    p.cubicTo(-.154*r,-r-1.6*h+j*.021*r,.11*r,-r-h*(.8+.7*sin(t+i))+.013*j*r,.07*r,-.98*r)
    c.drawPath(p,paint(0xff672f,.14,.0035*r,ADD))
 c.restore()
 if r>40:
  circ(c,x,y,r*1.35,rad(x,y,r*1.35,[(0xffb74d,0),(0xffbf65,.26),(0xffcea0,.95),(0xff843e,.16),(0xff623c,0)],[0,.68,.74,.79,1]),.98,0,ADD)
 else:spark(c,x,y,r*1.05,0xffae5c,1,2)
def shooting(c,t,dx=0,mag=1,color=ICE):
 rng=random.Random(3)
 for i in range(75):
  x=(rng.uniform(0,2200)-dx*(.6+(i%17)*.05))%2200-220
  y=rng.uniform(0,920);w=(10+i%7*16)*mag
  ln(c,x,y,x-w,y,linear(x,y,x-w,y,[color,(color,0)]),.15+.23*(i%3==1),.6+i%4*.5,ADD)
if __name__=='__main__':
 for v in (1,2,0):
  test(lambda c:(sky(c,4,v=v),sun(c,10,250,380,136),planet(c,1130,437,290)),f'cos{v}.jpg',1280)
