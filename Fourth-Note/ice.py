"""Multi-plane glacial landscapes and individual tumbling ice rocks."""
from ink import *
from cosmos import sky,sun,shooting
from craft import ship
@lru_cache(None)
def ridge(i):
 P=[(0x558bb2,0x34507d,0xc3f7ff),(0x2c6990,0x11204a,0x9ff2ff),(0x13466d,0x091530,0x6feaff),(0x0a2341,0x050b1a,0x3894b5),(0x13304b,0x061426,0x5ceaf3)]
 a,b,k=P[i%len(P)]
 rng=random.Random(285+i)
 def draw(c):
  points=[]
  for j in range(33):
   x=j*100
   y=315+46*sin(x*.01)
   y-=rng.random()**2*264
   if j==32:y=points[0][1]
   points.append((x,y))
  for _ in range(5):
   ps=[]
   for (x,y),(u,v) in zip(points,points[1:]):
    ps.extend([(x,y),((x+u)/2,(y+v)/2+rng.uniform(-1,1)*(u-x)*.39)])
   points=ps+[points[-1]]
  pts=points+[(3200,810),(0,810)]
  poly(c,pts,linear(0,100,0,524,[a,b]))
  c.save();c.clipPath(s.Path.Polygon(pts,True))
  for j in range(0,len(points)-8,2):
   x,y=points[j];u,v=points[j+2];h=rng.uniform(38,381);d=h*(.26*sin(.016*x)+.3*rng.random())
   top=points[j:j+3]
   top+=[(u+d+h*.04,v+h),(x+d-h*.042,y+h*.97)]
   if v-y<0:col=k;op=min(.91,abs(y-v)*.067)*rng.random()**.5
   else:col=0x05112c;op=.54*rng.random()
   poly(c,top,linear(x,y,x+d,y+h,[(col,op),(a,.01)]))
   if j%4==0:
    poly(c,[(x,y),(u-20,v+h*.55),(u+19,v+h*.7)],b,.17)
   if (j%6==0 and y<260) or j%17==0:
    poly(c,[(x,y),(u+.13*h,v+.38*h),(x+d,v+h)],k,.13)
  for j in range(1600):
   x=rng.random()*3200;y=rng.random()*515
   ln(c,x,y,x+rng.uniform(-2,9),y+rng.uniform(1,20),rng.choice((a,b,k)),rng.random()*.29,rng.uniform(.5,2.5))
  for j in range(160):
   x=rng.random()*3200;y=rng.random()*365
   poly(c,[(x,y),(x+6,y+31),(x-9,y+56),(x+33,y+113)],k,.32,1)
  c.restore()
  poly(c,points,k,.83,1.8)
  for j in range(10):
   x,y=points[rng.randint(0,1020)];glow(c,x,y,110,k,.28,.56)
 return raster(3200,810,draw,1.15)
def mountains(c,level,dx,dy,h=1,tilt=0):
 c.save();c.translate(0,dy);c.scale(1,h);c.rotate(tilt)
 x=-dx%3200
 blit(c,ridge(level),x-3200,0,3201)
 if x<1850:blit(c,ridge(level),x,0,3201)
 c.restore()
def shard(c,x,y,size,rot,j,far=0):
 if x+size*2<0 or x-size*2>1600 or y+size*2<0 or y-size*2>900:return
 c.save();c.translate(x,y);c.rotate(rot);c.scale(size,size)
 a=0x0a1e39 if not far else 0x335474
 b=0x143655 if not far else 0x5678a0
 k=0x79cedd if not far else 0xacdcff
 pts=[(-1,-.39),(-.31,-.7-.2*sin(j)),(.6,-.47),(.81,.24),(0,.84-.23*cos(j)),(-.52,.66)]
 poly(c,pts,a)
 poly(c,[pts[0],pts[1],pts[2],(-.34,-.19)],k,.78)
 poly(c,[pts[0],(-.34,-.19),pts[-1]],b)
 poly(c,[pts[2],(.01,.02),(-.34,-.19)],k,.49)
 poly(c,[pts[2],pts[3],(.37,.34),(.01,.02)],b,.78)
 if size>14:
  poly(c,[pts[0],pts[1],pts[2]],0xd9fbff,.89,.029)
  poly(c,[(-.34,-.19),(.01,.02),(.31,.47)],k,.35,.015)
  poly(c,[(-.34,-.19),pts[5],(-.17,.34)],k,.24)
 c.restore()
def gravel(c,t,dx,front=False,wind=0):
 rng=random.Random(31 if front else 49)
 for i in range(19 if front else 225):
  size=(17+127*rng.random()**4) if front else (1.2+23*rng.random()**5)
  speed=5+size*.059 if front else .48+size*.132
  x=(rng.random()*2500-dx*speed)%2500-500
  y=(rng.random()*1200+wind*t*speed)%1200-150
  shard(c,x,y,size,74*i+t*143/(size**.65),i,not front)
def snow(c,t,speed=1,vert=1,l=1,k=ICE):
 rng=random.Random(88)
 for i in range(154):
  f=1+(i%6)**2*.21
  x=(rng.uniform(0,1720)+sin(.9*t+.3*i)*f*3-t*speed*f*32)%1720-60
  y=(rng.uniform(0,1020)+cos(.83*t+23*i)*f*3-t*vert*f*15)%1020-60
  a=(.39+.24*sin(i+t*1.6))*l
  if abs(speed)+abs(vert)<3:circ(c,x,y,.45+.29*f,k,a,0,ADD)
  else:ln(c,x,y,x+speed*f*1.28,y+vert*f*.6,k,a,.6+f*.22,ADD)
  if i%21==0:glow(c,x,y,4*f,k,.38*l)
def world(c,t,dx,swell):
 sky(c,t,-40-dx*.01,67,1.1,0)
 # reflected ring high in the sky
 c.save();c.translate(810,210);c.rotate(-14)
 for i in range(4):
  y=-30+i*i*9
  rect(c,-1300,y,2600,6+i*5,0xa1efff,.12)
  for j in range(7):ln(c,-1300,y+j*2.7,1300,y+j*2.7,0xc8feff,.17,.5)
 c.restore()
 rect(c,0,65,1600,835,linear(0,65,0,870,[(0x082952,0),(0x4d8eaf,.72),(0x99ffed,.87),(0x0e4974,1)]))
 sun(c,t,318-dx*.038,251,51+swell*172,1.2)
 glow(c,319-dx*.038,264,621,0xff9341,.39+swell*.44,.61)
 mountains(c,0,dx*.12,293,.74)
 rect(c,0,382,1600,502,linear(0,382,0,868,[(0x429abb,0),(0x68eafb,.51),(0x0c4b69,.71)]))
 mountains(c,1,dx*.31+282,364,.77)
 glow(c,328-dx*.038,445,907,0xf5855a,.54,.21)
 mountains(c,2,dx*.58+494,543,.64)
def surge(c,t,u):
 if u<=0:return
 x=-480+2430*u
 rect(c,-500,0,x+630,900,linear(x-560,0,x+130,0,[0xfffce7,(0xffdcc2,.87),(0xff7035,.33),(0xff572f,0)]),min(u*6,1),mode=ADD)
 glow(c,x,346,1240,0xff5129,.83,1.1)
 for i in range(65):
  y=(i*216.4)%910;w=sin(i*87+t*7)*83
  glow(c,x-212+w,y,300+116*cos(i),0xff924a,.24,.07)
 wash(c,0xfffde8,ease(u,.82,1))
def plains(c,t):
 # two passes over the same stretch
 second=t>=42
 drift=t-42 if second else t-25
 dx=drift*(290 if second else 215)
 if not second and t>=32:dx=1505+590*(1-(1-(t-32)/6.5)**2.8)
 u=ease(t,32,38.5)
 world(c,t,dx,.5+.45*ease(t,42,46) if second else u*.61)
 if not second:
  if t<32:
   x=230+413*ease(t,24,33);y=284+106*ease(t,26,32)+23*sin(t*1.5)
   ship(c,t,x,y,276+68*ease(t,24,32),4+6*sin(t),1.5)
  else:
   x=625+231*ease(t,32,38);y=373+97*u+12*sin(t*2)
   # locator pings rising from below
   for i in range(4):
    v=(drift*.45+i/4)%1
    oval(c,1040-(dx-1505)*.41,690,42+v*435,14+v*204,GOLD,(1-v)**1.6,2.3,ADD)
   glow(c,1040-(dx-1505)*.41,689,430,ICE,.8,.56)
   ship(c,t,x,y,344-201*u,7-20*u+6*sin(t-32),1.5-1.32*u,gear=u)
 else:
  ship(c,t,440+drift*186,424-42*drift+11*sin(6*t),367+drift*55,-4-4*drift,2)
 mountains(c,3,dx*1.6+867,684,.73)
 snow(c,t,11 if second else 7-5*u,.4)
 if not second:
  glow(c,276,249,1080,0xff6643,u*.59)
  glow(c,242,272,1470,0xffb570,u*.74,.06)
 else:surge(c,t,ease(t,42,45.96))
def abyss(c,t):
 u=(t-59)/6
 rect(c,0,0,1600,900,linear(0,0,0,900,[0x63ceeb,0x08567f,0x051936]))
 glow(c,777,0,1270,0xadfdff,.52)
 c.save();c.rotate(-7,800,450)
 for i in range(3):
  d=-(t-59)*(136+i*107)-u*u*435
  c.save();c.translate(1591-i*82,0);c.rotate(90)
  mountains(c,i+1,-d+853*i,768-i*190,-1.22,0)
  c.restore()
  c.save();c.translate(50+i*46,940);c.rotate(-90)
  mountains(c,i+1,d+415*i,736-i*196,-1.16,0)
  c.restore()
  if i==0:glow(c,796,720,705,0x3ee4ff,.41,1.28)
 c.restore()
 snow(c,t,-1,14,1)
 y=28+509*ease(t,58.75,64.5)+191*ease(t,64,65.3)
 x=800-116*sin(u*tau)
 ship(c,t,x,y,302-137*u,67+40*sin(3.5*u),1.64)
 for i in range(8):
  h=(i*413-(t-59)*1243)%1580-390
  shard(c,198+(i%2)*1197,h,104-(i%3)*26,i*276+t*32,i)
 p=ease(t,64.23,65)
 if p>0:
  for i in range(27):
   x=800+cos(i*92)*p*(i+2)*53;y=1010-sin(i*6.424)*p*859
   shard(c,x,y,(8+i%7*5)*p,i*301+t*79,i,1)
  glow(c,808,971,1220*p,0xb5ffff,p)
  wash(c,0xc3faff,p**5)
if __name__=='__main__':
 for t in (29,36.1,44,61.6,63.8):
  test(lambda c:(plains if t<59 else abyss)(c,t),'ice'+str(t)+'.jpg',960)
