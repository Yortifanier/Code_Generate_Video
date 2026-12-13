"""The cabin's shortwave set. All signal lights are timed to the score."""
from ink import *
from cosmos import sky
def tick(c,x,y,r1,r2,a,k,alpha=.75,d=1.6):
 u,v=sin(radians(a)),-cos(radians(a));ln(c,x+u*r1,y+v*r1,x+u*r2,y+v*r2,k,alpha,d)
def console(c):
 rng=random.Random(20)
 # edges of instrument case
 rect(c,0,4,1860,890,0x080e17,1,78)
 rect(c,4,4,1852,840,linear(60,100,1850,980,[0x996341,0x493d35,0x252732,0x73868d]),1,71,9)
 rect(c,15,16,1830,824,linear(160,10,310,750,[0x414651,0x282c36,0x131b28]),1,58)
 for i in range(27000):
  x=rng.uniform(40,1800);y=rng.uniform(30,815)
  ln(c,x,y,x+rng.uniform(0,7),y+rng.uniform(-1,1),rng.choice([0xe5d0a8,0x070715]),rng.random()*.11,.81)
 for x in [53,525,1800,1545]:
  for y in [58,792]:
   for r,k in [(16,0x0c101a),(12,0x635044),(10,0x8e7960)]:circ(c,x,y,r,k)
   a=x*1.34+y;ln(c,*xy(x,y,9,a),*xy(x,y,9,a+pi),INK,.95,4)
 for x in (555,1515):
  ln(c,x,25,x,824,0x9fb0a6,.35,2);ln(c,x+4,25,x+4,824,INK,.62,5)
 for x in [673,702,731,760,789,818,847,876,905]:
  rect(c,x,731,14,62,INK,1,8);rect(c,x,731,14,62,MILK,.18,8,1)
 for i in range(14):rect(c,1155+i*19,83,10,21,MILK,.65 if i<12 else .25,1)
 label(c,'L S N   /   0 4',708,104,23,0xe5c192,.9,'bold')
 label(c,'深 空 拾 音 器',1000,105,24,0xe4d8ba,.84,'sans')
 for x,y,w,h in [(608,148,854,510),(80,150,415,270),(1567,118,214,393)]:
  rect(c,x,y,w,h,0x778485,.44,45,5)
  rect(c,x,y,w,h,0x070e17,1,45)
  rect(c,x+11,y+10,w-22,h-20,0x141a23,1,38,5)
  rect(c,x+23,y+22,w-46,h-44,0x7c7767,.72,35,4)
 rect(c,635,175,800,456,rad(970,318,496,[0x1a4946,0x0d2a33,0x091423]),1,31)
 for i in range(18):
  x=682+41.5*i
  ln(c,x,241,x,486,ICE,.12,1)
  ln(c,x,241,x,241+(10 if i%3==0 else 4),ICE,.66,1.5)
 for i in range(7):ln(c,669,241+i*40,1401,241+i*40,ICE,.13)
 for i in range(35):ln(c,682+i*20.75,361-4,682+i*20.75,361+4,ICE,.46)
 for i in range(4):
  x=779+i*171
  circ(c,x,551,29,0x02121a)
  circ(c,x,551,25,0x487377,.6,1.8)
  circ(c,x,551,17,0x243a40)
  if i:ln(c,x-135,551,x-36,551,0xc4e9cb,.32,1.5)
  label(c,'0'+str(i+1),x,605,16,ICE,.49)
 label(c,'CH  17',684,221,19,ICE,.88,'bold',2,0)
 label(c,'104.7  MHz',1381,221,18,ICE,.9,'mono',2,1)
 # glass reflection
 for i in range(166):ln(c,653,184+2.65*i,1415,184+2.65*i,INK,.22,1)
 poly(c,[(665,178),(1005,178),(707,628),(656,628),(636,596),(636,210)],0xa7fff5,.041)
 poly(c,[(1105,178),(1152,178),(852,628),(803,628)],0xa7fff5,.031)
 rect(c,110,180,355,210,rad(282,273,219,[0xffd995,0xd38b55,0x562e22]),1,25)
 for i in range(41):
  tick(c,288,409,182-(i%5==0)*14,195,(i-20)*2.62,0x5d3127 if i<32 else 0xca3b25,.87,2)
 arc(c,288,409,177,212,116,0x44302a,1,2)
 label(c,'VU',288,307,26,0x864227,.8,'bold',4)
 for j in range(2):
  x=191+j*208;y=608
  for i in range(43):tick(c,x,y,91,99+(i%7==0)*9,(i-21)*7.1,0xffdea9,.7,3)
  for r,k in [(86,0x070c15),(78,0x6c6460),(70,INK),(54,0x484652),(43,0x202630)]:circ(c,x,y,r,k)
  tick(c,x,y,44,76,35-111*j,MILK,.95,7)
 for i in range(16):
  rect(c,1614,163+i*19,110,13,0x233135,1,2)
 rect(c,1568,602,198,98,INK,1,14);rect(c,1587,607,152,89,0xa04222,1,12)
 label(c,'REC',1663,660,28,MILK,.75,'bold',6)
 label(c,'接 收',1414,769,21,MILK,.72,'sans')
 for i in range(3):
  x=1080+i*106
  circ(c,x,755,34,INK);circ(c,x,755,27,0x806447)
  rect(c,x-10,697+i%2*53,20,67,0xb49e77,1,6)
  rect(c,x-8,698+i%2*53,8,67,0xffefd5,.66,3)
@lru_cache(None)
def set_image():return raster(1860,900,console,1.3)
def radio(c,t):
 sky(c,t,-48*t+180,0,1.18)
 wash(c,0x061320,.41)
 u=ease(t,0,9)
 c.save();c.translate(810-mix(0,-60,u),421+36*u);c.rotate(-5.8+4*u);c.scale(1.54-.58*u,1.54-.58*u);c.translate(-1035,-384)
 blit(c,set_image(),0,0,1860)
 dx=sum(max(0,min(1,(t-q)*25))*exp(-max(t-q,0)*3.7) for q in (1,2,3.5))
 tick(c,288,409,22,182,-36+dx*75+sin(t*5)*4,0x5b1810,.96,4)
 circ(c,288,382,16,0x775039);circ(c,288,382,9,INK)
 for i,q in enumerate((1,2,3.5)):
  if t>q:
   x=779+i*171
   glow(c,x,551,112,GOLD,.54+exp((q-t)*4))
   circ(c,x,551,17,0xffd078,.92)
   circ(c,x,551,12,MILK,.87)
   glow(c,x,551,178,GOLD,.64,.05)
 pts=[]
 for i in range(717):
  x=676+i
  wave=sin(.41*i+33*t)*sin(.21*i+17*t)*2.1+sin(.034*i+5*t)*1.55
  for j,q in enumerate((1,2,3.5)):
   b=t-q
   if b>=0:
    p=(i-102-171*j)
    a=exp(-abs(p)/43)
    wave+=a*(50+93*exp(-b*2.8))*(sin(p*(.24,.36,.269)[j]+sin(t*5))+.41*sin(.125*p+t*6))*sat(b*42)
  pts.append((x,361+wave))
 for d,a in [(18,.05),(9,.12),(4,.45),(1.65,1)]:poly(c,pts,0x57ffcd,a,d,ADD)
 for i in range(15):
  if i/16<.3+dx*.83+sin(t*8)*.095:
   rect(c,1614,448-i*19,110,12,GOLD if i>10 else ICE,.91,2)
 circ(c,1599,640,5,coral)
 glow(c,1599,640,58,coral,.77)
 glow(c,120,219,670,0xff8f33,.2)
 c.restore()
 wash(c,0x020811,1-ease(t,.05,1.35))
if __name__=='__main__':test(lambda c:radio(c,4.3),'radio.jpg',1280)
