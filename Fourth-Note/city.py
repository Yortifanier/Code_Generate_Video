"""The dark city, in seven depth planes."""
from ink import *
from ice import ridge,snow
from cosmos import tex
def tower(c,rng,x,y,w,h,k,trim,lit=False):
 # spires with suspended cables, bridges and glass observatories
 pts=[(x-.32*w,y+.23*w),(x+.1*w,y-.45*w),(x+.32*w,y+.2*w),(x+.56*w,y+.41*w),(x+.62*w,y+h),(x-.68*w,y+h)]
 if not lit:
  poly(c,pts,linear(x-.7*w,y,x+.6*w,y,[k,blend(k,trim,.33),k,blend(k,INK,.44)]))
  poly(c,[(x+.1*w,y-.45*w),(x+.32*w,y+.2*w),(x+.56*w,y+.41*w),(x+.62*w,y+h),(x+.24*w,y+h)],INK,.43)
  poly(c,pts,trim,.32,1.4)
  ln(c,x+.1*w,y-.4*w,x+.1*w,y-w*1.17,trim,.71,1.45)
  for i in range(5):
   a=x+(i-2)*.158*w
   ln(c,a,y+.3*w,a,y+h,trim,.21,1.7)
  for i in range(5):
   yy=y+w*(.29+i*.31)
   if i in (0,1,4):
    rect(c,x-.65*w,yy,w*1.3,.066*w,k,1,1)
    ln(c,x-.65*w,yy,x+w*.65,yy,trim,.66,.96)
  if w>55:
   circ(c,x,y-.42*w,.36*w,trim,.8,1.64)
   circ(c,x,y-.42*w,.32*w,trim,.38,1.2)
   poly(c,[(x-.56*w,y+.46*w),(x-.64*w,y-.84*w),(x-.44*w,y+.34*w)],k)
 for j in range(4):
  for i in range(6):
   if rng.random()>.48:
    rect(c,x+(j-1.72)*w*.17,y+(.45+i*.31)*w,max(1,w*.043),.14*w,0xffc873 if lit else trim,.95 if lit else .11)
 if lit:
  spark(c,x+.1*w,y-w*1.15,w*.034,GOLD,.85)
  glow(c,x,y+.48*w,w*1.6,0xff9938,.49)
@lru_cache(None)
def metropolis(layer,lit=False):
 rng=random.Random(54+layer)
 def draw(c):
  for i in range(36):
   x=i*61+rng.uniform(-20,22)
   w=rng.uniform(21,114)
   y=625+layer*93+rng.uniform(-230,190)+83*sin(.011*x)+106*exp(-((x-1210)/340)**2)
   if i%6==0 and abs(x-1190)>371:y-=143
   y=max(y,229)
   k=[0x286379,0x103850,0x07192b][layer]
   if not lit:
    p=s.Path().moveTo(x,y).quadTo(x+221,y+247,x+539,y-41)
    c.drawPath(p,paint(k,.8,2 if layer else 1))
   tower(c,rng,x,y,w,1030-y,k,[0x4dabb5,0x4697ab,0x397990][layer],lit)
 return raster(2200,1050,draw,1.05)
@lru_cache(None)
def water():
 def draw(c):
  rect(c,0,0,2280,1340,linear(0,0,0,1340,[0x205175,0x0b425c,0x092a44,0x050e22]))
  blit(c,tex('sky',1),0,0,2450,a=.35,mode=ADD)
  glow(c,1256,308,1180,0x1389a4,.84)
  c.save();c.translate(0,530);c.scale(1,-.9)
  blit(c,ridge(0),-140,0,3100,a=.42)
  c.restore()
  c.save();c.translate(0,342);c.scale(1,-.86)
  blit(c,ridge(2),-415,0,3048,a=.93)
  c.restore()
  rng=random.Random(54)
  for _ in range(140):
   x=rng.uniform(0,2650);d=rng.uniform(12,162)
   poly(c,[(x,0),(x+d,0),(x+d-541,1050),(x-679,1050)],linear(0,0,0,998,[(0x6febef,.073*rng.random()),(0x58dddb,0)]),1,0,ADD)
  glow(c,1395,183,1148,0x9cebe1,.68,.71)
  for i in range(8200):
   x,y=rng.uniform(0,2280),rng.uniform(0,1340)
   circ(c,x,y,.18+rng.random()**4*1.31,0xa4f9ff,.31*rng.random())
 return raster(2280,1340,draw)
def deep(c,t,d=0,y=0):
 blit(c,water(),-316-d*.193,-246+y,2280)
 for i in range(3):
  u=1165-322*i+56*sin(.8*t+i)
  poly(c,[(u,0),(u+100,0),(u-250,830),(u-610,830)],linear(0,0,0,840,[(0xa1ffee,.11),(0x87ffff,0)]),.72,0,ADD)
def city(c,t,d,lit=0):
 deep(c,t,d)
 for i in (0,1):
  x=-220-d*(.31+.25*i)
  blit(c,metropolis(i),x,-31,2200)
  if lit>0:blit(c,metropolis(i,True),x,-31,2200,a=lit,mode=ADD)
  if i==0:glow(c,855,633,1080,0x278eab,.52,.39)
 if lit>0:glow(c,806,661,1150,0xff853d,lit*.78,.74)
def near(c,t,d,lit=0):
 blit(c,metropolis(2),-265-.86*d,142,2200)
 if lit>0:blit(c,metropolis(2,True),-265-.86*d,142,2200,a=lit,mode=ADD)
def pods(c,t):
 # translucent drifting organisms
 for i in range(31):
  q=(i*157.38)%9
  x=(i*519.7+t*26+34*sin(.88*t+i))%1945-154
  y=(i*330.2+24*sin(t+i)-t*(11+q*2))%1060-82
  r=1.6+q**1.54
  f=sin(t*2.6+3*i)
  k=0x8ef6ff if i%6 else 0xffcd86
  glow(c,x,y,r*3.4,k,.25)
  oval(c,x,y,r*(.68+.14*f),r*.84,k,.24)
  oval(c,x,y+.34*r,r*(.64+.14*f),r*.34,k,.52,1.25)
  circ(c,x,y,r*.31,k,.66)
  for j in (-1,0,1):
   p=s.Path().moveTo(x+j*r*.34,y+.5*r)
   p.cubicTo(x+j*r*.61,y+r,x-r*(.55*f+.1),y+r*1.6,x-r*(j*.31+1.1),y+r*2.18)
   c.drawPath(p,paint(k,.52,.83))
def dive(c,t):
 from model import fly
 u=(t-65)/7
 deep(c,t,168*u,125-268*u)
 glow(c,769,28,837,ICE,.63*(1-u))
 wash(c,0x020d2a,.44*u)
 pods(c,t)
 v=ease(t,65.2,72.6)
 x=624+601*v;y=102+463*(1-(1-u)**3)+24*sin(7*u)
 ang=69-76*ease(u,0,.82);r=209-80*u
 c.save();c.translate(x,y);c.rotate(ang)
 poly(c,[(.4*r,-4),(.4*r,4),(800,164),(800,-164)],linear(.39*r,0,790,0,[(MILK,.63),(0x9fc8bc,.2),(ICE,0)]),.66,0,ADD)
 c.restore()
 fly(c,t,x,y,r,ang,.74,-42+44*v,18-31*u)
 # suspended bubbles
 for j in range(44):
  dt=(j/44+t*.43)%1
  a=x-dt*268-57*sin(t+j)
  b=y-dt*412-53*cos(t-j)
  circ(c,a,b,2.1+3.7*dt,0xacffff,(1-dt)*.52,.83)
 snow(c,t,.65,1.7)
 wash(c,0xc3faff,1-ease(t,65,65.95))
