"""Tidal City. Urban massing, bayfront gardens, breakwaters and facades."""
from geometry import *
import random
from math import *
SLATE=0x324355; PEARL=0xe1dbc6;LIGHT=0xffc25c;TEAL=0x4cd1ea;BRASS=0xc18b59
def outline(x,y,w,d,s):
 a=w/2;b=d/2
 if s==0:return [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
 return [(x+u,y+v) for u,v in [(-a+s,-b),(a-s,-b),(a,-b+s),(a,b-s),(a-s,b),(-a+s,b),(-a,b-s),(-a,-b+s)]]
def volume(m,base,z,h,tint,mat,roof,shrink=1):
 x=sum(q[0] for q in base)/len(base);y=sum(q[1] for q in base)/len(base)
 a=[(*p,z) for p in base];b=[(x+(u-x)*shrink,y+(v-y)*shrink,z+h) for u,v in base]
 for i in range(len(base)):m.face([a[i-1],a[i],b[i],b[i-1]],tint,mat)
 m.face(b,roof,0)
def tower(m,x,y,w,d,h,rng,close):
 c=rng.choice([0x316070,0x28536a,0x254762,0x627986,0x294b58,0x794e46,0x548d9b,0x1c384d])
 side=rng.choice([PEARL,0x819ca8,0xa29b88,0xced1c7,SLATE])
 s=rng.choice([0,0,.11,.23])*min(w,d)
 z=2.5
 tier=1 if h<27 else rng.choice([1,2,2,3])
 if not close:tier=1
 for j in range(tier):
  a=outline(x,y,w,d,s)
  lh=h/tier
  volume(m,a,z,lh,c,4,side)
  if close:
   volume(m,outline(x,y,w+.42,d+.42,s),z+lh-.66,.75,side,1,side)
   if rng.random()<.51:
    volume(m,outline(x,y,w+.44,d+.44,s),z+lh-.89,.22,rng.choice([LIGHT,TEAL]),2,side)
  z+=lh
  if j<tier-1:w*=.83;d*=.83;s*=.83
 if close:
  m.box((x,y,z+1.1),(w*.65,d*.59,2.26),SLATE)
  for i in range(2):
   m.box((x-w*.18+i*w*.29,y,z+2.39),(w*.22,d*.43,.54),side,0,1)
  if h>28 and int(abs(x+y))%3==0:
   # open steel prism cap
   for a,b in zip(outline(x,y,w,d,s),outline(x,y,w*.77,d*.77,s*.77)):
    m.rod((*a,z),(*b,z+h*.13),.29,PEARL,4,1)
   volume(m,outline(x,y,w*.8,d*.8,s*.8),z+h*.13,.38,TEAL,2,SLATE)
  if h>40 and x<0:
   for a in (-1.,1.):
    px=x+a*w*.36
    m.box((px,y-d*.5-.41,z-h*.4),(.61,.63,h*.9),0xb2976e,0,1)
    m.box((px,y-d*.5-.77,z-h*.4),(.21,.11,h*.82),0xe39c49,0,2)
  if h>56:
   m.rod((x,y,z),(x,y,z+h*.11),.19,side,5,1);m.box((x,y,z+h*.11),(.43,.43,.62),0xff5641,0,2)
  if s==0:
   for signed in (-1,1):
    m.box((x+signed*w*.445,y,z-h*.5),(w*.067,d+.34,h+.3),side,0,1)
def garden(m,x,y,seed,z=2.63):
 rng=random.Random(seed);r=rng.uniform(.82,1.91)
 m.rod((x,y,z),(x,y,z+2.33*r),.11*r,0x674332,4)
 top=z+2.59*r
 a=[(x+cos(i*pi/3)*r,y+sin(i*pi/3)*r,top-.28*r) for i in range(6)]
 for j in range(6):
  m.face([a[j-1],a[j],(x,y,top+r*1.32)],rng.choice([0x468468,0x246450,0x336b4b,0x2b5644]))
  m.face([a[j],a[j-1],(x,y,top-r*.77)],0x214638)
def city(m):
 rng=random.Random(2039)
 # urban seawall
 for sign in (-1,1):
  m.box((sign*181,37,-.1),(298,396,5.2),0x516070)
  m.box((sign*32.17,37,2.23),(.42,396,.58),0xffdfa1,0,2)
  for y in range(-147,177,18):
   m.box((sign*33,y,.6),(3,2.1,4.36),SLATE)
   m.box((sign*34.68,y,3.96),(.17,.17,3.1),BRASS)
   m.box((sign*34.68,y,5.23),(.23,.23,1.43),LIGHT,0,2)
   for i in (1,2):garden(m,sign*(36+i*.65),y-2*i,y+i)
  for y in [-143,-87,-32,22,77,132]:
   m.box((sign*180,y,2.53),(284,6,.08),0x354453)
   for d in (-1,1):m.box((sign*180,y+d*2.6,2.589),(284,.15,.06),TEAL,0,2)
  for x in (63,91,119,147,175,203):
   m.box((sign*x,36,2.52),(4.55,389,.08),0x243341)
   for v in (-1,1):m.box((sign*x+v*1.96,36,2.58),(.09,389,.04),0xffb749,0,2)
  for k in range(9):
   x=sign*(51+28*k)
   for j in range(14):
    y=-129.25+j*27.5
    if x<0 and -137<y< -62 and abs(x)<90:continue
    u=abs(hypot(x/90,(y-22)/71)-1)
    if u<.32:continue
    h=rng.uniform(15,87)*(.64 if k==0 else 1.)
    if y<0:h*=.67
    if y>60 and k%4==1:h*=1.52
    tower(m,x,y,rng.uniform(12,19.6),rng.uniform(12.5,19.6),h,rng,k<4 and j<10)
  # punctuate the perimeter of the circuit with a low garden
  for i in range(44):
   x=sign*rng.uniform(43,100);y=rng.uniform(-67,110)
   if abs(hypot(x/90,(y-22)/71)-1)<.19:garden(m,x,y,927+i)
 m.box((0,143,.1),(64,166,4.8),0x637483)
 for x in (-23.,0.,23.):
  for y in (123,154,187,218):tower(m,x,y,17,19,rng.uniform(16,53) if x==0 else rng.uniform(27,78),rng,True)
 # in the distance, receding peninsulas
 m.box((0,360,.4),(940,226,4.2),SLATE)
 for i in range(100):
  x=(i%25-12)*36+rng.uniform(-5.,5.);y=274+40*(i//25)
  tower(m,x,y,rng.uniform(15,27),rng.uniform(17,28),rng.uniform(27,130),rng,False)
 for i in range(120):
  x=-940+i*16;y=625+73*sin(i*.41);z=70+30*sin(i*.32)+rng.uniform(0,25)
  m.face([(x,y,0),(x+174,y+50,0),(x+37,y+64,z)],0x2c4653)
def extra(m):
 # offshore wind parks, rooftop landing decks and suspended pedestrian bridges
 for k in (-1,1):
  for j in range(4):
   x,y=k*(70+j*49),-212-(j%2)*26
   m.rod((x,y,-2),(x,y,2.1),5.2,0x364858,10)
   m.rod((x,y,2.1),(x,y,2.59),4.4,TEAL,10,2)
   m.rod((x,y,2.6),(x,y,39),1.,PEARL,8)
   m.rod((x,y,38),(x,y,38.77),1.17,0xff743a,8,2)
 for side in (-1,1):
  for j in range(6):
   # navigation pylons along the edges of the shipping lane
   y=-256+j*54
   x=side*29.5
   if y>=-160:continue
   m.rod((x,y,-1),(x,y,1),.8,SLATE,6)
   m.rod((x,y,1),(x,y,3.5),.32,PEARL,6)
   m.rod((x,y,2.71),(x,y,3.84),.33,LIGHT if side<0 else TEAL,6,2)
def turbine(m):
 m.rod((0,-1,0),(0,2,0),1.33,PEARL,10)
 m.rod((0,1.7,0),(0,2.1,0),1.14,TEAL,10,2)
 m.rod((0,2.1,0),(0,2.7,0),.92,SLATE,10)
 for i in range(3):
  a=tau*i/3
  def p(r,w,y=1.32):return (r*cos(a)+w*sin(a),y,r*sin(a)-w*cos(a))
  m.face([p(.88,-.24),p(8,-1.27),p(20,-.41),p(21,.18),p(7,.73),p(.88,.26)],PEARL)
  m.face([p(18,-.5,1.35),p(20,-.41,1.35),p(21,.18,1.35),p(18,.28,1.35)],0xff5724)
  m.rod(p(1,0),p(7,0),.31,SLATE,4)
def windfarm():
 def pose(x,y,k):
  def f(t):
   a=t*.48+k;v=np.eye(4);v[:3,3]=(x,y,39.4)
   v[:3,:3]=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
   return v
  return f
 return [(turbine,pose(s*(70+j*49),-212-(j%2)*26,j*1.34)) for s in (-1,1) for j in range(4)]
