"""Harbour landmarks. Distances in metres, Z up.

The crown's three continuous vanes share one angular datum with the pilasters
at the waterline. Station values are height, glass radius and spline offset.
The dish fields use a separate, inclined coordinate frame per collector.
"""
from math import cos, sin, pi, tau, sqrt, radians

NAVY=0x102939
SEA=0x195464
BLUE=0x2D7480
DEEP=0x0B3444
STEEL=0x466571
JADE=0x3C868B
PEARL=0xECE2C7
CHALK=0xB4CDC5
BRASS=0xCF8D43
BRONZE=0x8B5732
GOLD=0xFFBD59
ICE=0x87EDFF
WHITE=0xFFF4BF

def _plus(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def _mul(a,s): return (a[0]*s,a[1]*s,a[2]*s)
def _cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _norm(a): return _mul(a,1/sqrt(sum(i*i for i in a)))

def _interpolate(z,rows):
    for (z0,*p),(z1,*q) in zip(rows,rows[1:]):
        if z<=z1:
            t=max(0,(z-z0)/(z1-z0))
            return tuple(a+t*(b-a) for a,b in zip(p,q))
    return rows[-1][1:]

def _skin(m,slices,finishes,closed=True):
    """Ruled faces between corresponding cross-section edges."""
    for a,b in zip(slices,slices[1:]):
        for j in range(len(a)-int(not closed)):
            k=(j+1)%len(a)
            color,mat=finishes[j%len(finishes)]
            m.face([a[j],a[k],b[k],b[j]],color,mat=mat)

def _point(r,a,z): return (r*cos(a),76+r*sin(a),z)

def _lathe(m,profile,n=24,start=0):
    # profile entries (height,radius,finish of following band,material)
    for i in range(n):
        a=start+tau*i/n
        b=start+tau*(i+1)/n
        for (z,r,col,mat),(zz,rr,*_) in zip(profile,profile[1:]):
            p0,p1=_point(r,a,z),_point(r,b,z)
            p2,p3=_point(rr,b,zz),_point(rr,a,zz)
            if r<.001: m.face([p0,p2,p3],col,mat=mat)
            elif rr<.001: m.face([p0,p1,p2],col,mat=mat)
            else:
                uv=None
                if mat==4:
                    t=tau*(r+rr)*.5/n
                    uv=[(i*t,z),((i+1)*t,z),((i+1)*t,zz),(i*t,zz)]
                m.face([p0,p1,p2,p3],col,mat=mat,uv=uv)

def _beam(m,a,b,r,col,mat=1):
    """Square-section spar. Sockets at either end obscure end caps."""
    tangent=_norm(_plus(b,_mul(a,-1)))
    ref=(0,0,1) if abs(tangent[2])<.95 else (1,0,0)
    ux=_mul(_norm(_cross(tangent,ref)),r)
    uy=_cross(tangent,ux)
    frame=[_plus(_mul(ux,i),_mul(uy,j)) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
    _skin(m,[[_plus(base,o) for o in frame] for base in (a,b)],[(col,mat)])

def _garden(m,r,z,number,h,offset=0):
    # Short cypress trees above an unbroken belt of verdure.
    _lathe(m,[(z-.09,r+.46,0x184A42,0),(z+.58,r+.36,0x598957,0),
              (z+.62,r-.44,0x174542,0)],24)
    for j in range(number):
        a=tau*j/number+offset
        x,y,_=_point(r+.17*cos(j*23),a,z)
        k=h*(.74+.26*sin(13.71*j+.4))
        radius=.28*k
        crown=(x+radius*.15,y,z+k+.87)
        for i in range(5):
            t=i*tau/5+a
            t1=t+tau/5
            p=(x+radius*cos(t),y+radius*sin(t),z+k*.34+.36)
            q=(x+radius*cos(t1),y+radius*sin(t1),z+k*.34+.36)
            m.face([p,q,crown],(0x479260,0x357A51,0x77A952,0x228169)[j%4])
            m.face([(x,y,z+.34),q,p],0x205449)
        if j%3==0:
            m.box((x,y,z+.97),(.12,.12,1.75),BRONZE,angle=a,mat=1)
            m.box((x,y,z+1.87),(.22,.22,.35),GOLD,angle=a,mat=2)

def _tower(m):
    # A breakwater, stepped plinth, entry glazing and three bright portals.
    _lathe(m,[(-2,10.95,STEEL,1),(1.48,10.95,BRONZE,1),(1.78,10.95,PEARL,0),
              (2.8,10.8,ICE,2),(2.98,10.8,STEEL,1),(3.42,10.6,CHALK,0),
              (3.42,0,CHALK,0)])
    for j in range(3):
        a=-pi/2+j*tau/3+.59
        m.box(_point(8.2,a,5.15),(2.65,3.78,3.44),DEEP,angle=a,mat=3)
        for k in (-1,1):
            m.box(_point(9.53,a+k*.183,5.13),(.29,.20,3.46),GOLD,angle=a,mat=2)
        m.box(_point(9.01,a,6.91),(2.33,4.43,.28),PEARL,angle=a,mat=0)
    # A three-lobed glass shaft, with helical fillets between window columns.
    stations=[(3.38,8.07),(7.1,8.04),(11,7.35),(18,6.52),(24,6.04),(31,5.28),
              (38,4.65),(45,4.32),(52,4.04),(59,4.39),(66,4.97),(73,5.46),
              (80,5.59),(87,5.41),(94,5.13),(101,5.8),(108,6.4),(115,5.75),
              (121,4.49),(127,3.19),(130,2.81)]
    def az(z): return radians(-117+1.35*z+6*sin(.052*z))
    def radius(z): return _interpolate(z,stations)[0]
    def fac(z,i,depth=0):
        a=tau*i/24
        return _point(radius(z)*(1+.079*cos(3*a))+depth,az(z)+a,z)
    for q,((z,r),(zz,rr)) in enumerate(zip(stations,stations[1:])):
        for i in range(24):
            u=i%8
            col=(DEEP,SEA,BLUE,SEA,DEEP,SEA,BLUE,DEEP)[u]
            pts=[fac(z,i),fac(z,i+1),fac(zz,i+1),fac(zz,i)]
            w=1.58
            m.face(pts,col,mat=4,uv=[(i*w,z),((i+1)*w,z),((i+1)*w,zz),(i*w,zz)])
            if u in (1,3,6):
                m.face([fac(z,i,.05),fac(z,i+.13,.05),fac(zz,i+.13,.05),fac(zz,i,.05)],
                       BRASS if u==6 else CHALK,mat=1)
            if q%2==0:
                m.face([fac(z,i,.08),fac(z,i+1,.08),fac(z+.28,i+1,.08),fac(z+.28,i,.08)],
                       GOLD if q in (4,12) and i%8 not in (3,4) else STEEL,
                       mat=2 if q in (4,12) and i%8 not in (3,4) else 1)
    _lathe(m,[(3.38,9.1,SEA,3),(7.06,8.6,NAVY,1),(7.33,10.3,BRASS,1),
              (7.75,10.2,PEARL,0),(8.12,7.04,NAVY,1)])
    # Main exoskeleton. Depth, half width and radius vary independently.
    spines=[(3.4,9.8,1.3,1.37),(7.8,10.08,1.53,1.62),(14,9.63,1.60,1.44),
            (22,9.01,1.63,1.32),(30,8.51,1.7,1.27),(37,8.46,1.8,1.31),
            (44,8.82,2.0,1.48),(51,9.58,2.19,1.69),(58,10.27,2.12,1.58),
            (65,10.52,2.36,1.41),(72,10.61,2.42,1.48),(79,10.64,2.4,1.66),
            (86,11.29,2.5,1.57),(92,12.17,2.67,1.72),(98,13.4,2.76,1.87),
            (104,15.22,2.67,2.1),(110,15.94,2.87,1.97),(116,14.08,2.57,1.75),
            (121,11.48,2.24,1.79),(126,9.76,1.94,1.6),(131,9.05,1.80,1.48),
            (136,8.58,1.67,1.32),(141,7.7,1.65,1.12),(146,6.21,1.45,.88),
            (150,4.33,1.36,.68),(154,2.42,1.21,.57),(157,1.1,.73,.32)]
    for j in range(3):
        def rib(z,depth=0,width=0):
            r,d,w=_interpolate(z,spines)
            a=az(z)+j*tau/3
            return ((r-depth*d)*cos(a)-w*width*sin(a),76+(r-depth*d)*sin(a)+w*width*cos(a),z)
        profile=[(1,-.84),(.47,-1),(.07,-.68),(0,-.28),(0,.46),(.19,.81),(.75,1),(1,.56)]
        ribbon=[[rib(z,d,w) for d,w in profile] for z,*_ in spines]
        _skin(m,ribbon,[(STEEL,1),(BRASS,1),(PEARL,0),(PEARL,0),(CHALK,1),(JADE,3),(STEEL,1),(NAVY,1)])
        _skin(m,[[rib(z,-.022,-.16),rib(z,-.022,.015)] for z,*_ in spines],[(GOLD,2)],False)
        _skin(m,[[rib(z,.128,.49),rib(z,.167,.69)] for z,*_ in spines],[(BLUE,3)],False)
        # Counter-winding suspension members link the free vanes to the core.
        for h in (9,25,40,57,72,87):
            root=fac(h,8*j+2,.04)
            _beam(m,root,rib(h+10,.8,-.72),.23,CHALK)
            _beam(m,root,rib(h+12,.9,.39),.1,BRASS)
            _beam(m,root,rib(h+3,.7,.01),.27,STEEL)
        for z in (17,33,48,63,78,93,121,132,142):
            for k in range(3):
                _beam(m,rib(z+.46*k,-.012,.1),rib(z+.46*k,-.012,.45),.078,
                      ICE if k==1 else BRONZE,2 if k==1 else 1)
        # Curving narrow outer cable and lighted attachment shoes.
        chain=[rib(z,-.37,1.56) for z,*_ in spines if 38<z<149]
        for a,b in zip(chain,chain[1:]): _beam(m,a,b,.104,BRASS)
        for z,*_ in spines[6:24:3]:
            _beam(m,rib(z,.12,.56),rib(z,-.37,1.56),.14,CHALK)
    # Lower arboretum, then a smaller intermediate gallery.
    _lathe(m,[(47.6,4.45,NAVY,1),(50.5,9.98,BRASS,1),(51.18,11.54,PEARL,0),
              (51.83,11.54,GOLD,2),(52.08,11.54,CHALK,0),(52.21,4.06,CHALK,0)])
    _garden(m,10.33,52.2,26,2.86,.064)
    _lathe(m,[(73.5,5.4,STEEL,1),(74.8,8.52,CHALK,0),(75.53,8.52,ICE,2),
              (75.76,8.52,BRASS,1),(75.84,5.22,NAVY,1)])
    # Upper observatory: layered soffit, panoramic glazing and a sky forest.
    _lathe(m,[(94.43,5.09,NAVY,1),(98.84,10.5,BLUE,3),(101.98,15.23,BRASS,1),
              (102.22,15.68,STEEL,1),(102.82,17.83,PEARL,0),(103.66,18.12,GOLD,2),
              (103.97,18.09,BRONZE,1),(104.14,16.99,CHALK,0),(104.14,6.04,STEEL,1)],36)
    _lathe(m,[(104.1,13.8,SEA,4),(108.82,14.42,DEEP,1),(109.24,14.52,BRASS,1),
              (109.43,14.53,BLUE,3),(113.67,13.72,NAVY,1),(114.22,16.22,PEARL,0),
              (115,16.02,ICE,2),(115.24,15.78,CHALK,0),(115.38,5.23,STEEL,1)],36)
    for i in range(36):
        a=tau*i/36
        _beam(m,_point(13.88,a,104.1),_point(14.51,a,109.3),.085,PEARL)
        _beam(m,_point(14.51,a,109.3),_point(13.84,a,113.77),.085,BRASS)
        if i%2==0:
            _beam(m,_point(5.1,a,94.25),_point(17.63,a,102.8),.16,CHALK)
        if i%3==0:
            _beam(m,_point(7.4,a,115.6),_point(10.54,a,117.23),.55,STEEL)
            _beam(m,_point(10.54,a,117.86),_point(8.8,a,116.97),.095,ICE,2)
    _lathe(m,[(104.13,17.55,JADE,3),(105.38,17.59,BRASS,1),(105.53,17.59,BRASS,1)],36)
    _garden(m,14.59,115.35,34,3.66,.025)
    _lathe(m,[(115.29,9.02,SEA,3),(118.34,8.44,CHALK,0),(118.88,9.88,BRASS,1),
              (119.33,9.64,GOLD,2),(119.51,9.44,PEARL,0),(120.1,4.05,STEEL,1)])
    # A large tilted suspended orbital gallery. Its high side faces north.
    def halo(a,k=0,h=0):
        return _point(21.36+k,a,110.25+5.65*sin(a+.48)+h)
    hoops=[]
    for i in range(73):
        a=i*tau/72
        hoops.append([halo(a,k,h) for k,h in ((-.78,-.31),(.32,-.31),(.55,-.1),(.55,.05),
                                                  (.35,.34),(-.73,.34))])
    _skin(m,hoops,[(NAVY,1),(BRASS,1),(GOLD,2),(PEARL,0),(CHALK,0),(STEEL,1)])
    for i in range(9):
        a=i*tau/9
        z=halo(a)[2]
        _beam(m,_point(14.44,a-.16,109.27),halo(a),.18,CHALK)
        _beam(m,_point(14.34,a+.14,109.29),halo(a),.096,BRASS)
        if i%3==0:
            m.box(halo(a,0,.48),(1.95,4.18,.58),NAVY,angle=a,mat=1)
            m.box(halo(a,.32,.96),(1.64,3.4,.46),JADE,angle=a,mat=3)
            m.box(halo(a,0,1.29),(1.84,3.65,.28),PEARL,angle=a)
            m.box(halo(a,1.00,.54),(.16,1.77,.26),ICE,angle=a,mat=2)
        else:
            m.box(halo(a,0,.23),(1.42,1.51,.63),BRASS,angle=a,mat=1)
    # Luminous spindle inside the open crown, and the elevator pilot cables.
    _lathe(m,[(124,3.3,NAVY,1),(126.82,5.31,PEARL,1),(127.54,5.15,GOLD,2),
              (127.89,4.78,BRASS,1),(130.62,2.86,STEEL,1),(133.1,1.14,ICE,2),
              (136,1.19,SEA,3),(139.25,3.32,ICE,2),(141.57,3.32,JADE,3),
              (145.3,1.43,PEARL,1),(148,.96,GOLD,2),(154.76,.62,STEEL,1),
              (157.66,1.22,BRASS,1),(158.4,.76,ICE,2),(164.13,.19,WHITE,2),
              (165,0,WHITE,2)],18)
    for j in range(6):
        a=tau*j/6+.27
        _beam(m,_point(4.01,a,128.26),_point(1.3,a,155.8),.073,BRASS)
        _beam(m,_point(2.88,a,153.03),_point(.3,a,162.21),.079,CHALK)
        _beam(m,_point(1.07,a,133),_point(3.4,a,139.47),.088,GOLD,2)
        _beam(m,_point(3.4,a,141.36),_point(1.02,a,147.74),.088,GOLD,2)
    _lathe(m,[(139.96,3.29,BRASS,1),(140.01,5.88,WHITE,2),(140.51,5.88,BRASS,1),
              (140.58,3.31,WHITE,2)],24)

def _collector(m,x,y,h,r,n,petals,phase):
    """The focal point stays in the local dish frame as the aperture tilts."""
    n=_norm(n)
    u=_norm(_cross((0,0,1),n))
    v=_cross(n,u)
    def p(d,a,z):
        return _plus((x,y,h),_plus(_mul(n,r*z),_plus(_mul(u,r*d*cos(a)),_mul(v,r*d*sin(a)))))
    # Rotation bearing and legs.
    for z0,z1,width,col,mat in ((2.55,3.19,.34,STEEL,1),(3.19,3.45,.32,BRASS,1),
                                (3.45,3.72,.29,CHALK,0),(3.72,3.95,.27,ICE,2)):
        m.rod((x,y,z0),(x,y,z1),r*width,col,n=10,mat=mat)
    m.rod((x,y,3.94),(x,y,h),r*.069,STEEL,n=8,mat=1)
    for i in range(3):
        a=i*tau/3+phase
        toe=(x+cos(a)*.24*r,y+sin(a)*.24*r,3.89)
        apex=(x+cos(a+.42)*.077*r,y+sin(a+.42)*.077*r,h-1.72)
        _beam(m,toe,apex,.30,PEARL,0)
        _beam(m,apex,(x,y,h-.27),.23,BRASS)
        _beam(m,(x+cos(a)*.188*r,y+sin(a)*.188*r,3.91),(x,y,h-3.72),.076,GOLD,2)
    m.rod((x,y,h-2.18),(x,y,h-1.7),r*.133,BRONZE,n=8,mat=1)
    m.rod(p(0,0,-.132),p(0,0,.044),r*.173,BRASS,n=12,mat=1)
    m.rod(p(0,0,.044),p(0,0,.073),r*.155,GOLD,n=12,mat=2)
    # Discrete parabolic petals with a thin reflective channel along both edges.
    for j in range(petals):
        a=phase+tau*j/petals
        def leaf(d,f,offset=0):
            return p(d,a+f*pi/petals,.210*d*d+offset)
        rings=[(.145,.76),(.50,.95),(.865,.945),(1,.56)]
        def band(s,off=0):
            return [[leaf(d,-w*s,off),leaf(d,w*s,off)] for d,w in rings]
        base=band(1,-.01)
        front=band(.909)
        tint=(0x196B89,0x284A6C,0x347D9D,0x25556A)[j%4]
        for k in range(3):
            lo,hi=base[k],base[k+1]
            m.face([lo[0],hi[0],hi[1],lo[1]],BRASS,mat=1)
            lo,hi=front[k],front[k+1]
            m.face([lo[0],hi[0],hi[1],lo[1]],tint,mat=3)
            left,right=rings[k],rings[k+1]
            for s in (-1,1):
                m.face([leaf(left[0],s*left[1],-.01),leaf(right[0],s*right[1],-.01),
                        leaf(right[0],s*right[1],-.046),leaf(left[0],s*left[1],-.046)],PEARL)
            # A gold bus bar under the panel
            m.face([leaf(left[0],-.12,-.04),leaf(right[0],-.084,-.04),
                    leaf(right[0],.084,-.04),leaf(left[0],.12,-.04)],GOLD if k==2 else CHALK,mat=2 if k==2 else 1)
        for d,w in ((.295,.73),(.504,.86),(.697,.85),(.867,.85)):
            m.face([leaf(d,-w,.011),leaf(d+.011,-w,.011),leaf(d+.011,w,.011),leaf(d,w,.011)],ICE,mat=2)
        m.face([leaf(.963,-.57,.005),leaf(1,-.55,.005),leaf(1,.55,.005),leaf(.963,.57,.005)],GOLD,mat=2)
        m.face([leaf(1,-.56,.006),leaf(1,-.56,-.046),leaf(1,.56,-.046),leaf(1,.56,.006)],BRASS,mat=1)
    for i in range(3):
        a=phase+i*tau/3
        _beam(m,p(.86,a,.15),p(0,a,.54),r*.010,PEARL)
    m.rod(p(0,0,.12),p(0,0,.53),r*.011,GOLD,n=5,mat=2)
    m.rod(p(0,0,.486),p(0,0,.53),r*.081,STEEL,n=9,mat=1)
    m.rod(p(0,0,.53),p(0,0,.563),r*.067,WHITE,n=9,mat=2)
    m.rod(p(0,0,.563),p(0,0,.589),r*.041,BRASS,n=9,mat=1)

def _utility(m):
    # A quincunx of heliostats. Low, staggered southern dishes reveal the tall
    # central receiver from the water approach. Road axes remain clear.
    for args in ((-76.4,-108.6,12.0,7.54,(.51,.24,.83),9,.25),
                 (-47.9,-108.2,13.7,8.02,(.73,.09,.68),9,.42),
                 (-57.1,-94.8,24.2,10.92,(.62,-.25,.78),12,.03),
                 (-75.5,-76.8,18.45,8.33,(.77,.32,.59),9,.61),
                 (-47.2,-77.2,15.2,7.65,(.59,.48,.65),9,.38)):
        _collector(m,*args)
    # Inverters, cooling fins and a short raised walk under the central receiver.
    for x,y in [(-76.3,-96.04),(-47.3,-96.1)]:
        m.box((x,y,3.21),(6.55,3.92,1.39),STEEL,mat=1)
        m.box((x,y,4.09),(6.97,4.32,.37),PEARL,mat=0)
        m.box((x,y-2.02,3.53),(5.68,.21,.18),GOLD,mat=2)
        for j in range(8):
            m.box((x-2.54+j*.71,y,4.59),(.31,3.12,.91),SEA,mat=1)
        for k in (-1,1):
            m.rod((x+k*.53,y-2.02,2.88),(x+k*.53,y-10.62,2.88),.22,BRASS,n=6,mat=1)
    for y in (-114.7,-69.14):
        for x in (-75,-49):
            m.box((x,y,2.66),(12,.51,.22),BRONZE,mat=1)
            m.box((x,y,2.82),(11.86,.21,.13),GOLD,mat=2)

def build(m):
    _tower(m)
    _utility(m)
