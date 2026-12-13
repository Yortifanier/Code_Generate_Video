"""Harbour loop. Unit lengths are metres. All vehicles face local +X."""
from bisect import bisect_right
from functools import partial
from math import sin, cos, atan2, hypot, pi, tau

NAVY=0x102A42
INK=0x081B2B
SHELL=0xFFF0D3
PERL=0xDFE9E6
STEEL=0x547789
BLUE=0x235066
BRONZE=0xBB6B2F
GLASS=0x17435E
RED=0xD43223
RUBY=0x941D25
GOLD=0xFFAC38
ICE=0x6CEAFF
PAPER=0xFFFCD8
WARM=0xFFD375
STOP=0xFF4423

RX,RY=90.,71.
RAIL=2.25
DECK=28.
NSECT=128

def _xy(a,d):
    # Normal offset from an ellipse, so gauge and platform gaps stay constant.
    x,y=sin(a),cos(a)
    g=d/hypot(RY*x,RX*y)
    return x*(RX+RY*g),22-y*(RY+RX*g)

def _distances(d):
    a=[0.]
    p=_xy(0,d)
    for j in range(1,2049):
        q=_xy(tau*j/2048,d)
        a.append(a[-1]+hypot(q[0]-p[0],q[1]-p[1]))
        p=q
    return a

_ARCS=(_distances(RAIL),_distances(-RAIL))

def train(t,i=0,car=0):
    """Lead and trailing car poses. Eastbound lead crosses x=0 at 2 + 22n s."""
    sgn=1-2*i
    arc=_ARCS[i]
    d=(sgn*((t-(2+5*i))*arc[-1]/(22-3*i)-10.25*car))%arc[-1]
    j=min(2047,bisect_right(arc,d)-1)
    a=tau/2048*(j+(d-arc[j])/(arc[j+1]-arc[j]))
    x,y=_xy(a,sgn*RAIL)
    return x,y,DECK+.42,atan2(RY*sin(a),RX*cos(a))+i*pi

def _channel(u,x0,r,y0,y1):
    # A stadium curve with tangential entry into both turning circles.
    h=y1-y0
    s=u%(2*h+tau*r)
    if s<h:return x0+r,y0+s,pi*.5
    s-=h
    if s<pi*r:
        a=s/r
        return x0+r*cos(a),y1+r*sin(a),a+pi*.5
    s-=pi*r
    if s<h:return x0-r,y1-s,pi*1.5
    a=(s-h)/r
    return x0-r*cos(a),y0-r*sin(a),a+pi*1.5

def boat(t,i=0):
    """Transoms at x=-4.75, demi-hulls centred at y=±1.61."""
    x,y,a=_channel((9.4+.5*(i//2))*t+(156,405,241,487)[i],(-14 if i<2 else 14),10.,-243,26.)
    return x,y,.07*sin(2.2*t+1.7*i),a

def taxi(t,i=0):
    x,y,a=_channel((24+2*i)*t+(150,417,303,516)[i],(-5,6,-2,2)[i],
                   (17,16,21,23)[i],-221.,15.)
    return x,y,(42,51,60,70)[i]+1.8*sin(.88*t+1.5*i),a

def _strip(m,a,b,k,mat=0):
    m.face([a[0],a[1],b[1],b[0]],k,mat)

def _sweep(m,sections,colours,closed=False):
    for a,b in zip(sections,sections[1:]):
        for i,(k,mat) in enumerate(colours):
            j=(i+1)%len(a) if closed else i+1
            _strip(m,(a[i],a[j]),(b[i],b[j]),k,mat)

def _beam(m,a,b,w,h,k,mat=0):
    # Beam with vertical sides and a constant plan width, sloping in elevation.
    x,y,z=a
    u,v,q=b
    f=w*.5/hypot(u-x,v-y)
    i,j=(v-y)*f,(x-u)*f
    sections=[[(X+i,Y+j,Z-h/2),(X-i,Y-j,Z-h/2),(X-i,Y-j,Z+h/2),(X+i,Y+j,Z+h/2)]
              for X,Y,Z in [a,b]]
    _sweep(m,sections,[(k,mat)]*4,True)
    for s in sections:m.face(s,k,mat)

def _viaduct(m):
    # Hollow box girder, ceramic fascia, two amber edges and inductive rails.
    left=[(-1.25,25.12),(-3.79,26.02),(-4.47,26.65),(-4.47,27.19),
          (-4.47,27.42),(-4.47,27.91),(-4.35,28.0)]
    profile=left+[(-d,z) for d,z in left[::-1]]
    side=[(STEEL,1),(NAVY,1),(BLUE,1),(WARM,2),(PERL,0),(SHELL,0)]
    palette=side+[(NAVY,0)]+side[::-1]+[(INK,1)]
    angles=[j*tau/NSECT for j in range(NSECT+1)]
    def curve(points):
        return [[(*_xy(a,d),z) for d,z in points] for a in angles]
    _sweep(m,curve(profile),palette,True)
    for d in [-RAIL,RAIL]:
        p=[(d-1.23,28.02),(d-1.13,28.15),(d+1.13,28.15),(d+1.23,28.02)]
        _sweep(m,curve(p),[(STEEL,1),(BLUE,1),(STEEL,1)])
        for side in [-1,1]:
            v=d+side*1.08
            _sweep(m,curve([(v-.056,28.175),(v+.056,28.175)]),[(ICE,2)])
    for j in range(0,NSECT,8):
        a=j*tau/NSECT
        x,y=_xy(a,0)
        if abs(x)<32:continue
        ang=atan2(RY*sin(a),RX*cos(a))
        # Splayed concrete piers open out under the deck. No columns in the channel.
        m.box((x,y,.65),(5.6,5.5,1.9),NAVY,ang,1)
        m.box((x,y,1.68),(4.3,4.4,.18),STEEL,ang)
        m.box((x,y,10.36),(2.03,2.27,17.44),STEEL,ang)
        m.box((x,y,4.4),(2.21,2.47,5.26),BLUE,ang,1)
        m.box((x,y,7.1),(2.22,2.49,.16),GOLD,ang,1)
        m.box((x,y,18.4),(2.38,2.46,1.55),NAVY,ang)
        for sign in [-1,1]:
            foot=(*_xy(a,sign*.54),18.75)
            head=(*_xy(a,sign*3.31),26.28)
            _beam(m,foot,head,1.82,2.73,PERL)
            _beam(m,(x,y,17.9),(*_xy(a+sign*.085,0),25.64),1.3,1.69,STEEL,1)
            x0,y0=_xy(a,sign*1.15)
            m.box((x0,y0,12.61),(.37,.085,10.1),BLUE,ang,1)
            m.box((x0,y0,16.47),(.12,.10,1.38),ICE,ang,2)
        m.box((x,y,25.65),(2.57,6.4,1.4),NAVY,ang,1)

    # Shallow double bow under the long channel span. The navigable opening stays clear.
    for centre in (0.,pi):
        for side in [-1,1]:
            pts=[]
            for j in range(17):
                u=(j-8)/8
                pts.append((*_xy(centre+u*pi/8,1.6*side),24.9-8.9*u*u))
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                _beam(m,a,b,.72,.95,PERL,1)
                if j%2==0:
                    m.rod(a,(a[0],a[1],25.8),.19,STEEL,5,1)

def _station(m,theta,side):
    # Each of the four curved platforms follows the actual radius at that location.
    def p(s,d,z):return (*_xy(theta+s/71,side*d),z)
    def strip(points,colours):
        sections=[[p(i*3.1,d,z) for d,z in points] for i in range(-4,5)]
        _sweep(m,sections,colours)
    strip([(4.2,26.8),(8.32,27.3),(8.32,28.4),(8.32,28.62),(8.32,29.24),
           (4.17,29.24),(4.17,28.1)],
          [(BLUE,1),(NAVY,1),(WARM,2),(SHELL,0),(STEEL,0),(PERL,0)])
    strip([(4.35,29.255),(4.56,29.255)],[(WARM,2)])
    for j in [-1,1]:
        m.face([p(j*12.4,d,z) for d,z in [(4.2,26.8),(8.32,27.3),(8.32,29.24),(4.2,29.24)]],BLUE,1)
    strip([(8.18,29.25),(8.18,31.3),(8.18,31.49),(8.18,32.59)],
          [(GLASS,3),(GOLD,1),(GLASS,3)])
    strip([(8.3,32.53),(8.3,32.94),(6.7,33.75),(4.12,33.99),(4.12,33.73),
           (6.7,33.47),(8.3,32.53)],
          [(RED,0),(SHELL,0),(PERL,1),(WARM,2),(STEEL,1),(NAVY,0)])
    for i in range(-4,5):
        s=3.1*i
        m.rod(p(s,7.87,29.24),p(s,7.87,32.9),.13,NAVY,6,1)
        m.rod(p(s,7.87,31.57),p(s,5.59,33.68),.102,PERL,5,1)
        if i%2==0:m.rod(p(s,7.75,31.54),p(s,7.75,32.32),.085,ICE,5,2)
    for s in (-7.,0.,7.):
        x,y,z=p(s,6.68,29.48)
        a=theta+s/71
        angle=atan2(RY*sin(a),RX*cos(a))
        m.box((x,y,z),(2.09,.71,.43),NAVY,angle)
        m.box((x,y,z+.26),(2.15,.75,.13),SHELL,angle)
        u,v,z=p(s,5.22,32.53)
        m.box((u,v,z),(2.55,.24,.62),INK,angle,1)
        for j in [-1,1]:
            m.rod(p(s+j*.95,5.22,32.79),p(s+j*.95,5.22,33.71),.045,NAVY,4,1)
        m.rod(p(s-.74,5.05,32.54),p(s+.74,5.05,32.54),.069,ICE,4,2)
    x,y,_=p(0,6.57,20.)
    m.box((x,y,14.16),(3.53,2.3,28.1),BLUE,theta,1)
    for j in (-1,1):
        u,v,_=p(1.6*j,7.77,20)
        m.box((u,v,14.1),(.15,.15,26.),GOLD,theta,1)
    x,y,_=p(0,7.75,20)
    m.box((x,y,14.16),(2.74,.17,25.9),GLASS,theta,3)

def static(m):
    _viaduct(m)
    for theta in (pi/2,pi*1.5):
        for side in (-1,1):_station(m,theta,side)

# ----------------------------------------------------------------------------
# Rolling stock. Each mesh is drawn about its own centre and follows the track
# independently, so the eight rigid carriages articulate through every bend.

def _loft(m,rows,profile,colours,front=PERL,rear=NAVY,mirror=1):
    """Sweep a mirrored section through stations (x, half-width, bottom, height)."""
    rings=[]
    for x,w,z,h in rows:
        a=[(mirror*x,y*w,z+t*h) for y,t in profile]
        rings.append(a+[(x,-y,z) for x,y,z in reversed(a)])
    _sweep(m,rings,colours+colours[-1::-1][1:]+[(rear,0)],True)
    m.face(rings[0],rear,1)
    m.face(rings[-1],front,0)

def _car(m,end=0):
    lead=end!=0
    f=end or 1
    half=[(.75,.04),(.92,.12),(1.,.285),(1.,.347),(.992,.379),(.939,.764),
          (.91,.791),(.855,.87),(.69,.963),(.42,1.)]
    colours=[(INK,1),(SHELL,0),(RED,0),(WARM,2),(GLASS,3),(NAVY,1),
             (PERL,0),(SHELL,0),(PERL,1),(PERL,0)]
    rows=[(-4.92,1.54,.015,3.1),(-4.72,1.62,0.,3.19)]
    if lead:
        rows+=[(1.46,1.62,0.,3.19),(2.18,1.57,.015,3.13),
               (3.23,1.43,.04,2.7),(4.47,1.1,.13,1.78),
               (5.13,.68,.33,1.13),(5.34,.37,.53,.67)]
    else:rows+=[(4.72,1.62,0.,3.19),(4.92,1.54,.015,3.1)]
    _loft(m,rows,half,colours,PERL,NAVY,f)
    # Rubber gangways and magnetic shoes.
    for sign in ([-1] if lead else [-1,1]):
        m.box((f*sign*5.06,0,1.51),(.45,2.69,2.73),INK,0,1)
        m.box((f*sign*5.02,0,1.61),(.12,2.84,2.66),STEEL,0,1)
    m.box((-.2*f,0,.055),(8.5,2.2,.21),NAVY,0,1)
    m.box((-1.4*f if lead else 0,0,3.195),(5 if lead else 7.78,1.03,.079),STEEL,0,1)
    for j in [-1,1]:
        m.box((-.79*f if lead else 0,j*.68,3.19),(4.2 if lead else 7.83,.075,.077),GOLD,0,1)
        for k in ([-3.53,-2.26,-.99,.28,1.5] if lead else [-3.53,-2.12,-.71,.71,2.12,3.53]):
            m.face([(f*(k+d),j*y,z) for d,y,z in [(-.061,1.615,1.19),(.061,1.615,1.19),
                    (.061,1.533,2.46),(-.061,1.533,2.46)]],NAVY,1)
        for door in ([-3.98] if lead else [-3.98,3.98]):
            m.face([(f*(door+d),j*y,z) for d,y,z in [(-.49,1.622,.92),(.49,1.622,.92),
                    (.49,1.516,2.63),(-.49,1.516,2.63)]],NIGHT_WINDOW,3)
            m.box((f*door,1.622*j,1.035),(.98,.067,.21),RED,0)
            m.box((f*door,1.621*j,1.565),(.052,.062,1.91),SHELL,0)
            m.box((f*door,1.51*j,2.632),(.92,.067,.09),ICE,0,2)
        for k in (-.5,.04):
            m.face([(f*(k+x),j*y,z) for x,y,z in [(-.17,1.553,.58),(.17,1.553,.58),
                   (.43,1.627,.905),(.09,1.627,.905)]],RED,0)
        m.box((-1.18*f,j*1.21,.21),(6.66,.101,.1),ICE,0,2)
    if lead:
        # Swept windscreen across the tapered front and a contrasting rain gutter.
        ribs=[(2.05,1.04,3.18),(2.58,1.038,3.026),(3.23,.947,2.77),(4.14,.72,2.16)]
        for j in (-1,1):
            def windshield(row):
                x,w,z=row
                return [(f*x,0,z+.012),(f*x,j*w*.63,z+.009),(f*x,j*w,z-.104)]
            _sweep(m,[windshield(r) for r in ribs],[(NIGHT_WINDOW,3),(GLASS,3)])
            m.rod((f*3.49,j*1.285,1.11),(f*4.68,j*.929,1.01),.089,
                  PAPER if f==1 else STOP,6,2)
            m.rod((f*4.68,j*.929,1.01),(f*5.32,j*.318,.92),.071,
                  PAPER if f==1 else STOP,6,2)
            m.rod((f*4.31,.92*j,.57),(f*5.35,.24*j,.74),.082,RUBY,5,1)
        m.box((5.335*f,0,.88),(.064,.51,.177),GOLD,0,1)

NIGHT_WINDOW=0x08273A
_HEAD=partial(_car,end=1)
_TAIL=partial(_car,end=-1)

def _visor(m,rows,top,shoulder,drop):
    # Wrap the windscreen round the roof's forward slope and down to the windows.
    for sign in (-1,1):
        rings=[]
        for x,w,z,h in rows:
            rings.append([(x,.022*sign,z+h+.02),(x,w*top*sign,z+h+.022),
                          (x,(w*shoulder+.02)*sign,z+h*drop+.012)])
        _sweep(m,rings,[(NIGHT_WINDOW,3),(GLASS,3)])
        m.rod(rings[-1][0],rings[-1][1],.024,GOLD,4,1)

def _ferry(m):
    # Separated knife bows. Their transom centrelines also seed the shader wakes.
    for side in (-1,1):
        pts=[]
        for x,w,b,h in [(-4.75,.41,-.39,.55),(-4.34,.58,-.51,.62),
                        (2.64,.59,-.53,.66),(4.51,.32,-.21,.94),(5.56,.034,.34,1.1)]:
            pts.append([(x,side*1.61+w*y,z) for y,z in
                         [(-.5,b),(-1,.18),(-1,h-.16),(-.94,h),(.94,h),(1,h-.16),(1,.18),(.5,b)]])
        _sweep(m,pts,[(BLUE,1),(RED,1),(SHELL,0),(PERL,0),(SHELL,0),(RED,1),(BLUE,1),(INK,1)],True)
        m.face(pts[0],NAVY,1)
        m.face(pts[-1],PERL,0)
        m.rod((-3.95,2.21*side,.355),(2.69,2.21*side,.39),.037,ICE,5,2)
        m.box((-4.78,1.61*side,.31),(.075,.5,.152),STOP,0,2)
        for x in (-3.93,3.21):
            m.rod((x,side*1.58,.55),(x,side*1.48,.97),.16,STEEL,6,1)
    m.box((-.42,0,.74),(8.12,3.65,.32),PERL,0)
    _loft(m,[(-3.71,1.42,.88,1.35),(-2.83,1.76,.88,1.55),
             (1.23,1.72,.88,1.55),(3.13,1.24,.88,.69),(3.52,1.04,.88,.39)],
          [(.92,0),(1.,.13),(.98,.26),(.86,.81),(.81,.9),(.72,1.)],
          [(SHELL,0),(GOLD,1),(GLASS,3),(INK,1),(PERL,0),(PERL,0)])
    _visor(m,[(1.46,1.662,.88,1.445),(2.98,1.278,.88,.758)],.72,.81,.9)
    m.box((-.79,0,2.468),(4.44,2.55,.133),SHELL)
    m.box((-.79,0,2.553),(3.82,1.92,.062),BLUE,1)
    for i in (-2,-1,0,1,2):m.box((-.79+i*.77,0,2.59),(.036,1.91,.02),STEEL,0,1)
    for j in [-1,1]:
        m.box((-.89,j*1.336,2.461),(4.34,.15,.1),WARM,0,2)
        m.rod((3.04,j*1.18,.95),(3.91,j*1.56,.89),.084,PAPER,6,2)
        for x in (-2.43,-1.4,-.37,.66):
            m.rod((x,1.71*j,1.19),(x-.16,1.51*j,2.13),.059,NAVY,5,1)
    m.rod((-.68,0,2.55),(-.88,0,3.03),.092,STEEL,6,1)
    m.box((-.89,0,3.03),(.27,.69,.133),ICE,0,2)

def _taxi(m):
    _loft(m,[(-2.84,.37,.28,.49),(-2.16,.91,.01,1.16),(-.87,1.09,0,1.6),
             (.68,1.04,.04,1.52),(1.93,.85,.14,.89),(2.78,.42,.34,.45)],
          [(.63,0),(.98,.19),(1,.36),(.99,.45),(.78,.88),(.59,1.)],
          [(NAVY,1),(RED,0),(GOLD,1),(GLASS,3),(SHELL,0),(SHELL,0)],SHELL)
    _visor(m,[(.814,1.02,.052,1.452),(1.93,.85,.14,.89),(2.25,.688,.216,.726)],.59,.78,.88)
    for j in [-1,1]:
        m.face([(-1.79,j*.98,.46),(-2.44,j*2.03,.72),(-1.43,j*2.04,.76),(.44,j*.91,.48)],PERL,1)
        m.rod((-1.83,j*1.78,.66),(.9,j*1.33,.41),.21,STEEL,6,1)
        for x,y,z in [(-1.78,j*1.84,.72),(1.06,j*1.38,.4)]:
            m.rod((x,y,z-.2),(x,y,z+.16),.473,NAVY,8,1)
            m.rod((x,y,z+.132),(x,y,z+.253),.434,PERL,8,1)
            m.rod((x,y,z-.27),(x,y,z-.215),.338,ICE,8,2)
            m.rod((x,y,z+.25),(x,y,z+.26),.321,BLUE,8,1)
            m.box((x,y+j*.44,z+.035),(.24,.106,.13),STOP if x<0 else ICE,0,2)
        m.rod((2.07,j*.814,.64),(2.71,j*.43,.59),.084,PAPER,5,2)
        m.box((-2.49,j*.54,.6),(.16,.44,.16),STOP,0,2)
        m.rod((-.63,j*1.09,.59),(-.84,j*.81,1.43),.066,PERL,6,1)
    m.box((-.32,0,1.622),(.91,.42,.135),GOLD,0,2)

def moving():
    """Five reusable meshes drive sixteen independent rigid-body poses."""
    stock=[(fn,partial(train,i=i,car=k))
           for i in range(2) for k,fn in enumerate((_HEAD,_car,_car,_TAIL))]
    return stock+[(_ferry,partial(boat,i=i)) for i in range(4)]+[
           (_taxi,partial(taxi,i=i)) for i in range(4)]
