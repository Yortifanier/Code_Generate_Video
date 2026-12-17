"""MERIDIAN 03 / ground and high terminal modules, metres, linear colour.
Call base() or station() inside Blender. They return a list of the new meshes.
No scene or render settings are changed.
"""
from math import sin, cos, pi, tau
from mathutils import Vector as V, Matrix as M
import bpy


def kit():
    """Palette shared by both terminals."""
    palette = {
        'ink': (.012, .016, .021), 'graphite': (.046, .053, .068),
        'iron': (.105, .112, .129), 'metal': (.236, .248, .258),
        'plate': (.404, .409, .408), 'pearl': (.754, .730, .664),
        'blue': (.027, .096, .142), 'asphalt': (.158, .151, .146),
        'glass': (.014, .053, .069), 'rust': (.375, .066, .022),
        'red': (.622, .035, .014), 'orange': (.927, .187, .021),
        'gold': (.93, .42, .029), 'sand': (.46, .238, .071),
        'cell': (.011, .026, .070), 'shunt': (.08, .153, .265),
        'GlowCool': (.734, .864, 1), 'GlowWarm': (1, .70, .29),
        'GlowRed': (1, .058, .018), 'GlowGreen': (.269, 1, .53)
    }
    result = {}
    for name, rgb in palette.items():
        mname = name + '.MH'
        mat = bpy.data.materials.get(mname)
        if not mat:
            mat = bpy.data.materials.new(mname)
            mat.diffuse_color = (*rgb, 1)
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Base Color'].default_value = mat.diffuse_color
            bsdf.inputs['Metallic'].default_value = .12 if name in ('red','gold','asphalt','pearl') else .55
            bsdf.inputs['Roughness'].default_value = .23 if name in ('glass','metal','cell') else .43
            if name.startswith('Glow'):
                bsdf.inputs['Emission Color'].default_value = mat.diffuse_color
                bsdf.inputs['Emission Strength'].default_value = 5.5
        result[name] = mat
    return result


def rx(a): return M.Rotation(a, 3, 'X')
def ry(a): return M.Rotation(a, 3, 'Y')
def rz(a): return M.Rotation(a, 3, 'Z')


class Module:
    """Group rigid detail in one mesh for each major component."""
    def __init__(self, name, palette, out):
        self.name = name
        self.v, self.f, self.ids = [], [], []
        self.out, self.palette = out, palette
        self.slots = {}
        self.at()

    def at(self, origin=(0, 0, 0), rot=None):
        self.origin = V(origin)
        self.mat = rot or M.Identity(3)

    def wall(self, low, high, c):
        n, k = len(low), len(self.v)
        self.v.extend(low)
        self.v.extend(high)
        self.f.extend([tuple(range(k+n-1,k-1,-1)), tuple(range(k+n,k+n*2))])
        for i in range(n):
            a, b = k+i, k+(i+1)%n
            self.f.append((a,b,b+n,a+n))
        self.ids.extend([self.slots.setdefault(c, len(self.slots))]*(n+2))

    def slab(self, p, xy, h, c, rot=None, top=1):
        o = self.origin + self.mat @ V(p)
        mat = self.mat if rot is None else self.mat @ rot
        z = h/2
        self.wall([o+mat@V((x,y,-z)) for x,y in xy],
                  [o+mat@V((top*x,top*y,z)) for x,y in xy], c)

    def box(self,p,d,c,ch=0,rot=None):
        a,b,t=d[0]*.5,d[1]*.5,d[2]
        h=min(a*.95,b*.95,ch)
        if h:
            xy=[(-a+h,-b),(a-h,-b),(a,-b+h),(a,b-h),(a-h,b),(-a+h,b),(-a,b-h),(-a,-b+h)]
        else:
            xy=[(-a,-b),(a,-b),(a,b),(-a,b)]
        self.slab(p,xy,t,c,rot)

    def cyl(self,p,r,h,c,n=12,axis=2,top=1,rot=None):
        if rot is None:
            rot = (ry(pi/2),rx(-pi/2),None)[axis]
        self.slab(p,[(cos(i*tau/n)*r,sin(i*tau/n)*r) for i in range(n)],h,c,rot,top)

    def line(self,p,q,d,c):
        a,b=V(p),V(q)
        rot=(b-a).to_track_quat('Z','Y').to_matrix()
        self.box((a+b)*.5,(d,d,(b-a).length),c,rot=rot)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.f)
        for c in self.slots:
            mesh.materials.append(self.palette[c])
        mesh.polygons.foreach_set('material_index', self.ids)
        mesh.update()
        ob = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(ob)
        self.out.append(ob)


def fence(m,x,y,z,w,n=5):
    for i in range(n+1):
        m.box((x+w*(i/n-.5),y,z+.47),(.06,.057,.97),'gold')
    for h in [.44,.94]:
        m.box((x,y,z+h),(w+.06,.063,.055),'gold')
    m.box((x,y,z+.07),(w,.055,.14),'iron')


def digits(m,p,s,num,col):
    x,y,z=p
    inds=('012345','12','01643','01623','1562','05623','056234','012','0123456','015623')
    for j,d in enumerate(num):
        for i in inds[int(d)]:
            a,b=[(0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0)][int(i)]
            h=i in '036'
            m.box((x+(3*(j-(len(num)-1)/2)+a)*s,y,z+b*s),
                  (s*(2.1 if h else .48),.022,s*(.48 if h else 1.89)),col)


def pavement(palette,out):
    m=Module('01  /  Threshold • fuel court',palette,out)
    B=m.box
    B((0,0,-.57),(138,142,1.13),'asphalt')
    for i in range(-8,9):
        B((i*6,0,0),(.023,96,.01),'iron')
        B((0,i*6,0),(96,.023,.01),'iron')
    for i in [-1,1]:
        for x in [14,14.25,23,23.11]:
            B((x*i,0,.009),(.097,55,.013),'pearl' if x<15 else 'gold')
        for y in [7.55,7.88,13.25,13.53,17.1]:
            B((0,y*i,.01),(46,.10,.01),'gold' if y<10 else 'pearl')
        for x in range(-30,31,3):
            B((x,11*i,.009),(1.08,.16,.013),'orange')
            B((x,8.1*i,.04),(1.14,.36,.078),'graphite',.08)
            B((x,8.1*i,.087),(.84,.19,.02),'GlowWarm')
        for x in range(-20,21,5):
            B((x,14.15*i,.016),(2.16,.86,.028),'iron')
            for j in range(13):
                B((x+j*.154-.92,14.15*i,.032),(.09,.77,.008),'ink')
        for x in [-8,-4,0,4,8]:
            B((x,-22,.014),(.093,9,.014),'plate')
            B((x,-17.08,.066),(.37,.84,.12),'graphite',.09)
            B((x,-17.08,.131),(.185,.42,.018),'GlowCool')
    m.finish()


def foundation(palette,out):
    m=Module('02  /  Shore power • plinth',palette,out)
    B,C=m.box,m.cyl
    for x,y,z,h,c in [(27.7,14.8,.13,.26,'iron'),(27.28,14.55,.32,.18,'ink'),
                       (27.20,14.41,.50,.18,'metal'),(26.95,14.06,.72,.28,'rust'),
                       (26.6,13.7,1.84,2.22,'graphite'),(26.94,14.02,3.09,.31,'iron'),
                       (27.17,14.24,3.31,.16,'ink'),(26.97,14.1,3.58,.38,'metal'),
                       (26.62,13.96,3.81,.11,'iron')]:
        B((0,0,z),(x,y,h),c,2.7)
    for side in [0,pi]:
        m.at(rot=rz(side))
        for i in range(-4,5):
            x=i*2.28
            B((x,-6.91,1.92),(2.12,.44,2.16),'iron')
            B((x,-7.16,1.78),(1.88,.1,1.48),'ink')
            for j in range(7):
                if i%3==0:
                    C((x,-7.22,j*.184+1.19),.085,1.64,'iron' if j%2 else 'graphite',8,0)
                else:
                    B((x,-7.24,j*.187+1.19),(1.76,.14,.063),'graphite',rot=rx(.37))
            for k in [-.955,.955]:
                B((x+k,-7.22,1.86),(.11,.20,1.97),'metal')
            B((x,-7.18,2.81),(1.38,.13,.26),'ink')
            B((x,-7.25,2.81),(1.1,.02,.107),'GlowCool' if i%3==0 else 'GlowWarm')
            B((x-.411,-7.16,3.09),(.79,.13,.145),'orange')
            B((x,-7.10,3.55),(1.99,.16,.28),'plate')
            for u in range(8):
                B((x-.831+.232*u,-7.193,3.55),(.12,.03,.25),
                  'rust' if i%3 else 'graphite',rot=ry(.36))
            if i%2==0:
                B((x,-7.3,.84),(2.22,.91,.13),'metal')
                fence(m,x,-7.7,.91,2.04,3)
            else:
                for k in [-.83,.83]:
                    C((x+k,-7.21,2.81),.063,.075,'GlowGreen' if k>0 else 'GlowRed',8,1)
            B((x,-7.06,.73),(.98,.16,.1),'pearl')
        for sign in [-1,1]:
            x=sign*11.87
            for j in range(3):
                C((x,-4.83,j*.43+4.12),.186,2.88,'plate',12,0)
                for t in [-1.1,1.1]:
                    C((x+t,-4.83,j*.43+4.12),.235,.13,'rust' if j==0 else 'graphite',12,0)
            B((x,-4.87,4.41),(.57,.54,1.34),'iron',.06)
            B((x,-5.17,4.57),(.52,.1,.15),'GlowWarm')
            for y in [-2.4,-.88]:
                B((sign*12.33,y,4.23),(1.19,1.17,.74),'ink',.12)
                C((sign*12.33,y,4.88),.38,.82,'metal')
                C((sign*12.33,y,5.19),.5,.19,'orange')
        for x in [-7,-4.8,0,4.8,7]:
            B((x,-5.61,3.95),(2.95,1,.21),'graphite',.19)
            B((x,-5.96,4.065),(1,.093,.018),'GlowCool')
        for x in [-9,9]:
            C((x,-2.65,3.89),1.80,.10,'ink',24)
            C((x,-2.65,3.95),1.53,.09,'rust',24)
            C((x,-2.65,4.01),1.42,.12,'graphite',24)
            for j in range(-4,5):
                B((x+j*.24,-2.65,4.09),(.14,2.51-abs(j)*.18,.045),'iron')
    m.finish()


def leg(palette,out,index,x,y,angle):
    # Foreground launch pylons have a shell, captive hydraulic rods and safety landings.
    m=Module('03  /  Pylon %02d'%index,palette,out)
    m.at((x,y,0),rz(angle))
    B,C,L=m.box,m.cyl,m.line
    B((0,0,.44),(6.82,6.12,.88),'graphite',.83)
    B((0,0,1.09),(6.19,5.81,.48),'metal',.76)
    B((0,0,2.27),(5.75,5.28,2.11),'iron',.78)
    B((0,0,3.42),(5.82,5.42,.26),'orange',.83)
    B((0,0,3.87),(5.58,5.18,.63),'metal',.73)
    for side in [-1,1]:
        for row in [-1,1]:
            xx,yy=1.86*side,1.62*row
            B((xx,yy,26),(1.36,1.37,45),'graphite')
            B((xx+side*.42,yy+row*.53,26),(.34,.48,45),'rust')
            B((xx-side*.38,yy+row*.63,26),(.35,.22,45),'iron')
            B((xx,yy+row*.69,26),(1.51,.12,45),'metal')
            B((xx,yy+row*.76,26),(.81,.036,45),'iron')
            for z in [4.52,11.6,23.6,35.6,47.6]:
                B((xx,yy,z),(1.58,1.76,.47),'graphite')
                B((xx,yy,z+.296),(1.57,1.77,.11),'rust')
        C((side*.59,-1.92,25),.34,44,'metal',12)
        C((side*.87,-1.73,25),.104,44,'rust',8)
        C((side*.78,.08,25),.66,44,'graphite',16)
        for z in [6.6,12.6,19.6,28.6,36.6,42.6]:
            C((side*.59,-1.92,z),.395,.47,'graphite',10)
            C((side*.59,-1.92,z+.26),.409,.08,'orange',10)
        L((side*1.94,-2.54,9.47),(side*2.94,-4.6,1.22),.46,'iron')
        L((side*1.94,-2.77,8.36),(side*2.82,-4.26,1.92),.24,'graphite')
        for sign in [-1,1]:
            L((side*1.8,sign*1.52,10.4),(side*4.34,sign*3.4,1.12),.57,'graphite')
            B((side*4.2,sign*3.4,.59),(1.36,1.19,1.17),'iron')
    B((0,-2.55,6.43),(2.55,.49,4.08),'graphite',.17)
    B((0,-2.82,6.89),(1.86,.12,2.07),'iron')
    for i in range(10):
        B((0,-2.91,6.09+i*.186),(1.76,.1,.114),'ink')
    B((0,-2.92,8.1),(2.02,.08,.18),'GlowWarm')
    B((0,-2.82,5.21),(1.98,.09,1.05),'plate')
    digits(m,(0,-2.88,5.21),.18,'%02d'%index,'ink')
    for j in range(7):
        z=10+j*6
        B((0,0,z-.23),(6.58,6.38,.57),'graphite',.53)
        B((0,0,z+.08),(6.73,6.53,.15),'metal',.48)
        B((0,0,z+.18),(6.62,6.47,.09),'rust',.48)
        B((0,-3.14,z-.58),(4.8,.45,.3),'iron')
        if j%2==0:
            B((0,-3.4,z-.58),(2.7,.083,.104),'GlowWarm')
        fence(m,0,-3.04,z+.21,5.98,6)
        for side in [-1,1]:
            B((3.05*side,0,z+.67),(.073,6.14,.068),'gold')
            B((3.05*side,0,z+1.15),(.073,6.14,.068),'gold')
            for k in [-1.44,0,1.44]:
                B((3.05*side,k,z+.68),(.08,.08,.93),'gold')
            L((side*1.95,-1.55,z-3.7),(side*2.74,-2.78,z-.48),.21,'iron')
            if j<6:
                L((side*2.57,-1.63,z+.2),(side*2.57,1.63,z+5.57),.25,'rust')
            if j%2==1:
                B((side*2.57,-3.17,z+.25),(.85,.54,1.06),'iron')
                B((side*2.57,-3.46,z+.51),(.56,.08,.19),'GlowCool')
        if j in [0,2,4]:
            B((0,-2.5,z+2.81),(2.49,.26,2.96),'metal')
            B((0,-2.67,z+2.81),(2.19,.08,2.71),'plate')
            digits(m,(0,-2.719,z+2.81),.329,'%02d'%(index+j),'rust')
    m.finish()


def walkway(m, p, q, z, enclosed=False):
    a,b=V(p),V(q)
    d=b-a
    n=max(2, int(d.length/1.8))
    w=d.length
    m.at((a+b)*.5+V((0,0,z)),d.to_track_quat('X','Z').to_matrix())
    B,L=m.box,m.line
    B((0,0,-.15),(w,1.77,.3),'iron')
    for s in [-1,1]:
        B((0,s*.83,-.84),(w,.14,.24),'rust')
        for i in range(n):
            x=-w/2+w*i/n
            L((x,s*.8,-.26),(x+w/n,s*.8,-.74),.105,'iron')
        if enclosed:
            B((0,s*.86,1.02),(w,.09,1.95),'graphite')
            B((0,s*.86,.47),(w,.16,.13),'rust')
            B((0,s*.86,2.1),(w,.29,.28),'iron')
            for i in range(n):
                x=-w/2+w*(i+.5)/n
                B((x,s*.93,1.31),(w/n-.24,.129,.83),'ink')
                B((x,s*1.005,1.29),(w/n-.49,.04,.58),'blue')
                B((x,s*1.025,.69),(.42,.089,.088),'GlowWarm')
        else:
            fence(m,0,s*.85,0,w,n)
    if enclosed:
        B((0,0,2.26),(w,2.1,.17),'metal')
    else:
        for t in [-1,1]:
            B((t*w*.32,-.92,-.49),(1.15,.16,.165),'GlowCool')


def workers(m):
    B,L,C=m.box,m.line,m.cyl
    for j in range(2):
        m.at((.9+j*3.58,-9.64+j*.26,0),rz([.56,-.44][j]))
        B((0,0,.91),(.36,.29,.28),'graphite',.07)
        B((0,0,1.26),(.43,.28,.52),'iron',.055)
        B((0,0,1.19),(.456,.31,.175),'rust',.067)
        B((0,0,1.24),(.462,.325,.039),'gold',.069)
        B((0,-.15,1.35),(.259,.17,.32),'orange',.044)
        B((0,-.237,1.34),(.183,.024,.076),'plate')
        C((0,0,1.595),.117,.21,'ink',8)
        C((0,0,1.709),.151,.178,'gold' if j else 'pearl',10,2,.73)
        C((0,.024,1.638),.17,.036,'gold' if j else 'pearl',10)
        for s in [-1,1]:
            k=.16*s
            L((s*.089,0,.91),(k,.063,.5),.16,'graphite')
            L((k,.063,.5),(k*1.26,-.016,.136),.136,'iron')
            B((k*1.26,.038,.086),(.163,.266,.139),'ink',.046)
            B((k*1.17,.017,.259),(.158,.153,.052),'plate')
            a=(.25*s,0,1.458)
            b=(.352*s,.156,1.245)
            c=(.28*s,.334,1.035)
            if j and s==1:
                b=(.413,.039,1.659)
                c=(.563,.086,1.918)
            L(a,b,.135,'iron')
            L(b,c,.117,'graphite')
            B(c,(.098,.137,.147),'rust',.015)
            B(b,(.152,.145,.106),'orange')


def tractor(m):
    m.at((-5.12,-12.14,.013),rz(-.13))
    B,C=m.box,m.cyl
    B((0,0,.64),(6.77,2.33,.44),'graphite',.28)
    B((0,0,1.02),(6.89,2.47,.56),'red',.34)
    for s in [-1,1]:
        for x in [-2.14,1.61,2.46]:
            for r,y,t,c in [(.48,1.07,.49,'ink'),(.324,1.329,.12,'metal'),(.225,1.413,.072,'graphite'),(.105,1.472,.06,'iron')]:
                C((x,y*s,.502),r,t,c,16,1)
        B((-.06,s*1.24,.875),(1.99,.224,.77),'iron')
        for i in range(8):
            B((-.89+.228*i,s*1.369,.867),(.13,.06,.61),'ink')
        for x in [-2.89,2.99]:
            B((x,s*1.194,1.072),(.61,.134,.11),'GlowWarm')
    B((-1.52,0,1.354),(2.67,2.24,.33),'iron',.15)
    B((-1.42,0,1.771),(2.27,2.13,.73),'glass',.092)
    for s in [-1,1]:
        for x in [-2.50,-1.26,-.34]:
            B((x,s*1.04,1.789),(.107,.128,.784),'graphite')
        B((-3.38,s*.73,.958),(.128,.44,.178),'GlowCool')
        C((-.49,s*.863,2.318),.089,.193,'GlowRed',8)
    B((-1.42,0,2.171),(2.43,2.28,.116),'metal',.113)
    B((1.56,0,1.348),(3.26,2.34,.19),'iron',.15)
    for i in range(7):
        B((.41+.36*i,0,1.458),(.195,1.89,.069),'ink')
    B((-3.425,0,.495),(.298,2.39,.31),'graphite',.107)


def base():
    palette,out=kit(),[]
    pavement(palette,out)
    foundation(palette,out)
    m=Module('04  /  Apron • tug and ground team',palette,out)
    tractor(m)
    workers(m)
    m.finish()
    sites=[(-18,-6),(-18,8),(-11,19),(12,19),(18,8),(18,-6)]
    for index,(x,y) in enumerate(sites):
        leg(palette,out,index+1,x,y,0 if y==19 else (-.38 if x>0 else .38))
    m=Module('05  /  Transfer galleries',palette,out)
    for k in range(5):
        p=(*sites[k],0)
        q=(*sites[k+1],0)
        for z in [10,22,34,46]:
            walkway(m,p,q,z,z in [22,46])
        if k!=2:
            for z in [10,22,34]:
                m.at()
                m.line((p[0],p[1],z),(q[0],q[1],z+12),.46,'iron')
    m.finish()
    return out


def halo(m,x,r,w,h,n,c):
    """Faceted swept band about X."""
    for i in range(n):
        m.at(rot=rx(i*tau/n))
        m.box((x,r,0),(w,h,(r+h*.24)*2*sin(pi/n)*1.016),c)


def main_ring(palette,out):
    m=Module('11  /  High port • pressure ring',palette,out)
    B,C=m.box,m.cyl
    for x,r,w,h,c in [(0,27,6,4.33,'iron'),(0,29.28,5.5,.27,'ink'),
                      (0,24.73,5.51,.28,'graphite'),(0,24.27,3.26,.78,'iron'),
                      (-3.06,29.30,.31,.28,'metal'),(-3.22,24.58,.44,.21,'metal'),
                      (1,29.93,.41,.52,'metal'),(-2.61,30.05,.17,.46,'metal')]:
        halo(m,x,r,w,h,48,c)
    for i in range(48):
        a=i*tau/48
        m.at(rot=rx(a))
        B((0,29.53,0),(5.57,.36,3.64),'plate' if i%6 else 'rust',.139)
        B((0,24.24,0),(5.55,.49,3.14),'plate' if i%6 else 'graphite')
        B((-3.15,26.96,0),(.47,4.41,3.31),'ink')
        B((-3.41,26.94,0),(.2,4.05,3.11),'plate' if i%3 else 'metal')
        for x in [-1.7,1.68]:
            B((x,29.779,0),(.72,.14,2.81),'graphite')
            for k in range(4):
                B((x,29.86,k*.62-.93),(.52,.062,.423),'metal')
        for k in [-1,1]:
            B((-3.61,27.1,k*1.513),(.21,3.69,.081),'iron')
            B((-3.53,25.0,k*1.238),(.25,.41,.153),'graphite')
            if i%2:
                B((-3.71,28.72,.678*k),(.198,.21,.55),'GlowCool' if k>0 else 'plate')
            else:
                B((-3.653,28.76,.88*k),(.22,.216,.41),'iron')
        if i%6==0:
            B((-3.51,26.82,0),(.54,4.45,3.56),'graphite')
            for x,r,h,c in [(-3.87,1.88,.77,'ink'),(-4.38,1.62,.49,'metal'),
                            (-4.84,1.52,.52,'orange'),(-5.15,1.451,.13,'plate'),
                            (-5.28,1.313,.28,'graphite'),(-5.43,1.107,.127,'ink'),
                            (-5.52,.787,.196,'rust')]:
                C((x,27.32,0),r,h,c,24,0)
            for s in [-1,1]:
                B((-3.81,29.67,1.81*s),(.692,.38,.42),'ink')
                B((-4.20,29.67,1.81*s),(.09,.193,.26),'GlowRed')
        else:
            B((-3.55,26.92,0),(.23,2.81,2.59),'graphite' if i%3 else 'iron')
            if i%3==1:
                for k in range(4):
                    C((-3.73,26.94,k*.59-.884),.243,2.273,'plate',10,1)
                    for s in [-1,1]:
                        C((-3.73,26.94+s*.84,k*.59-.884),.259,.161,'metal',10,1)
            else:
                B((-3.71,26.83,0),(.182,2.59,2.43),'metal' if i%3 else 'plate')
                for k in range(7):
                    B((-3.826,26.89,-.889+.295*k),(.131,2.079,.142),'iron' if i%3 else 'graphite')
            B((-3.781,25.157,0),(.35,.297,2.08),'rust' if i%6==3 else 'metal')
        if i%3==0:
            B((.82,30.02,0),(4.73,.612,.133),'graphite')
            C((1.76,30.62,0),.145,.662,'iron',8)
            C((1.76,31.02,0),.119,.162,'GlowRed',8)
    m.finish()


def high_spokes(palette,out):
    m=Module('12  /  Radial trusses',palette,out)
    B,C,L=m.box,m.cyl,m.line
    for i in range(12):
        m.at(rot=rx(tau*(i+.5)/12))
        for s in [-1,1]:
            for t in [-1,1]:
                L((-4.31+2*s,11.53,t*1.19),(s*1.862,24.49,t*.92),.21,'plate')
                for j in range(6):
                    y1=11.61+2.085*j
                    y2=y1+2.085
                    x=-4.31+.703*j+1.9*s
                    z=t*(1.17-.042*j)
                    L((x,y1,z),(x+.704,y2,-z),.09,'metal')
                    if t==1:
                        L((x,y1,z),(x,y1,-z),.132,'plate')
            L((-4,11.44,1.29*s),(0,24.26,4.41*s),.054,'metal')
            L((-4,11.44,1.29*s),(-.4,24.26,7.83*s),.040,'metal')
            L((-3.76,12.21,s*.371),(.511,24.39,s*.371),.407,'iron')
            L((-4.6,12.21,s*.687),(-.177,24.26,s*.687),.186,'rust')
            B((0,23.69,s*.929),(5.1,1.12,1.06),'graphite',.121)
            B((-.64,23.42,s*1.61),(3.27,.758,.62),'plate',.073)
            B((-1.728,23.47,s*1.982),(.636,.517,.133),'iron')
        B((-4.211,12.4,0),(4.297,1.43,2.32),'iron',.245)
        B((-4.202,13.28,0),(4.208,.355,2.19),'rust')
        B((-3.953,13.706,0),(4.302,.29,2.52),'metal')
        B((-1.063,22.54,0),(4.61,.64,2.41),'metal')
        B((-3.532,22.54,0),(.592,.346,1.67),'GlowCool' if i%3==0 else 'plate')
    m.finish()


def hub(palette,out):
    m=Module('13  /  High port • transfer drum',palette,out)
    B,C,L=m.box,m.cyl,m.line
    for x,r,w,h,c in [(-4,9.33,9.88,3.62,'iron'),(-8.81,9.64,1.01,3.97,'metal'),
                      (-9.39,11.41,.15,.62,'plate'),(-9.401,7.937,.187,.41,'graphite'),
                      (-9.547,8.171,.21,.36,'GlowGreen'),(-9.833,8.87,.361,.57,'ink'),
                      (-9.961,9.778,.423,.643,'metal'),(1.432,9.89,1.42,2.97,'plate'),
                      (2.6,9.7,1.06,2.48,'rust'),(4,9.2,2.19,2.69,'metal')]:
        halo(m,x,r,w,h,40,c)
    for j in range(40):
        m.at(rot=rx(tau*j/40))
        if j%5 in [0,1]:
            B((-10.07,8.21,0),(.947,.891,1.38),'iron')
            B((-10.63,8.24,0),(.216,.502,1.02),'GlowWarm' if j%5==0 else 'rust')
        B((-9.631,10.569,0),(.447,1.42,1.33),'plate' if j%4 else 'graphite')
        B((-10.19,9.624,0),(.232,1.071,1.26),'iron' if j%4 else 'rust')
        B((-10.33,9.624,0),(.049,.626,1.13),'graphite')
        B((-4.123,11.36,0),(7.899,.887,1.52),'plate' if j%3 else 'iron')
        B((-3.956,11.87,0),(1.925,.119,1.3),'rust' if j%5==0 else 'graphite')
        B((-2.004,11.92,0),(.732,.319,1.457),'graphite')
        B((-6.341,11.829,0),(1.943,.11,1.33),'iron')
        if j%10==0:
            for s in [-1,1]:
                L((-8.4,7.6,s*2.64),(-8.25,1.512,s*.95),.415,'plate')
                L((-2.42,7.5,s*1.01),(-6.54,1.55,s*.91),.372,'iron')
                L((-2.42,7.5,s*1.01),(-8.54,1.55,s*.91),.139,'plate')
            B((-8.5,5.95,0),(3.7,2.45,2.88),'iron',.39)
            for x,r,h,c in [(-10.55,1.52,1.16,'metal'),(-11.28,1.43,.367,'graphite'),(-11.6,1.23,.32,'pearl')]:
                C((x,6.07,0),r,h,c,18,0)
    for x,r,w,h,c in [(-8,1.56,5.7,1.59,'iron'),(-11.05,1.64,.617,1.77,'metal'),
                      (-11.51,1.72,.351,1.283,'ink'),(-11.779,1.72,.19,.323,'GlowCool')]:
        halo(m,x,r,w,h,16,c)
    m.finish()


def spine(palette,out):
    m=Module('14  /  Spine • approach collar',palette,out)
    B,C,L=m.box,m.cyl,m.line
    for i in range(8):
        m.at(rot=rx(i*tau/8))
        L((4.3,9.1,0),(16,4.6,0),.62,'iron')
        L((4.3,10,.8),(16,4.6,-1.1),.176,'plate')
        L((4.3,10,-.8),(16,4.6,1.1),.176,'plate')
        for j in range(3):
            C((23,3.21,j*.68-.68),.261,25,'plate' if j else 'rust',8,0)
        B((38,4.27,0),(47,.437,.465),'metal')
        B((52,3.87,0),(41,.31,.52),'graphite')
        for j in range(8):
            x=14+6*j
            L((x,4.15,.1),(x+6,2.915,2.965),.119,'plate')
            B((x,3.66,0),(1.31,1.76,3.56),'iron')
            B((x,4.67,0),(.69,.68,2.12),'rust' if j%2==0 else 'metal')
            B((x,5.09,0),(.24,.197,.52),'GlowWarm' if j%2 else 'GlowCool')
        L((58,4.15,0),(70,10,0),.349,'iron')
        L((58,4.15,.84),(70,10,.46),.113,'plate')
        L((58,4.15,-.84),(70,10,-.46),.113,'plate')
        B((70,9.91,0),(2.17,1.92,2.92),'plate')
        B((70,10.91,0),(2.28,.37,1.89),'rust')
        B((69.21,11.23,0),(.274,.23,.44),'GlowRed')
    for x,r,w,h,c in [(10,6.94,1.4,1,'metal'),(16,4.29,1.91,1.437,'plate'),
                      (33,4.51,1.14,1.49,'metal'),(46,4.51,2.12,1.56,'rust'),
                      (58,4.66,1.95,1.51,'metal'),(70,9.88,1.19,.583,'metal'),
                      (70,10.17,.78,.221,'graphite')]:
        halo(m,x,r,w,h,32,c)
    m.finish()


def solar_wings(palette,out):
    for side in [-1,1]:
        m=Module('15  /  Cell arrays  '+('P' if side<0 else 'S'),palette,out)
        B,C,L=m.box,m.cyl,m.line
        y=side*33
        for i in range(4):
            x=[25,34,43,52][i]
            m.at()
            col='sand' if i==0 else 'cell'
            if side==1:
                col='metal' if i==0 else 'plate'
            B((x,y*.5,0),(.66,abs(y),.73),'iron')
            for s in [-1,1]:
                L((x+s*.72,0,.3),(x+s*.72,y,.3),.15,'plate')
                L((x+s*.72,0,-.3),(x+s*.72,y,-.3),.15,'metal')
            C((x,y,0),1.07,3.97,'graphite',12,2)
            C((x,y,0),1.16,1.5,'rust',12,2)
            for j in range(1,7):
                B((x,y*j/7,0),(1.82,.207,1.316),'metal')
                L((x-.72,y*j/7,0),(x+.72,y*(j-1)/7,0),.163,'iron')
            for sign in [-1,1]:
                m.at((x,y,0),rz(-.47))
                B((0,0,22.7*sign),(.61,.28,44.6),'iron')
                for j in range(3):
                    z=(2.18+7.035+j*14.26)*sign
                    B((0,0,z),(5.36,.173,14.01),col)
                    for s in [-1,1]:
                        B((2.674*s,0,z),(.073,.237,14.12),'metal')
                        B((0,0,z+s*6.96),(5.42,.245,.134),'plate')
                    for k in range(1,8):
                        B((k*.65-2.6,0,z),(.021,.193,13.86),'shunt' if col=='cell' else 'iron')
                    for k in range(1,23):
                        B((0,0,z+k*.599-6.89),(5.22,.189,.024),'shunt' if col=='cell' else 'iron')
                    for k in [-1,1]:
                        B((0,0,z+3.4*k),(5.27,.195,.052),'metal')
                B((0,0,44.97*sign),(.83,.523,.361),'graphite')
                B((0,0,45.27*sign),(.29,.28,.23),'GlowWarm')
        m.at()
        for x in [25,52]:
            L((x,side*4,0),(x+(-5 if x==52 else 5),y,0),.213,'iron')
        B((38.5,y,0),(28.5,.872,1.22),'metal')
        m.finish()


def station():
    """The transfer mast runs along positive X, viewed from negative X."""
    palette,out=kit(),[]
    main_ring(palette,out)
    high_spokes(palette,out)
    hub(palette,out)
    spine(palette,out)
    solar_wings(palette,out)
    return out
