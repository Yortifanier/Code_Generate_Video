from geometry import *
import transit,districts,landmarks
sun=(.56,.84,.44);span=209.;historic=False
def fixed():
 m=Mesh();districts.city(m);transit.static(m);districts.extra(m)
 if hasattr(landmarks,'build'):landmarks.build(m)
 else:landmarks._tower(m)
 return m.arrays()
def moving():return transit.moving()+districts.windfarm()
def wakes(t):
 return [(x,y,cos(a),sin(a)) for x,y,z,a in (transit.boat(t,i) for i in range(4))]
def exposure(night):return 1.12+night*.18
def sat(u):return min(1.,max(0.,u))
def ease(u):
 u=sat(u);return u*u*(3-2*u)
def tween(a,b,u):return np.asarray(a)*(1-u)+np.asarray(b)*u
cuts=[0,10,20,27,34,41,48,56,63,68,74,82,88,95,101,112,122,128,135,141,148,155,165,180]
def camera(t):
 k=next((j for j,end in enumerate(cuts[1:]) if t<end),len(cuts)-2)
 v=(t-cuts[k])/(cuts[k+1]-cuts[k]);u=.64*v+.36*ease(v)
 mix=lambda a,b:tween(a,b,u)
 def track(p,b,h):
  x,y,z,a=p
  return np.array((x,y,z))+rot(a)@np.array(b),np.array((x,y,z))+rot(a)@np.array(h)
 f=44;stop=.48;focus=None
 if k==0:
  e=mix((-19,-340,3.1),(10,-255,10.7));a=mix((-236,-111,30),(-80,-136,41));f=43
 elif k==1:
  e=mix((16,-273,24),(-22,-174,83));a=mix((0,36,56),(3,68,41));f=47
 elif k==2:
  e=mix((-26,-87,41),(20,-78,25))
  x,y,z,r=transit.train(t)
  a=mix((-43,-40,30),(51,-36,29));a[0]+=.3*(x-a[0]);f=38;stop=.88
 elif k==3:
  e,a=track(transit.train(t),mix((-16,13,8),(-20,22,18)),(-3,0,1.1));f=48
 elif k==4:
  e=mix((46,38,125),(-47,42,132));a=mix((65,20,28),(-50,20,27));f=65
 elif k==5:
  e=mix((-13,-70,26.5),(-4,-71,34.5));a=mix((9,-42,30),(5,-41,27));f=38;stop=1.23
 elif k==6:
  e,a=track(transit.boat(t,0),mix((-18,8,5.6),(-13,-4,2.7)),(1,0,1.85));f=43;stop=1.05
 elif k==7:
  e,a=track(transit.boat(t,0),mix((12,-6,3.6),(10,-11,5)),(0,0,1.42));f=36;stop=1.2
 elif k==8:
  e=mix((15,-61,56),(12,-88,31));a=mix((-10,-80,1),(-14,-68,1));f=54
 elif k==9:
  e,a=track(transit.taxi(t),mix((-11,4,3.8),(-17,9,8)),(3,0,.42));f=51;stop=.72
 elif k==10:
  e=mix((-17,-142,18),(-28,-75,33));a=mix((-57,-107,17),(-62,-88,22));f=41
 elif k==11:
  e=mix((-42,-106,34),(-44,-83,32));a=mix((-60,-95,23),(-57,-93,24));f=42;stop=1.34
 elif k==12:
  e=mix((-23,-22,37),(31,-16,89));a=mix((0,76,51),(0,76,111));f=58
 elif k==13:
  r=-2.47+u*1.91
  e=(58*cos(r),76+58*sin(r),114+39*u);a=(0,76,119+9*u);f=47;stop=.84
 elif k==14:
  e=mix((-54,-193,85),(-13,-139,113));a=mix((41,35,70),(9,59,70));f=47
 elif k==15:
  e=mix((23,-104,18),(-11,-118,6));a=mix((-10,25,35),(-1,20,25));f=57
 elif k==16:
  e,a=track(transit.taxi(t,2),mix((-15,3,4),(-18,1,9)),(0,0,1));f=42
 elif k==17:
  e,a=track(transit.train(t),mix((-16,13,11),(-13,12,4)),(-4,0,1));f=46
 elif k==18:
  e=mix((24,-81,7),(-16,-61,15));a=mix((7,-44,29),(11,-40,30));f=49
 elif k==19:
  e,a=track(transit.boat(t,2),mix((14,8,4),(-6,17,5)),(0,0,1.8));f=43
 elif k==20:
  e=mix((142,-67,141),(74,-128,165));a=mix((0,42,60),(2,51,44));f=49
 elif k==21:
  r=-.85+1.64*u;e=(49*cos(r),76+49*sin(r),138+28*u);a=(0,76,132);f=51
 else:
  e=mix((-13,-153,72),(-103,-385,201));a=mix((0,73,72),(0,34,35));f=45
 night=ease((t-84)/37)
 return e,a,f,np.linalg.norm(np.subtract(e,a)) if focus is None else focus,stop,night,min(ease(t/1.6),ease((180-t)/3.6)),k
