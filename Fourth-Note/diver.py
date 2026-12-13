"""A weightless visitor. All dimensions in a local 1,000-unit figure frame.
No textures, fonts, or external geometry. The arm and legs use forward kinematics.
"""
from functools import lru_cache
from math import sin, cos, radians, pi
import re, skia

INK='0c1d30'
EDGE='163247'
DARK='19344a'
SHADE='31536a'
GLINT='7ca3ac'
PAPER='eee6cc'
AMBER='fc7531'
RUST='ae4230'
RED='692f33'

@lru_cache(maxsize=512)
def _outline(s):
    values=iter(re.findall(r'[MLQCZ]|-?\d*\.?\d+',s))
    p=skia.Path()
    for op in values:
        if op=='M': p.moveTo(float(next(values)),float(next(values)))
        elif op=='Q': p.quadTo(*(float(next(values)) for _ in range(4)))
        elif op=='C': p.cubicTo(*(float(next(values)) for _ in range(6)))
        elif op=='L': p.lineTo(float(next(values)),float(next(values)))
        elif op=='Z': p.close()
        else: raise ValueError((s,op))
    return p

@lru_cache(maxsize=1024)
def _color(col):
    return int(col,16) + (0xff000000 if len(col)==6 else 0) if isinstance(col,str) else col

def _blend(col1,col2,r):
    a,b = _color(col1),_color(col2)
    return sum(round(((a>>n)&255)*(1-r)+((b>>n)&255)*r)<<n for n in (0,8,16,24))

@lru_cache(maxsize=1024)
def _paint(col,w=0):
    p=skia.Paint(AntiAlias=True)
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if isinstance(col,skia.Shader): p.setShader(col)
    else: p.setColor(_color(col))
    return p

def _fade(x,y,r,color):
    col=_color(color)
    return skia.GradientShader.MakeRadial((x,y),r,[col, col&0xffffff])

@lru_cache(maxsize=160)
def _ramp(x1,y1,x2,y2,*cols):
    return skia.GradientShader.MakeLinear([(x1,y1),(x2,y2)],[_color(c) for c in cols])

class _Ink:
    def __init__(self,c,t,w,h):
        self.c=c
        self.t=t
        self.w=w
        self.h=h
        self.rim=_blend('affbf3','fff6b3',w)
        self.light=_blend('75e6ef','ffba50',w)
        self.paint=_blend('fff3db','ffefbd',w)
    def path(self,s,F,S=None,w=3):
        p=_outline(s) if isinstance(s,str) else s
        if F: self.c.drawPath(p,_paint(F))
        if S: self.c.drawPath(p,_paint(S,w))
    def line(self,s,S,w=3): self.path(s,None,S,w)
    def dot(self,x,y,r,F,S=None,w=3):
        if F: self.c.drawCircle(x,y,r,_paint(F))
        if S: self.c.drawCircle(x,y,r,_paint(S,w))
    def oval(self,x,y,rx,ry,F,S=None,w=3):
        rect=skia.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
        if F: self.c.drawOval(rect,_paint(F))
        if S: self.c.drawOval(rect,_paint(S,w))
    def box(self,x,y,width,height,r,F,S=None,w=3):
        rect=skia.Rect.MakeXYWH(x,y,width,height)
        if F: self.c.drawRoundRect(rect,r,r,_paint(F))
        if S: self.c.drawRoundRect(rect,r,r,_paint(S,w))
    def glow(self,x,y,r,f):
        if self.h>95: self.dot(x,y,r,_fade(x,y,r,f))

def _scarf(d):
    """Two pennants on the radio pack. Their roots stay fixed."""
    for k in range(2):
        a=skia.Path()
        b=skia.Path()
        edge=[]
        for j in range(27):
            u=j/26
            phase=3.4*pi*u-1.8*d.t-.45*k
            x=-116-u*(305-67*k)+4*u*sin(phase)
            y=318+u*(30+36*k-63*sin(d.t*.65)) + (6+20*u)*sin(phase) +11*k
            w=(14-7*k)*(1+.46*cos(phase*1.05))*(1-.28*u)
            if j: a.lineTo(x,y)
            else: a.moveTo(x,y); b.moveTo(x,y)
            b.lineTo(x,y)
            edge.append((x,y+w))
        for x,y in reversed(edge): a.lineTo(x,y)
        a.close()
        d.path(a,'e24c29' if k==0 else 'ad3531',INK,2.4)
        d.line(b,'ffb652' if k==0 else 'fc6f33',2.4)

def _pack(d):
    f,l,o,b=d.path,d.line,d.dot,d.box
    l('M-175 338L-191 184',INK,9)
    l('M-173 338L-189 186','618092',4)
    o(-191,184,7,INK)
    o(-191,184,4,'ff6236')
    if sin(d.t*4.1)>.7: d.glow(-191,184,30,'b5ff602b')
    b(-198,337,80,175,23,'28425a',INK,6)
    b(-210,355,45,118,21,'738697',INK,4)
    b(-214,384,43,54,6,AMBER,INK,5)
    b(-214,414,43,12,0,RUST)
    b(-207,394,19,9,1,PAPER)
    f('M-182 333L-153 302L-98 299L-58 335L-74 511L-99 533L-169 525L-186 506Z','6b8289',INK,7)
    f('M-179 333L-152 306L-98 303L-136 329L-139 510L-167 520L-180 503Z','2d495e')
    f('M-179 333L-152 306L-98 303L-131 335Z',PAPER)
    l('M-151 306L-99 303',d.rim,5)
    b(-164,339,38,147,15,'ddc6a0',INK,5)
    b(-158,352,19,67,6,'203852')
    for j in range(5): b(-154,357+j*12,11,5,2,d.light if j>0 else 'ff6831')
    b(-152,432,21,48,3,AMBER)
    for k in range(3):
        l(skia.Path().moveTo(-182,488+k*6).lineTo(-166,488+k*6),GLINT,2.6)
    l('M-168 506C-175 582 -95 604 -58 543',INK,19)
    l('M-168 506C-175 582 -95 604 -58 543','416075',11)
    l('M-164 506C-173 577 -94 600 -57 542','e59656',3)

def _leg(d,far):
    c=d.c
    f,l,o,b=d.path,d.line,d.dot,d.box
    thigh=(-30+9*sin(d.t*.95+.34)) if far else (14+7*sin(d.t*1.02))
    shin=(39+14*cos(d.t*.95+.2)) if far else (28+10*sin(.95*d.t-1.8))
    c.save()
    c.translate(44 if far else -31,553)
    c.rotate(thigh)
    shadow='25394d' if far else '456075'
    suit='a39484' if far else 'e8e0c6'
    bright='dec197' if far else d.paint
    orange='ad4830' if far else AMBER
    o(0,0,51,DARK,INK,5)
    f('M-43 -3Q-56 16 -46 41L-48 63L-43 102L-46 136Q-37 172 -27 190L33 190L43 161L49 125L45 107Q58 76 46 38L42 7L6 -1Z',suit,INK,6)
    f('M-40 0L-3 8Q-24 39 5 60L-18 59L3 80L-5 100L8 136L-13 138L19 163L26 190L-25 190L-42 144L-40 108L-43 90L-41 62L-44 34Z',shadow)
    f('M-46 41Q-4 56 48 44L50 67Q9 79 -46 64Z',DARK,INK,3)
    f('M-45 53L-47 97Q-45 108 -35 109L-4 112L1 58Z',orange,INK,4)
    l('M-41 66L-8 71',bright,4)
    l('M41 13Q51 35 46 46M46 73L42 102L46 125',d.rim,4)
    f('M-43 130Q-23 151 41 135L35 157L-14 168L-38 153Z',DARK,INK,3)
    l('M40 110L15 120L40 119',shadow,3)
    c.translate(0,181)
    c.rotate(shin)
    o(0,0,43,DARK,INK,6)
    f('M-37 17L-41 51L-36 85L-42 111L-33 146L-33 181L34 183L38 137L33 107L44 83L41 46L34 17Z',suit,INK,6)
    f('M-34 19L-3 28L5 71L-20 79L13 117L-9 132L3 171L-30 179L-31 138L-38 110L-31 85L-38 58Z',shadow)
    f('M-37 39L42 39L43 70L-37 73Z',orange,INK,4)
    f('M-36 40L-6 40L-1 71L-35 72Z',RED if far else RUST)
    l('M-37 52L41 53',bright,5)
    l('M39 70L41 82L30 107L35 133',d.rim,4)
    f('M-40 97L-9 104L-8 144L-33 137Z',DARK,INK,3)
    l('M-32 114L-14 115M-32 122L-14 123',GLINT,3)
    b(-38,144,77,28,6,DARK,INK,4)
    l('M-33 153L33 153',GLINT,3)
    f('M8 -38Q41 -44 48 -26L52 11Q50 34 24 36L7 21Z',bright,INK,5)
    o(-4,1,27,shadow,INK,4)
    o(-4,1,18,DARK,INK,3)
    o(-4,1,10,orange,INK,3)
    c.translate(0,178)
    c.rotate(-18+10*sin(d.t*.74+(1 if far else 0)))
    f('M-36 -8L35 -9L42 17L83 38Q98 50 93 72L-41 72L-42 21Z',DARK,INK,6)
    f('M2 -4L31 -6L38 21L65 36L55 55L8 47L-24 14Z',shadow)
    f('M59 34L84 39Q93 51 90 61L55 58Z',suit,INK,3)
    l('M35 18L57 30L81 37',d.rim,4)
    b(-45,56,143,23,5,INK)
    l('M-39 60L91 61',GLINT,3)
    for j in range(7): b(-38+19*j,70,12,9,1,shadow)
    b(-43,6,76,13,3,orange,INK,3)
    c.restore()

def _suit(d):
    f,l,o,b=d.path,d.line,d.dot,d.box
    f('M-100 332Q-82 290 -40 283L64 298Q109 344 109 414L91 457L93 496L83 565L50 573L4 593L-88 573L-98 500L-109 374Z',PAPER,INK,7)
    f('M-93 330L-36 299L69 302L88 345L29 435L14 469L41 504L15 559L60 570L6 588L-84 570L-92 491Z',SHADE)
    f('M-75 326L-12 286L69 301L91 341L108 382L83 417L1 402Z',AMBER,INK,4)
    f('M33 435L34 344L66 337L83 389L81 439Z',RUST,INK)
    f('M41 417L44 354L97 341L122 363L124 430L51 445Z',DARK,INK,5)
    f('M78 368L103 353L119 365L120 424L85 432Z','567080',INK,3)
    f('M82 366L104 351L119 364L98 375Z',PAPER)
    f('M100 378L119 368L119 390L99 399Z',INK)
    l('M104 382L117 375',d.light,5)
    l('M103 389L116 382',d.rim,2)
    for i in range(3): o(90+i*10,413-i*3,3.3,d.rim if i%2 else AMBER)
    f('M-53 455Q0 488 96 463L95 506Q41 517 -66 501Z',DARK,INK,5)
    f('M60 473L95 465L96 497L61 505Z','d47c3d',INK,4)
    b(16,474,34,32,6,'af9d7c',INK,4)
    b(24,478,17,17,3,DARK)
    f('M31 511L88 510L77 559L28 570L14 549Z',AMBER,INK,4)
    l('M37 518L80 516L76 534L42 545L33 539Z',PAPER,3)
    f('M-75 505L-16 511L-14 559L-31 571L-82 556Z',SHADE,INK,4)
    l('M-24 518L-32 544L-65 535',GLINT,3)
    l('M-92 411C-108 477 -2 496 57 432',INK,23)
    l('M-92 411C-108 477 -2 496 57 432','a57747',14)
    l('M-88 411C-106 475 -2 491 57 429','f5c769',4)
    for x,y in [(57,429),(-89,417)]:
        o(x,y,13,GLINT,INK,4)
        o(x,y,7,DARK,INK)
    f('M-92 257Q-13 274 89 258L90 309Q16 351 -94 312Z',DARK,INK,6)
    l('M-85 296Q-16 335 88 296',GLINT,7)
    l('M-89 288Q-12 323 85 287',INK,6)

def _arm(t,reach):
    a=(61+10*sin(1.1*t))*(1-reach)+14*reach
    b=(-5+10*sin(t*1.1-.45))*(1-reach)-24*reach
    g=(8+13*sin(t*1.1-1.0))*(1-reach)-11*reach
    return a,b,g

def tip(t,x,y,h,angle=0,reach=0):
    """Return the lit index fingertip position in canvas space."""
    a,b,g=_arm(t,reach)
    f=(120+5*reach,(1-reach)*12)
    u=-52+165*cos(radians(a))+158*cos(radians(b))+f[0]*cos(radians(g))-f[1]*sin(radians(g))
    v=-151+165*sin(radians(a))+158*sin(radians(b))+f[0]*sin(radians(g))+f[1]*cos(radians(g))
    C,S=cos(radians(angle))*h*.001,sin(radians(angle))*h*.001
    return (x+u*C-v*S,y+u*S+v*C)

def _hand(d,far,r):
    f,l,o,b=d.path,d.line,d.dot,d.box
    # Wrist faces +x. Splayed fingers curl in order from little to index.
    c=d.c
    color='75878a' if far else 'eee9cf'
    base='354e60' if far else '668192'
    for i in (3,2,1):
        c.save()
        c.translate(60-i*5,i*10-12)
        c.rotate(5+i*6+23*(1-r))
        b(-6,-9,37,18,8,color,INK,3.3)
        c.translate(24,0)
        c.rotate(6+i*7+22*(1-r))
        b(-4,-8,31-i*2,17,8,base,INK,3)
        l('M4 -5L12 -5',color,2.8)
        c.restore()
    f('M15 -11Q28 -25 49 -39L62 -40Q74 -36 67 -27L54 -20L43 -3Z',color,INK,4)
    # Flex the index a little in flight, with a straight final line to the lamp.
    tipx=92 if far else 120+5*r
    tipy=16 if far else 12*(1-r)
    p=skia.Path().moveTo(43,-17).quadTo(63,-21,85,-14).lineTo(tipx-9,tipy-9)
    p.cubicTo(tipx+3,tipy-8,tipx+3,tipy+9,tipx-10,tipy+9)
    p.lineTo(79,6).lineTo(53,7).close()
    f(p,color,INK,3.6)
    p=skia.Path().moveTo(82,-11).lineTo(tipx-9,tipy-6).quadTo(tipx-3,tipy-4,tipx-2,tipy)
    l(p,d.rim,3.5)
    if not far: l('M85 -12L80 4M100 -7L96 4',base,2.6)
    f('M-6 -23L36 -26Q54 -28 63 -16L58 20Q33 35 -3 22Z',color,INK,4)
    f('M-1 12L26 18L54 8L58 21Q26 32 -3 19Z',base)
    f('M9 -15L36 -18L44 -1L14 10Z',base,INK,3)
    l('M16 -11L32 -13',d.rim,3)
    if not far:
        l('M7 -21L39 -24L57 -19',d.rim,3)
        if d.w>.02: d.glow(tipx,tipy,44,_blend('00ffdf85','ebffaf4c',d.w))
    b(-11,-28,18,55,6,DARK,INK,4)
    l('M1 -22L1 20',GLINT,3)

def _sleeve(d,r,far):
    c=d.c
    a,b,g=_arm(d.t,r)
    if far:
        a=89+5*sin(d.t*.91)-7*r
        b=38+5*sin(d.t*.91-.86)-14*r
        g=b+12+4*sin(d.t*.91-.6)
    c.save()
    c.translate(69 if far else -52,345 if far else 349)
    if far: c.scale(.87,1.0)
    c.rotate(a)
    f,l,o,q=d.path,d.line,d.dot,d.box
    color='839496' if far else PAPER
    bright='95a29f' if far else d.paint
    shade='233a4e' if far else '607984'
    orange=RUST if far else AMBER
    f('M24 -39L61 -47L88 -40L108 -43L127 -35L138 -43L168 -30L166 38L126 35L116 42L97 38L87 44L36 43Z',color,INK,5)
    f('M38 7L70 7L89 28L111 17L104 30L126 13L154 17L165 34L121 32L115 39L96 34L86 41L39 38Z',shade)
    f('M55 -44L80 -42L82 42L52 43Z',DARK,INK,3)
    l('M70 -39L69 7',GLINT,4)
    l('M107 -39L125 -33L108 -9M136 -36L129 -15',shade,3)
    f('M-44 -6Q-45 -50 2 -58L43 -55Q59 -52 59 -35L54 42Q39 62 -2 54Q-49 48 -44 -6Z',orange,INK,6)
    f('M-40 -9C-12 11 29 29 54 8L51 41Q39 60 -3 50Q-42 44 -40 -9Z',RED if far else RUST)
    l('M-26 -40Q-1 -64 43 -51L54 -41',bright,6)
    o(6,0,29,DARK,INK,4)
    o(6,0,23,INK,GLINT,2)
    f('M-9 6L14 -18L7 0L23 1L0 20L5 5Z',d.paint)
    o(-6,-9,3,AMBER)
    for k in range(3): q(41,-22+9*k,9,4,1,bright)
    c.translate(165,0)
    c.rotate(b-a)
    o(0,0,40,DARK,INK,5)
    f('M13 -33L44 -43L73 -40L89 -35L119 -37L132 -25L135 27L111 36L97 33L65 43L38 38L16 34Z',color,INK,5)
    f('M15 -3L57 12L76 1L70 18L95 10L133 6L131 24L109 33L99 29L65 40L39 36L18 32Z',shade)
    f('M95 -34L116 -35L119 31L98 31Z',orange,INK,3)
    l('M24 -30L19 -6M41 -39L60 -5L60 -22',shade,3)
    if not far:
        q(29,-50,57,29,6,DARK,INK,3)
        q(37,-45,36,16,3,INK)
        l('M41 -39L49 -39M56 -39L62 -39',d.light,3)
        q(29,-22,57,6,2,shade,INK,2)
        l('M35 -49L80 -49M87 -32L116 -34',d.rim,4)
        l('M32 19L49 23M40 26L45 27',DARK,3)
    q(119,-36,35,72,9,DARK,INK,4)
    q(128,-37,14,74,4,orange,INK,3)
    l('M130 -33L138 -34',d.rim,4)
    o(-5,2,29,shade,INK,4)
    o(-5,2,20,DARK,INK,2)
    o(-5,2,12,orange,INK,3)
    c.translate(158,0)
    c.rotate(g-b)
    _hand(d,far,r)
    c.restore()

def _glass(d):
    c=d.c
    f,l,o,e=d.path,d.line,d.dot,d.oval
    w=d.w
    cx=89+9*sin(d.t*.92)+30*w
    cy=136+7*sin(d.t*.53)
    shape='M4 62C30 22 111 25 149 63C196 109 198 203 138 249Q91 285 34 255C-22 221 -33 116 4 62Z'
    f(shape,_ramp(81,31,70,276,
        _blend('19536d','74342c',w),_blend('0d2e47','4c2227',w),
        _blend('08162c','2d1926',w),_blend('122b43','4f252d',w),_blend('1e5d6d','99472e',w)))
    c.save()
    c.clipPath(_outline(shape),True)
    # Inner shadow and caustics on the curved crystal
    f('M-7 146Q3 27 143 72L152 22L-19 35Z','7812263e')
    f('M-26 158Q28 235 193 151L181 193Q98 239 -23 190Z',_blend('272e9ea9','45ff6f2f',w))
    f('M-20 164C22 188 139 189 201 115L177 147C130 193 21 200 -20 164Z',_blend('2856d6df','34ffa349',w))
    d.glow(cx,cy,117,_blend('5416c4d4','b8ff7428',w))
    if d.h>150:
        c.save()
        c.translate(cx,cy)
        c.rotate(-11+4*sin(d.t*.72))
        c.scale(.72+.1*w,1)
        for i in range(3):
            r=(32+i*14)+3*cos(d.t*1.25+i)
            o(0,0,r,None,_blend('434ec6d3','95ffde78',w),.65+i*.23)
            for j in range(5):
                a=(.14+.08*i)*d.t*(1 if i%2 else -1)+j*2*pi/5
                x,y=r*cos(a),r*sin(a)
                o(x,y,1.1 if j==0 else .8,d.rim)
                if j==0: d.glow(x,y,6,d.light)
        for i in range(8):
            a=i*pi*.25+.17*d.t
            r=50
            l(skia.Path().moveTo(r*cos(a),r*sin(a)).lineTo((r+10)*cos(a),(r+10)*sin(a)),_blend('4542c4ce','66ffb25e',w),1)
        f('M0 -11L5 0L0 11L-5 0Z',d.rim)
        o(0,0,14,None,d.light,1.1)
        d.glow(0,0,32,d.light)
        c.restore()
    if d.h>340:
        for i in range(55):
            x=(i*53.819+2.7*sin(d.t*.7))%210-20
            y=(i*i*7.16+1.3*cos(d.t*.3))%222+45
            o(x,y,.25+.45*(1+sin(d.t*1.3+i))*.5,_blend('9a78ebec','daffe3a5',w))
    if w>.001:
        d.glow(cx,cy,101,_blend('00ffaa32','dfffba47',w))
        d.glow(cx,cy,37,_blend('00fff9b8','fffdf9b8',w))
        e(cx,cy,112,1.3,_blend('00ffea97','a3ffea97',w))
        e(cx,cy,1.2,51,_blend('00ffea97','a3ffea97',w))
        o(cx,cy,6*w,'fffad3')
    # Double glints and slanted reflections
    f('M150 54C194 99 210 204 113 260L105 249C164 213 192 156 150 54Z',_blend('554df2ed','65ffde6c',w))
    f('M9 85C43 45 87 43 135 65Q77 50 39 86L20 155L3 142Z',_blend('452bbcc3','6cffa755',w))
    f('M22 73L38 66L13 150L6 145Z','37d6f8e9')
    f('M44 65L55 61L31 137L26 137Z','28d6f8e9')
    f('M-22 166L-9 146L16 225L93 270L-11 260Z','480c1c2a')
    l('M99 259Q134 247 154 214',d.light,2.8)
    l('M11 78C26 51 79 34 131 58',_blend('a9abf4e6','b9ffcc78',w),3)
    l('M22 72Q31 61 52 56','fff9de',4)
    l('M169 104Q175 118 175 140',d.rim,2.5)
    f('M175 93L163 159L167 163L182 124Z','87fff6dc')
    o(144,77,4,'e0fff3e6')
    o(150,85,1.6,'d6fff3e6')
    c.restore()
    l(shape,INK,3.2)

def _helmet(d):
    f,l,o,b,e=d.path,d.line,d.dot,d.box,d.oval
    c=d.c
    # Pressure shell and crown
    o(25,157,154,_ramp(-71,236,83,20,'37607a','b5b8ac','f9eacc',d.paint),INK,7)
    f('M-129 164C-137 62 -36 -22 72 13C-29 7 -96 62 -96 154Z',PAPER)
    f('M-100 67Q-64 23 9 11L52 7L14 30Q-55 77 -52 136L-95 133Q-92 92 -56 51Z',AMBER)
    f('M-121 105Q-75 22 16 14L-24 39L-64 90L-82 121Z',RUST)
    l('M-119 105Q-68 9 32 7',d.rim,5)
    f('M-114 183L-74 155L2 241L115 272Q74 312 0 304C-60 296 -111 240 -114 183Z','597285')
    f('M-112 199Q-65 255 23 263L72 294L8 293Q-71 290 -112 199Z','819599')
    l('M-76 249Q-11 321 96 286',EDGE,4)
    f('M-15 234Q28 276 99 264L140 254L142 273L85 303L24 292L-22 261Z',PAPER,INK,4)
    l('M25 281L78 289L124 273',SHADE,3)
    b(-6,261,28,16,3,DARK,INK,3)
    for i in range(3): b(i*7,264,4,9,1,GLINT)
    # Thick rubber gasket, narrow metal lip
    f('M-12 49C33 -2 125 15 162 63C208 123 201 216 145 260Q81 306 17 262C-38 227 -61 107 -12 49Z',DARK,INK,6)
    f('M-3 55C40 8 115 18 158 64C204 118 197 210 142 254Q90 294 26 261C-31 225 -47 114 -3 55Z','416579',GLINT,3)
    l('M-11 51C39 -1 130 17 163 68',PAPER,6)
    l('M116 33C184 64 207 153 165 223',d.rim,4)
    l('M-15 56Q-39 88 -31 161',INK,4)
    _glass(d)
    # Hinge and ear radio assembly
    f('M-116 115L-48 94L-12 125L-4 188L-42 222L-113 226Z',SHADE,INK,4)
    e(-89,160,57,67,'36526b',INK,6)
    e(-98,158,51,63,'973833',INK,4)
    e(-101,155,48,61,AMBER,INK,4)
    e(-104,156,40,51,_ramp(-117,196,-85,126,'48667b','cfccb9',d.paint),INK,3)
    e(-105,156,29,37,DARK,INK,3)
    e(-105,156,21,28,'496278',GLINT,2)
    e(-106,156,13,18,'193647',INK,3)
    e(-107,156,7,10,d.light)
    l('M-137 115Q-104 72 -72 111',d.rim,4)
    l('M-114 135Q-106 127 -97 134',PAPER,2.5)
    for i in range(8):
        a=i*pi/4+.12
        o(-104+cos(a)*34,156+sin(a)*44,2.5,INK)
        o(-104+cos(a)*34+.4,155+sin(a)*44,1.1,d.paint)
    f('M-48 126L-31 114L-16 127L-11 165L-22 184L-40 184Z',PAPER,INK,4)
    b(-35,131,12,38,5,DARK,INK,2)
    b(-32,134,6,20,3,d.light)
    for i in range(3): b(-123+i*10,211+i*2,6,7,2,DARK)
    # Trim tabs at brow, tiny running lights at lower edge
    f('M3 32L39 14L82 16L87 29Q47 24 19 44Z',AMBER,INK,3)
    l('M20 29L43 19L78 21',d.paint,3)
    f('M145 255L164 232L170 239L151 265L129 278L124 268Z',AMBER,INK,3)
    l('M136 269L155 253',d.rim,3.5)
    o(100,281,3.8,INK)
    o(100,281,2,d.light)
    if d.h>280:
        for j in range(6):
            l(skia.Path().moveTo(-50+j*3,237+j*2).lineTo(-57+j*3,247+j*2),DARK,2)
        for j in range(4):
            o(-21+j*8,59-j*6,1.3,GLINT)
        l('M-83 89Q-65 49 -2 19',EDGE,1.8)
        l('M-123 198C-140 238 -111 275 -83 294',INK,10)
        l('M-123 198C-140 238 -111 275 -83 294','7a9294',4)
        l('M-120 200C-135 237 -111 272 -87 287',PAPER,1.5)
    d.glow(162,70,52,_blend('3169ffff','8fffb738',d.w))

def diver(c,t,x,y,h,angle=0,reach=0,warm=0):
    """Draw the visitor on a Skia canvas and return the index fingertip (x,y).
    h is nominal height. Positive angle rotates clockwise in degrees.
    reach and warm are interpolants in [0,1] for arm extension and reflected light.
    """
    r=max(0,min(1,reach))
    d=_Ink(c,t,max(0,min(1,warm)),h)
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(h*.001,h*.001)
    c.translate(0,-500)
    _scarf(d)
    _pack(d)
    _leg(d,True)
    _leg(d,False)
    _sleeve(d,r,True)
    _suit(d)
    _helmet(d)
    _sleeve(d,r,False)
    c.restore()
    return tip(t,x,y,h,angle,r)
