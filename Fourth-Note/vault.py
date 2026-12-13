"""Cues at the archive. Time is expressed in seconds on the final print."""
from ink import *
from city import city,near,deep,dive
from station import station
from diver import diver,tip
from ice import snow
from craft import ship
from cosmos import sky,planet
def bell(c,t,x,y,r,power,heat,bright=0):
 k=blend(ICE,GOLD,heat)
 circ(c,x,y,r,rad(x-r*.24,y-r*.31,r*1.43,[0x2a6268,0x071627,0x0f434d]))
 circ(c,x,y,r*1.14,k,.58,1)
 circ(c,x,y,r,k,.83,2)
 arc(c,x,y,r*.82,211,83,MILK,.75,r*.055)
 arc(c,x,y,r*.84,43,55,k,.64,r*.044)
 if power>0:
  glow(c,x,y,r*6.5,k,.56*power)
  circ(c,x,y,.8*r,k,.63*power,0,ADD)
  spark(c,x,y,r*.36,k,power,1.1)
  glow(c,x,y,r*3.15,k,.49*power)
  circ(c,x,y,(1.11+.16*sin(t*2.8))*r,k,.56*power,1.3,ADD)
 if bright:
  glow(c,x,y,r*16,k,bright,.62)
  glow(c,x,y,r*25,k,bright,.04)
def core(c,t,x,y,r,opening=1,charge=0,hot=0,tilt=0,notes=None):
 k=blend(0x4be9ff,0xff8a42,hot)
 glow(c,x,y,r*1.45,k,.14+.42*opening)
 # hanging shafts of light
 for i in (-1,1):
  gradient=linear(x,y,x,y+548*i,[(k,.55),(k,.16),(k,0)])
  poly(c,[(x-1,y),(x+1,y),(x+41,y+642*i),(x-41,y+642*i)],gradient,.76*opening,0,ADD)
  ln(c,x,y,x,y+572*i,gradient,.93*opening,1.4,ADD)
 clock=t if t<126 else (126-5*(t-126) if t<135 else t-54)
 station(c,clock,x,y,r,tilt,.09+.9*opening,hot)
 # The broad hand tracks the clock reversal underneath the four bells.
 for period,length in [(13,.83),(61,.59)]:
  ang=clock*tau/period-pi/2
  q=lambda a,b: (x+cos(tilt)*r*(cos(ang)*a-sin(ang)*b),y+r*(sin(ang)*a+cos(ang)*b))
  pts=[q(.175,0),q(.303,.023),q(length,0),q(.303,-.023)]
  poly(c,pts,0xab6c37,.81)
  poly(c,pts,0xffde98,.97,max(1,r*.003))
  circ(c,*q(.3,0),r*.012,0x203845)
 if opening<=0:return
 for j in range(12):
  angle=.042*t+j*pi/6
  xx=x+r*cos(angle)*cos(tilt);yy=y+r*sin(angle)
  if j%3==0:spark(c,xx,yy,r*.013,k,.87*opening)
 for j in range(2):
  u=(t*.197+j*.5)%1
  if charge>.04:circ(c,x,y,(.24+.99*u)*r,k,charge*(1-u)*.69,1.7,ADD)
 glow(c,x,y,r*.75,0x011027,.93*opening,.81,NORMAL)
 if notes is not None:
  ln(c,x-.346*r,y,x+.346*r,y,k,.54*opening,1.3,ADD)
  for i,value in enumerate(notes):
   xx=x+(.202*r)*(i-1.5)
   if opening>.3:bell(c,t,xx,y,r*.055,value*.72,.76+.24*hot,value*.025)
   if value>.8:glow(c,xx,y,r*.19,GOLD,(value-.8)*.45)
 else:
  spark(c,x,y,r*.048,k,.93*opening)
def illuminate(c,t,x,y,r,energy=1):
 # radial rays and streamers in the wave of returned sound
 rng=random.Random(66)
 for i in range(132):
  a=rng.random()*tau
  f=(rng.random()+t*rng.uniform(.23,.89))%1
  ra=r*(.16+1.7*f)
  s0=xy(x,y,ra,a);s1=xy(x,y,ra+rng.uniform(0,73)*f,a)
  k=GOLD if i%2 else 0xfff4c8
  ln(c,*s0,*s1,k,energy*(1-f),1.1,ADD)
  if i%4==0:glow(c,*s1,22,k,energy*(1-f))
def lamps(t,q):return [ease(t,q+a,q+a+.085) for a in (0,1,2.5,999)]
def arrival(c,t):
 u=(t-72)/7.5
 city(c,t,-109+187*u)
 x=1138-124*u;y=373+28*u
 core(c,t,x,y,213+77*u,ease(t,78.2,80)*.25,0,0,-.71+.36*u)
 for j in range(3):
  v=(t*.29+j/3)%1
  circ(c,x,y,77+430*v,ICE,.29*window(v,0,1,.49),1.32,ADD)
 # hatch opens on the slow approach
 sx=181+173*ease(u,0,.64);sy=587-51*u+6*sin(t*1.4)
 ship(c,t,sx,sy,161-31*u,-6,.64*(1-ease(u,0,.6)),gear=.35*u,pilot=u<.32)
 if u>.32:
  v=ease(u,.32,1.13)
  xx=sx+42+284*v;yy=sy-16-62*sin(v*2)
  glow(c,xx,yy,89,ICE,.34)
  diver(c,t,xx,yy,41+31*ease(u,.32,.64),11+16*v,.23)
 near(c,t,-109+187*u);snow(c,t,.61,.7)
def wake(c,t):
 u=(t-79.5)/9
 v=ease(u,-.17,1.22)
 city(c,t,70+173*u)
 x=1100-83*v;y=401+26*v;r=356+196*v
 f=ease(t,79.4,81.58)
 core(c,t,x,y,r,.19+.81*f,.31*f,0,-.44+.62*u,lamps(t,84))
 for q,i in zip((84,85,86.5),(-1.5,-.5,.5)):
  b=(t-q)*.61
  if 0<b<1:
   xx=x+r*.202*i
   circ(c,xx,y,r*(.084+b*.94),GOLD,.86*(1-b)**2,2.7,ADD)
   glow(c,xx,y,.44*r,0xffb64a,.55*(1-b))
 diver(c,t,210+256*v,476+41*sin(t*.8),209+147*v,19-7*v,.21+.26*f,.15+.48*ease(t,83,88))
 snow(c,t,.79,.42)
def gaze(c,t):
 u=(t-88.5)/7.5
 v=ease(u,0,1.09)
 deep(c,t,79*u)
 glow(c,1170,334,932,0xff8944,.51)
 h=1786+1571*v
 xx=561-171*v;yy=453-59*v+9*sin(t*2)
 diver(c,t,xx,yy+.344*h,h,2-5*v,.08,.06+.72*v)
 # one drop suspended in front of the visor
 x=1223-395*ease(u,.39,1);y=361+26*sin(t*.76)
 b=ease(t,92,96)
 for i in range(4):
  a=(t*.41+i*.25)%1
  circ(c,x,y,(13+a*310)*(1+3*b),ICE,(1-a)*.36,1.2,ADD)
 bell(c,t,x,y,22+24*v+310*b**4,.66+.12*sin(t*5),.94-.89*b,.17)
 snow(c,t,.08,.31)
 wash(c,0xbffffe,ease(t,95.08,96))
def homecoming(c,t):
 u=(t-114)/7.5
 v=ease(u,-.18,1.15)
 city(c,t,222-109*u)
 x=1094-126*v;y=416;r=724-357*v
 core(c,t,x,y,r,1,.2,.57-.48*u,-.44*v,[1,1,1,0])
 diver(c,t,231+197*v,541-26*u+23*sin(t*1.2),572-265*v,10+9*u,.39+v*.17,.91-.7*v)
 snow(c,t,.31,1.1)
 glow(c,266,0,1440,coral,.77*ease(u,.54,1))
 wash(c,0xffd4a3,1-ease(t,114,115.39))
def countdown(c,t):
 u=(t-126)/4
 city(c,t,243-382*u)
 core(c,t,921+106*u,455,266+61*u,.8,.22,0,-.6+.26*u,[1,1,1,0])
 diver(c,t,650+58*u,472+18*sin(4*u),79+62*u,18,.5,.52)
 near(c,t,243-382*u)
 glow(c,310,4,1441,0xff5734,.69+.28*u,1)
 glow(c,335,0,1033,0xffba69,.68+u*.32,.68)
 snow(c,t,-3-3*u,-2,1.2,GOLD)
def lastcall(c,t):
 u=(t-130)/5
 city(c,t,-157+213*u)
 x=1052-10*u;y=403; r=515+95*u
 core(c,t,x,y,r,1,.64,.58,.2-.5*u,lamps(t,131))
 glow(c,219,48,879,0xff8144,.71*(1-u))
 diver(c,t,136+369*u,643-125*u,721-281*u,13+11*u,.48+.24*u,.77)
 snow(c,t,1.3,-1.5,.84,GOLD)
def answer(c,t):
 # the camera moves in twice, with the cut to the hand at the musical stop
 close=t>=137
 u=ease(t,135,140);warm=ease(t,140,141.98)
 if close:
  v=ease(t,137,140)
  h=2461+419*v
  x=971-122*v;y=391+31*v
  gap=267*(1-v)**1.16
  ang=2.8-2*v;rad=48+19*v
 else:
  v=ease(t,135,137.3)
  h=862+168*v
  x=991-26*v;y=386+8*v
  gap=245-130*v
  ang=14-11*v;rad=28+3*v
 deep(c,t,190-182*u)
 wash(c,0x010817,.68 if close else .41)
 k=blend(ICE,GOLD,warm)
 for i in range(7):
  a=(i+t*.37)%7
  circ(c,x,y,(96 if close else 58)*a+rad*1.3,k,.28*(1-a/7),1.2,ADD)
  if i%2==0:arc(c,x,y,(96 if close else 58)*a+rad*1.3,43*t+80*i,17,k,.72,3,ADD)
 glow(c,x,y,900,0x41bbd4,.36)
 if close:
  for j in range(4):
   a=(t-140)*.59-j*.32
   if a>0:
    circ(c,x,y,rad+1169*a,0xffca6d,.96,6,ADD)
    circ(c,x,y,rad+1169*a+16,0xffe9bf,.62,2,ADD)
  glow(c,x,y,1536,GOLD,.24+.66*warm)
 rr=.64+.36*u
 tx,ty=tip(t,0,0,h,ang,rr)
 diver(c,t,x-rad-gap-tx,y-ty,h,ang,rr,.13+.87*warm)
 bell(c,t,x,y,rad,.23+.62*u,.16+.84*warm,.19+.58*warm)
 if t>=140:
  a=t-140
  flash=exp(-2.6*a)
  spark(c,x-rad,y,38+92*flash,GOLD,1,2.6)
  glow(c,x,y,1364,0xff7e27,.69*warm+flash)
  illuminate(c,t,x,y,710,warm)
  wash(c,0xfff6df,.61*flash+ease(t,143.1,144))
 snow(c,t,-.23,.46,.72,k)
def chorus(c,t):
 u=(t-144)/6
 v=ease(u,-.29,1.05)
 f=ease(u,.045,.66)
 d=135-237*v
 city(c,t,d,f)
 x=909+74*v;y=377+42*v;r=444-256*v
 core(c,t,x,y,r,1,1,1,.17-.61*v,[1,1,1,1])
 for i in range(4):
  a=(t-144)*.53-i*.27
  if a>0:circ(c,x,y,84+a*711,GOLD,.76,3.3,ADD)
 glow(c,x,y,r*3.31,0xff9b32,.36)
 glow(c,x,y,1504,0xffb353,.34,.035)
 illuminate(c,t,x,y,611,.73)
 diver(c,t,x-471+165*v,y+43-41*v,202-144*v,10+19*v,.7,.91)
 near(c,t,d,f)
 snow(c,t,-2,1,.87,GOLD)
 wash(c,0xfff6df,1-ease(t,144,144.74))
def transmit(c,t):
 u=(t-150)/7
 v=ease(u,-.17,1.32)
 sky(c,t,26-57*u,11,1+.08*u,0)
 x=874-74*u;y=441;r=394-307*v
 planet(c,x,y,r,-22,t)
 for j in range(4):
  a=(t-150)*.395-.32*j
  if a>=0:
   circ(c,x,y,164+a*819,GOLD,.7,2.8,ADD)
   circ(c,x,y,158+a*819,MILK,.66,1.1,ADD)
 glow(c,x-r*.61,y-r*.42,124+449*v,GOLD,.86)
 spark(c,x-r*.61,y-r*.42,24+6*sin(t*3),MILK,1,2.7)
 illuminate(c,t,x,y,696,.79)
 # second wall of light
 f=ease(u,.31,1)
 glow(c,11+317*f,424,2315,0xff5735,.34+f*.5)
 glow(c,-827+1713*f,418,1426,0xffcb87,f)
 wash(c,0xfff9dc,ease(u,.74,1))
def chamber(c,t):
 for cutoff,draw in ((72,dive),(79.5,arrival),(88.5,wake),(96,gaze),(121.5,homecoming),(130,countdown),(135,lastcall),(144,answer),(150,chorus)):
  if t<cutoff:return draw(c,t)
