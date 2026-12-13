"""A little single-seat listening vessel. Art and effects drawn in local coordinates."""
from math import sin, cos, pi
from functools import lru_cache
import random
import skia as s

ink = '0A152A'
navy = '12213B'
mid = '2C4056'
steel = '648391'
bone = 'F8E0AE'
ivory = 'FFF6D4'
orange = 'FFA637'
red = 'EB5723'
hot = 'FFF590'
ice = '91FFFF'

def color(v):
    return int(v,16) | (0xff000000 if len(v)<=6 else 0)

def lin(a,b,*cols):
    return s.GradientShader.MakeLinear([a,b],[color(c) for c in cols])

def rad(x,y,r,*cols):
    return s.GradientShader.MakeRadial((x,y),r,[color(c) for c in cols])

def paint(v,w=0):
    p=s.Paint(AntiAlias=True)
    if isinstance(v,str): p.setColor(color(v))
    else: p.setShader(v)
    if w:
        p.setStyle(s.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(s.Paint.kRound_Join)
        p.setStrokeCap(s.Paint.kRound_Cap)
    return p

def path(*pts):
    p=s.Path().moveTo(*pts[0])
    for v in pts[1:]:
        if len(v)==2: p.lineTo(*v)
        elif len(v)==4: p.quadTo(*v)
        elif len(v)==6: p.cubicTo(*v)
        else: p.close()
    return p

def fill(c,v,*pts):
    p=path(*pts)
    p.close()
    c.drawPath(p,paint(v))

def line(c,v,w,*pts): c.drawPath(path(*pts),paint(v,w))
def dot(c,v,x,y,r,w=0): c.drawCircle(x,y,r,paint(v,w))
def oval(c,v,x,y,rx,ry,w=0): c.drawOval(s.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry),paint(v,w))
def panel(c,v,x,y,dx,dy,r=3,w=0): c.drawRoundRect(s.Rect.MakeXYWH(x,y,dx,dy),r,r,paint(v,w))

_sample=s.SamplingOptions(s.FilterMode.kLinear,s.MipmapMode.kNearest)

def glow(c,v,x,y,rx,ry=None,alpha=1):
    if alpha<=0:return
    c.save()
    c.translate(x,y)
    c.scale(rx, ry or rx)
    p=paint(rad(0,0,1,'FE'+v,'A0'+v,'55'+v,'21'+v,'0A'+v,'00'+v))
    p.setBlendMode(s.BlendMode.kPlus)
    p.setAlphaf(min(1,alpha))
    c.drawCircle(0,0,1,p)
    c.restore()

def rivet(c,x,y,r=3.2):
    dot(c,'8007142A',x,y+1,r*1.15)
    dot(c,'77888E',x,y,r)
    dot(c,ivory,x+r*.25,y-r*.4,r*.5)

def boltcircle(c,x,y,r,n):
    for j in range(n):
        a=(j+.5)*2*pi/n
        rivet(c,x+r*cos(a),y+r*sin(a))

def capsule(c,x,y,dx,dy):
    panel(c,ink,x,y,dx,dy,dy*.5)
    panel(c,lin((x,y),(x,y+dy),steel,bone,'AC926D',mid,navy),x+4,y+5,dx-9,dy-10,.45*dy)
    for off in (.2,.75):
        panel(c,mid,x+dx*off,y,dx*.085,dy,4)
        panel(c,steel,x+dx*off+1,y+6,dx*.085-2,dy*.33,2)
        panel(c,ivory,x+dx*off+2,y+6,dx*.085-4,3,3)

def picture(bounds):
    # Cache the static hand-drawn layers with filtered smaller versions so tiny
    # rivets and outlines survive a camera pullback without temporal shimmer.
    def decorate(fn):
        x,y,w,h=bounds
        @lru_cache(None)
        def render(factor):
            layer=s.Surface(round(w*factor),round(h*factor))
            canvas=layer.getCanvas()
            canvas.scale(factor,factor)
            canvas.translate(-x,-y)
            fn(canvas)
            return layer.makeImageSnapshot().withDefaultMipmaps()
        def show(c):
            factor=1.5 if c.getTotalMatrix().getMaxScale()>.55 else .75
            layer=render(factor)
            c.drawImageRect(layer,s.Rect.MakeXYWH(x,y,w,h),_sample)
        return show
    return decorate

@picture((-508,-252,1000,492))
def _frame(c):
    # The layered engine, rudder and fuel tanks sit behind the cockpit.
    fin=((-354,23),(-444,-180),(-456,-212,-434,-214),(-406,-217),
         (-381,-217,-358,-196),(-187,-76),(-100,8))
    fill(c,lin((-391,-214),(-318,-49),orange,red,'9B3030','4F2841'),*fin)
    fill(c,navy,(-443,-202),(-392,-136),(-327,12),(-354,23))
    line(c,ink,7,*fin)
    line(c,ivory,5,(-442,-210),(-404,-214),(-380,-214,-354,-191),(-245,-114))
    line(c,bone,24,(-414,-152),(-300,-71))
    line(c,ink,4,(-418,-136),(-318,-67))
    line(c,navy,4,(-423,-195),(-398,-195),(-337,-148))
    dot(c,ink,-413,-184,8)
    dot(c,red,-413,-184,4)
    fill(c,mid,(-392,65),(-434,169),(-421,181),(-208,85))
    line(c,steel,4,(-428,164),(-372,67))
    line(c,ink,10,(-416,171),(-217,84))
    fill(c,red,(-417,134),(-434,169),(-422,180),(-331,140))
    line(c,bone,6,(-434,169),(-416,138))
    for x,y in ((-345,-83),(-329,83)):
        capsule(c,x,y-38,215,70)
    line(c,ink,34,(-322,-92),(-252,-156),(-72,-172))
    line(c,steel,19,(-322,-92),(-252,-156),(-72,-172))
    line(c,ivory,4,(-318,-96),(-252,-165),(-72,-180))
    line(c,ink,12,(-315,-76),(-248,-136),(-90,-154))
    capsule(c,-231,-188,195,59)
    line(c,ink,16,(-347,111),(-298,145),(-225,145),(-174,128))
    line(c,'565C6D',9,(-347,111),(-298,145),(-225,145),(-174,128))
    # Heat-resistant petals around the exhaust.
    cone=((-480,-76),(-316,-34),(-260,-34),(-260,67),(-316,67),(-480,110),())
    fill(c,lin((-460,-76),(-460,111),'CCD6C7',steel,mid,navy,ink),*cone)
    line(c,ink,8,*cone)
    line(c,bone,5,(-470,-70),(-317,-31))
    for k in range(-3,4):
        line(c,ink,4,(-464,17+k*23),(-325,17+k*12))
        line(c,'737C85',2,(-464,19+k*23),(-325,19+k*12))
    for i in range(4):
        x=-407+28*i
        ry=77-i*7
        panel(c,ink,x-9,17-ry,18,ry*2,7)
        panel(c,lin((x,17-ry),(x,17+ry),bone,mid,navy),x-7,19-ry,9,ry*2-8,4)
    panel(c,lin((-468,-82),(-467,111),bone,'BA7763','5B3440',navy),-477,-82,33,198,7)
    line(c,ink,5,(-444,-77),(-444,108))
    panel(c,mid,-473,-76,23,186,5)
    for j in range(5):
        line(c,orange,7,(-473,-56+35*j),(-460,-56+35*j))
    oval(c,ink,-481,17,18,99)
    oval(c,'904541',-482,17,14,90)
    oval(c,'411D33',-487,17,10,85)
    # Main pressure vessel and split lower fairing.
    shape=((-293,-47),(-276,-109,-182,-180,-79,-188),
           (9,-196,108,-194,179,-172),(320,-145,391,-84,462,17),
           (506,80,446,136,354,171),(271,204,161,224,71,223),
           (-88,222,-194,162,-271,97),(-305,67,-309,1,-293,-47))
    fill(c,rad(244,-239,514,'FEF8DE','F5E0AC','DBA368','A55636','572F3A'),*shape)
    line(c,ink,8,*shape)
    c.save()
    c.clipPath(path(*shape),doAntiAlias=True)
    fill(c,lin((168,-180),(30,160),'FFCD54',orange,'ED601E','BA3D27'),
         (-360,-232),(15,-217),(-106,-41,-11,161),(-193,180),(-329,-20))
    fill(c,'162840',(-377,-33),(-286,72,-186,88),(-98,130,59,139),
         (303,165,441,102),(464,124),(306,255),(-331,241))
    fill(c,lin((132,213),(137,126),'23334E','8A5452','F98129'),
         (-58,165),(192,213,421,121),(382,165),(234,226,64,224),(-25,192))
    line(c,steel,4,(-79,163),(230,227,408,133))
    fill(c,'8E332E',(-238,-128),(-177,-172),(-134,-193),(-191,-67,-159,84),(-188,78))
    fill(c,bone,(-188,-159),(-169,-168),(-206,-54,-175,80),(-191,80))
    line(c,ink,3,(-129,-184),(-175,-49,-132,70))
    line(c,'613C33',4,(22,-194),(-44,-75,-11,59),(17,138))
    line(c,bone,4,(16,-192),(-50,-75,-17,59))
    line(c,'774835',3,(-28,-54),(68,-81))
    line(c,'A47041',4,(-295,-63),(-74,-103),(-48,-130))
    fill(c,'283348',(-267,-56),(-248,-91),(-190,-98),(-203,-67))
    for i in range(4): line(c,steel,3,(-252+11*i,-63-2*i),(-242+11*i,-83-2*i))
    # Sun-kissed highlights and subtle edge scuffs.
    line(c,ivory,16,(-272,-95),(-181,-200,-17,-183),(54,-183))
    line(c,'FFF8DF',7,(-190,-142),(-90,-176,-22,-170))
    line(c,'FFFACC',4,(-136,-147),(-95,-158,-82,-157))
    line(c,orange,7,(-288,-73),(-244,-131,-185,-148))
    line(c,'A06139',3,(357,-46),(443,44))
    for i in range(9):
        x=28+i*33
        rivet(c,x,201-((x-87)/40)**2)
    c.restore()
    # Forward nose cone and the light in its top face.
    fill(c,lin((421,-4),(427,117),'FFDE69','F39B2C','D34723','6E3234'),
         (324,73),(401,-52),(440,-27,466,20),(515,91,389,152),(345,154))
    line(c,ink,7,(400,-52),(449,-15,473,30),(508,91,390,152))
    line(c,ivory,7,(402,-48),(452,-10,468,29))
    line(c,'70372B',4,(401,-29),(454,23,446,73),(443,112,384,139))
    panel(c,navy,408,32,73,42,16)
    panel(c,steel,423,35,60,34,13)
    panel(c,ivory,451,37,33,29,12)
    line(c,ink,5,(410,78),(467,78))
    for k in range(3): line(c,ink,5,(389+13*k,105),(403+13*k,90))
    # Receiver fittings and rear support.
    panel(c,navy,-175,-208,97,37,8)
    panel(c,steel,-164,-215,64,11,3)
    for x in range(-153,-90,14): line(c,orange,5,(x,-202),(x,-191))
    line(c,ink,29,(-107,-92),(-64,-148),(46,-148))
    line(c,'A04525',21,(-107,-92),(-64,-148),(46,-148))
    line(c,orange,14,(-107,-95),(-64,-153),(46,-153))
    line(c,bone,3,(-107,-99),(-64,-159),(46,-159))
    # Cockpit cradle.
    dot(c,ink,198,-37,201)
    dot(c,lin((173,-235),(166,160),ivory,orange,'D4471D','8F382B','472538'),203,-44,195)
    dot(c,ink,205,-50,180)
    dot(c,lin((171,-222),(182,114),bone,steel,mid,navy),205,-50,174)
    dot(c,ink,205,-50,164)
    dot(c,rad(300,-96,218,'317C88','1B455D','111D37',ink),205,-50,157)
    line(c,ivory,6,(78,-169),(134,-231,231,-221),(306,-213,344,-147))
    line(c,'FEF5C7',3,(57,-179),(128,-260,257,-229))
    boltcircle(c,205,-50,171,16)
    # Pilot's seat and control desk.
    fill(c,navy,(61,-104),(132,-104),(168,41),(200,105),(107,75),(48,-5))
    line(c,'487080',15,(64,-87),(87,-39),(112,38),(140,59))
    line(c,'1C314C',8,(66,-88),(88,-39),(116,32))
    fill(c,ink,(240,63),(276,16),(327,-26),(359,-18),(327,56),(233,108))
    line(c,steel,6,(275,12),(323,-31),(347,-25))
    line(c,ice,4,(283,10),(302,-7))
    line(c,orange,4,(308,-12),(322,-24))
    line(c,ink,15,(269,53),(261,11))

@picture((-84,-84,172,172))
def _head(c):
    # Helmet, dark visor, reflected horizon, small ear receiver.
    dot(c,ink,0,0,74)
    dot(c,rad(25,-46,104,'FFFCE0',ivory,'EEC77C','9D6752',mid),0,0,69)
    fill(c,lin((38,-48),(43,49),'5896A7',navy,'071024','071024','164C63'),
         (0,-43),(24,-54,46,-54),(80,-37,89,7,62,38),(37,45,1,40),(-25,1,0,-43))
    line(c,'AD733C',8,(-2,-43),(23,-54,47,-54))
    line(c,orange,6,(1,42),(40,50,63,38))
    line(c,'A4FCFF',5,(20,-36),(64,-48,70,-6))
    line(c,'44899D',3,(21,22),(45,26,66,12))
    dot(c,ivory,29,-25,5)
    dot(c,ink,-33,4,26)
    dot(c,steel,-33,4,22)
    dot(c,navy,-33,4,17)
    dot(c,orange,-33,4,12)
    dot(c,bone,-33,4,6)
    line(c,ink,6,(-35,19),(-22,37),(14,40))
    line(c,'FFE8BC',3,(-35,19),(-22,37),(9,40))
    line(c,orange,7,(-36,-52),(-18,-62,4,-62))

@picture((40,-216,332,332))
def _glass(c):
    dot(c,lin((124,-147),(217,100),'2249DDE7','052B86A3','56417CAE'),205,-50,157)
    fill(c,lin((214,-186),(309,-90),'827EF3ED','0F7FDBFF'),
         (97,-152),(147,-222,252,-194),(309,-179,344,-115),(320,-97),
         (270,-167,185,-143),(129,-129))
    line(c,'D9DEFFFD',10,(192,-191),(290,-200,334,-119))
    line(c,'8B9AF6FF',5,(345,-92),(355,-53,345,-26))
    line(c,'7C7BCEDC',5,(70,-103),(61,-68,71,-21))
    oval(c,'DDFFFFF1',287,-142,13,8)
    dot(c,'CDFFFFFF',307,-122,4)
    fill(c,'3326C9C5',(332,19),(255,99,108,26),(166,105),(269,98))
    line(c,'807DF6EF',3,(140,76),(220,117,303,59))

@picture((-424,-64,860,268))
def _fairing(c):
    # Side fairing. Thin enamel highlights give way to the deep blue underside.
    b=((-323,-21),(-237,-61,-148,-52,-86,-18),
       (12,41,76,82,174,95),(258,108,330,86,397,74),
       (422,72,439,91,414,119),(374,164,202,201,77,188),
       (-60,175,-151,140,-245,112),(-314,93,-323,33,-323,-21))
    fill(c,lin((69,13),(24,171),'FFEBC7','F4D19B','CF9F72','734D49',mid),*b)
    line(c,ink,7,*b)
    c.save()
    c.clipPath(path(*b),doAntiAlias=True)
    fill(c,lin((100,26),(78,163),'FFBC3E','EE6921','BC391D','772938'),
         (-225,-76),(20,-51),(107,88),(64,119),(-20,136),(-112,147),(-299,67))
    fill(c,mid,(-258,74),(-37,128,85,143),(254,172,447,95),(367,180),(158,205),(-171,164))
    fill(c,navy,(-258,82),(122,218,418,126),(366,226),(-300,178))
    line(c,ivory,13,(-237,-50),(-108,-31,-69,-4),(66,94,184,103),(270,115,392,80))
    line(c,'663435',3,(104,94),(115,143))
    line(c,'663435',3,(315,97),(318,135))
    line(c,'F3BA7B',4,(361,95),(378,127))
    for x,y in [(123,113),(130,134),(294,109),(299,133),(354,95)]: rivet(c,x,y,2.5)
    # Small listening-wave emblem and hatch seams.
    panel(c,'724432',157,116,122,25,11)
    panel(c,ink,161,119,117,21,10)
    for x in range(175,269,12):panel(c,ice if x<218 else steel,x,124,7,10,2)
    for i in range(3): line(c,bone,5,(39+i*12,91),(46+i*12,115))
    c.restore()
    # Slender sculpted wing extending aft, with a signal mark.
    p=((-406,43),(-423,22,-401,8),(-288,-22,-198,-19),
       (-85,-21,-15,49,19,102),(-76,137,-222,103),(-342,80,-406,43))
    fill(c,lin((-104,-32),(-138,113),'FFE677','FFB933','FF821F','DE421D','982A25'),*p)
    line(c,ink,6,*p)
    c.save()
    c.clipPath(path(*p),doAntiAlias=True)
    fill(c,'7A2C31',(-440,41),(-204,94,-94,86),(30,70),(0,135),(-406,94))
    line(c,bone,32,(-241,-34),(-261,36,-205,107))
    line(c,'7A2C31',5,(-273,-16),(-297,53,-239,118))
    line(c,ivory,5,(-391,15),(-182,-44,-68,32))
    line(c,'913522',3,(-386,44),(-187,95,-69,94))
    c.restore()
    for x in range(-367,-285,17):
        line(c,ink,6,(x,23),(x+9,42))
        line(c,orange,2,(x-2,23),(x+7,41))
    dot(c,'822F28',-123,47,43)
    dot(c,ink,-121,44,39)
    dot(c,bone,-121,44,35)
    dot(c,'192E45',-121,44,30)
    for dx,h in [(-14,7),(-5,17),(4,11),(13,5)]:
        line(c,bone,5,(-121+dx,44-h),(-121+dx,44+h))
    for x,y in [(-211,5),(-192,74),(-75,88),(-59,49),(-319,0),(-383,22)]:
        rivet(c,x,y,2.4)
    panel(c,ink,-409,10,27,21,6)
    panel(c,'EE4722',-408,13,19,14,5)

@picture((-108,-128,152,152))
def _mast(c):
    line(c,ink,10,(0,0),(-35,-74))
    line(c,steel,6,(1,0),(-34,-75))
    line(c,ivory,3,(3,0),(-32,-75))
    panel(c,navy,-51,-84,31,19,4)
    line(c,navy,9,(-90,-69),(-30,-77),(26,-100))
    line(c,bone,5,(-90,-73),(-30,-83),(26,-104))
    line(c,mid,4,(-42,-77),(-57,-115))
    dot(c,ivory,-57,-115,6)
    dot(c,red,-92,-72,7)
    dot(c,orange,25,-104,4)
    dot(c,navy,0,0,16)
    dot(c,orange,0,0,10)
    dot(c,ink,0,0,6)

def _leg(c,g,x,y,side):
    c.save()
    c.translate(x,y-58*(1-g)**3)
    c.scale(side,1)
    h=342-y
    knee=(78-16*g,21+(h*.45-21)*g)
    foot=(32+36*g,32+(h-32)*g)
    for thickness,v in [(34,ink),(24,mid),(13,steel)]:
        line(c,v,thickness,(0,0),knee)
        line(c,v,thickness,(104,0),knee,foot)
    line(c,ivory,5,(108,0),(knee[0]+5,knee[1]))
    line(c,mid,18,(knee[0]-37,knee[1]-20),(foot[0]-19,foot[1]))
    line(c,'BB672D',11,(knee[0]-37,knee[1]-20),(foot[0]-19,foot[1]))
    line(c,orange,6,(knee[0]-34,knee[1]-20),(foot[0]-17,foot[1]))
    dot(c,ink,*knee,23)
    dot(c,'BD4721',*knee,17)
    dot(c,bone,*knee,10)
    dot(c,navy,*knee,6)
    c.translate(*foot)
    fill(c,orange,(-40,10),(-24,-11),(18,-15),(55,10))
    panel(c,ink,-45,4,108,14,4)
    line(c,steel,4,(-40,5),(57,5))
    c.restore()

_rng=random.Random(95)
_sparks=[(_rng.random(),_rng.uniform(-1,1),_rng.uniform(.7,1.5),_rng.uniform(-1,1)) for i in range(48)]

def _exhaust(c,t,p,w):
    c.save()
    c.translate(-480,17)
    mag=min(1,p*2.3)
    reach=(160+450*p)*mag
    plume=reach*(1+.023*sin(34*t)+.031*sin(21*t+1.7))
    glow(c,'F2491F',-plume*.47,0,1.12*plume,194*mag,.55*mag)
    glow(c,'F44F1C',-30,0,390*mag,226*mag,.86*mag)
    for j,(h,q,col) in enumerate([(86,1.18,['00FF3E38','33FF3829','A1FA6B1E','FFD748']),
                                   (64,1,['00FF722B','5CFF6923','F6FFB235','FFF99D']),
                                   (49,.70,['00FFD21A','FFEDA5','FFFFDB']),
                                   (31,.46,['2FFFBE38','FFFFE9','FFFFFF'])]):
        a=plume*q
        height=mag*h*(.84+.12*p)
        pts=[]
        for side in (-1,1):
            for k in (range(11) if side==-1 else reversed(range(11))):
                u=k/10
                v=39*t-20*u+3.5*j+side
                dy=sin(18*t-14*u)*u*9+side*height*((1-u)**.87)*(1+.25*u*sin(v)+.36*u*sin(1.67*v))
                pts.append((-u*a,dy))
        fill(c,lin((-a,0),(0,0),*col),*pts)
    if w>30:
        for j,(seed,b,speed,theta) in enumerate(_sparks):
            u=(seed+t*(.68+speed*1.3))%1
            y=(57*b+theta*119*u+6*sin(u*10+theta*8))*mag
            x=-reach*(u*1.2+.12*u*u)
            r=(4+4*speed)*mag*(1-u)
            if r<.5:continue
            v=['FFCA4A','FFE5B4','FF8931'][j%3]
            line(c,('%02X'%round(255*(1-u)))+v,r,(x,y),(x-u*reach*.092,y+theta*u*8))
    glow(c,'FFB537',-24,0,177*mag,168*mag,mag)
    glow(c,'FFA323',-3,0,470*mag,32*mag,.8*mag)
    glow(c,'FFEF73',0,0,73*mag,116*mag,mag)
    c.restore()

def ship(c,t,x,y,w,angle=0,power=1,gear=0,pilot=True):
    """Side view, width w. When deployed, feet touch y+.36w."""
    if w<=0:return
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(w*.001,w*.001)
    g=max(0.,min(1.,gear))
    if g>0:
        _leg(c,g,-132,113,-1)
        _leg(c,g,222,167,1)
    c.save()
    c.translate(-132,-206)
    c.rotate(-4+7*sin(1.6*t)+1.4*sin(4.5*t))
    _mast(c)
    pulse=max(0,cos(4.1*t))**16
    glow(c,'FF4921',-92,-72,58,alpha=.3+pulse)
    dot(c,ivory,-92,-72,4)
    c.restore()
    _frame(c)
    if pilot:
        # Breathing, little pitch changes and a loosely articulated gloved hand.
        c.save()
        c.translate(178,-54+2*sin(t*2.7))
        fill(c,red,(-46,47),(33,37),(56,80),(36,166),(-42,129),(-57,78))
        line(c,ink,45,(-23,74),(5,105),(78,76))
        line(c,orange,35,(-23,74),(5,105),(78,76))
        dot(c,ink,78,74,20)
        dot(c,bone,78,74,17)
        line(c,mid,12,(38,93),(29,75))
        line(c,ivory,7,(49,98),(38,71))
        line(c,mid,4,(84,72),(94,70))
        line(c,mid,4,(85,79),(93,78))
        line(c,ivory,9,(69,70),(80,59))
        line(c,mid,24,(-45,62),(40,61))
        line(c,ivory,12,(-44,58),(41,57))
        c.rotate(-4+6*sin(1.44*t)+3*cos(2.77*t))
        _head(c)
        c.restore()
    _glass(c)
    _fairing(c)
    if power>.001:
        _exhaust(c,t,power,w)
    glow(c,'7AFEFF',195,128,57,25,.44+.2*sin(t*2))
    glow(c,'FD4424',-402,20,52,37,.26+.79*pulse)
    glow(c,'FFD678',473,52,134,113,.69)
    glow(c,'FFF9CF',476,51,132+13*sin(t*2),8,.84)
    if w<150:
        glow(c,'FFF4AB',470,56,180,alpha=.65)
        glow(c,'1DDDEE',218,-70,143,alpha=.21)
    c.restore()
