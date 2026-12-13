"""Three pieces of sound, seen from the shores of a vanished sea.

memory(canvas, seconds), 0..18, in a 1600x900 logical coordinate system.
All scenery, characters, wave patterns and movement are generated here.
"""
import functools
import math
import random
from math import cos, sin, atan2, exp, pi, sqrt, tau
import numpy as np
import skia

cache = functools.cache
P = skia.Path
rect = skia.Rect.MakeXYWH
sampling = skia.SamplingOptions(skia.FilterMode.kLinear)
rgb = skia.ColorType.kRGBA_8888_ColorType


def sat(a):
    return min(1., max(0., a))


def curve(a):
    a = sat(a)
    return a * a * (3 - 2 * a)


def col(v, a=1.):
    return (v & 0xffffff) | (int(255 * sat(a)) << 24)


@functools.lru_cache(3000)
def _brush(color, thickness):
    p = skia.Paint(AntiAlias=True, Color=color)
    if thickness:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(thickness)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def brush(v, a=1., w=0):
    return _brush(col(v, a), w)


def oval(c, x, y, w, h, v, a=1., stroke=0):
    c.drawOval(rect(x-w, y-h, 2*w, 2*h), brush(v, a, stroke))


def grad(a, b, colors, steps=None):
    sh = skia.GradientShader.MakeLinear([a, b], colors, steps)
    return skia.Paint(AntiAlias=True, Shader=sh)


@functools.lru_cache(24)
def _halo(v):
    s=skia.Surface(580,580)
    _shade(s.getCanvas(), 290,290,290,v)
    return s.makeImageSnapshot()


@functools.lru_cache(512)
def _alpha(a,plus):
    p=skia.Paint(Alpha=a)
    if plus:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p


def glow(c, x, y, r, v, strength=1., sy=1., plus=False):
    if r>29 and not plus:
        c.drawImageRect(_halo(v),rect(x-r,y-r*sy,2*r,2*r*sy),sampling,
            _alpha(int(sat(strength)*255),plus))
        return
    _shade(c,x,y,r,v,strength,sy,plus)


def _shade(c, x, y, r, v, strength=1., sy=1., plus=False):
    c.save()
    c.translate(x, y)
    c.scale(1, sy)
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((0, 0), r,
        [col(v, strength*f) for f in (1,.62,.25,.065,0)],
        [0,.15,.38,.7,1]))
    if plus:
        p.setBlendMode(skia.BlendMode.kPlus)
    c.drawRect(rect(-r,-r,r*2,r*2), p)
    c.restore()


def image(a):
    s = skia.Surface(a.shape[1],a.shape[0])
    s.getCanvas().drawImage(skia.Image.fromarray(np.uint8(np.clip(a,0,255)),colorType=rgb),0,0)
    return s.makeImageSnapshot()


def noise(rng, h, w, ny, nx):
    # Bicubic value noise with a different seed at each octave.
    n = rng.standard_normal((ny + 2, nx + 2), dtype=np.float32)
    def stretch(v, count):
        t = np.linspace(0, v.shape[0]-2, count, endpoint=False, dtype=np.float32)
        j = np.int32(t)
        t = (t - j.astype(np.float32))[:, None]
        f = t * t * (3 - 2*t)
        return v[j] + (v[j+1]-v[j])*f
    return stretch(stretch(n, h).T, w).T


@cache
def clouds(k, plane):
    # Paint clouds in four tones with irregular, finely broken edges.
    h, w = 770, 2200
    rng = np.random.default_rng(1337+[[51,41],[8,31],[12,29]][k][plane])
    y, x = np.mgrid[0:h,0:w].astype(np.float32)
    y /= h
    x /= w
    n = np.zeros((h,w), np.float32)
    for j in range(7):
        a = 2**j
        n += noise(rng,h,w, (8 if plane else 17)*a, 12*a) * .62**j
    # Far ribbons drift behind the luminous cumulus bank.
    if plane == 0:
        n += 0.8*np.sin(14*y + 4*x) - .7 - 3.5*(1-y) + 1.2*k
        n += 1.25 * np.cos(38*y + 6*x)
        n -= (0 if k != 2 else 1.25)
    else:
        n += 4.6*(y-1.08) + 20*(x-.51)**2
        n -= 2.2*np.exp(-((x-.54)/.15)**2)
        n += 1.25 * np.sin(y * 14 + 3 * x + 1)
        if k == 0:
            n += 2.1
        if k == 2:
            n -= 1.65
    # Light leaks over cloud tops in a direction determined by the sun.
    offset = np.where(x < .57, -1, 1)
    rim = np.maximum(np.roll(n,8,0)-.2,np.minimum(n,np.roll(n,2,0)))
    rim = np.minimum(rim, np.where(offset<0,np.roll(n,-12,1),np.roll(n,12,1)))
    index = (n > .14).astype('int8') + (n > .5) + (n > 1) + (n > 1.8)
    index = np.where((rim<0)&(n<.8),0,index)
    palette = np.float32([
        [[153,230,225],[125,202,207],[88,175,192],[53,139,168],[38,103,139]],
        [[255,242,193],[255,203,154],[245,150,128],[191,115,133],[142,94,137]],
        [[255,235,147],[255,167,111],[227,105,96],[162,73,100],[116,66,97]]
    ][k])[index]
    rgba = np.empty((h,w,4), np.float32)
    # Atmospheric perspective at cloud base.
    sky = np.float32([[249,206,165],[255,224,169],[255,192,107]][k])
    haze = np.clip(y-.53, 0, 1)**1.5*2
    rgba[:,:,:3] = palette + (sky - palette)*haze[:,:,None]
    rgba[:,:,3] = np.clip(0.4+n*9, 0, 1) * (112 if plane==0 else 223)
    return image(rgba)


def planet(c, x, y, r):
    c.save()
    c.translate(x,y)
    c.rotate(-23)
    rng = random.Random(862)
    rings = [(1.45,.042,.2),(1.52,.025,.35),(1.61,.08,.27),
             (1.79,.13,.22),(1.95,.025,.3),(2.01,.007,.65)]
    for i in range(16):
        rings.append((rng.uniform(1.43,1.92),.003,rng.uniform(.3,.65)))
    ink = 0xfff1c9
    for p,d,a in rings:
        c.save()
        c.scale(1,.21)
        c.drawArc(rect(-p*r,-p*r,2*p*r,2*p*r),180,180,False,brush(ink,a,d*r))
        c.restore()
    c.save()
    c.clipPath(P().addCircle(0,0,r), doAntiAlias=True)
    c.drawCircle(0,0,r,grad((-r,-r),(r,r),[col(0x224479),col(0x487dae),col(0xe3b9b1)]))
    for j in range(100):
        u = rng.uniform(-1,1)
        c.drawArc(rect(-1.6*r,(u-.3)*r,3.2*r,.6*r),0,180,False,
                  brush(0xffefd5,rng.uniform(.016,.065),r*rng.uniform(.001,.045)))
    c.drawCircle(-.091*r,-.085*r,1.057*r,brush(0x4772a1,.2))
    c.drawCircle(0,0,r,skia.Paint(Shader=skia.GradientShader.MakeRadial((0,0),r,
        [col(0xffdba4,0),col(0xffdba4,.28),col(0xfff3d2,.9)],[.74,.99,1])))
    c.restore()
    for p,d,a in rings:
        c.save()
        c.scale(1,.21)
        c.drawArc(rect(-p*r,-p*r,2*p*r,2*p*r),0,180,False,brush(ink,a*1.45,d*r))
        c.restore()
    c.restore()


@cache
def sky(k):
    surface = skia.Surface(2200,1000)
    c = surface.getCanvas()
    hues = [(0x133054,0x18668a,0x44a1b3,0x9adbd4,0xffdbb7),
            (0x122446,0x225485,0x47a6be,0xf4bab2,0xffdc9b),
            (0x203666,0x745186,0xdc6870,0xff9a63,0xffdb77)][k]
    c.drawRect(rect(0,0,2200,1000), grad((0,180),(0,1000),[col(v) for v in hues]))
    rng = random.Random(281)
    for j in range(400):
        x,y = rng.uniform(0,2200), rng.uniform(0,820)
        size = rng.uniform(.35,1.65)
        c.drawCircle(x,y,size,brush(0xfff6dd,(1-y/840)*rng.uniform(.5,1)))
        if j%15==0:
            glow(c,x,y,10,0x82ffff,.4)
    if k == 1:
        planet(c,802,421,299)
    if k == 2:
        planet(c,816,110,309)
    c.drawImage(clouds(k,0),0,230)
    glow(c,1370 if k else 1090,890,935,0xffac81,.35 if k else .14,1,True)
    return surface.makeImageSnapshot()


@cache
def hill(k,layer):
    s = skia.Surface(2400,420)
    c = s.getCanvas()
    rng = random.Random(278+k+layer*609)
    hues = [[0x58879a,0x245e74,0x133653],[0xc3858f,0x6b567a,0x373c62],
            [0xd57264,0x8c425f,0x462f50]][k]
    p = P().moveTo(0,421)
    a = 0
    for x in range(0,2402,2):
        envelope = max(0, abs((x-1410)/1250)-.14-layer*.16)
        a = .938*a + rng.uniform(-2.2,2.2)
        y = (30+layer*12 + a + 13*sin(x*.017+layer*2) + 24*cos(.024*x-layer*4)
            + 26*sin(.056*x+layer) + 12*sin(x*.103) + 35*sin(x*.005+layer))
        y = max(0, y * envelope * (1+layer*.78) + 9*(2-layer)*sin(x*.007)**2*sin(x*.034+layer)**2)
        p.lineTo(x,420-y)
    p.lineTo(2400,421).close()
    c.drawPath(p,brush(hues[layer]))
    for i in range(22):
        xx = rng.choice([rng.uniform(0,1170),rng.uniform(1650,2400)])
        h = (abs(xx-1410)/1350)**2 * rng.uniform(45,390) * (1.3 - .27*layer)
        w = h*rng.uniform(.15,.52)
        p = P().moveTo(xx-1.8*w,420).lineTo(xx-.71*w,420-h*.29)
        p.lineTo(xx-.32*w,420-h*.93).lineTo(xx-.05*w,420-h)
        p.lineTo(xx+.27*w,420-h*.86).lineTo(xx+1.4*w,420).close()
        c.drawPath(p, brush(hues[layer]))
        c.drawPath(P().moveTo(xx-.04*w,420-h).lineTo(xx+.27*w,420-h*.86)
                   .lineTo(xx+.8*w,420-.32*h).close(),brush(0xffc481,.21))
    return s.makeImageSnapshot()


@cache
def sea(k):
    # A perspective-compressed wave field. Ridges and sky reflections
    # are quantised like hand-selected flat tones in an animation cel.
    rng = np.random.default_rng(662)
    h,w=1100,2000
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    y/=h
    n = np.zeros((h,w),np.float32)
    for j in range(6):
        n += noise(rng,h,w,48*2**j,8*2**j) * .59**j
    n += .4*np.sin(y*153 + 3*np.sin(x*.008) + n*.6)
    near = np.float32([[6,32,60],[15,53,90],[26,25,58]][k])
    far = np.float32([[91,181,188],[255,180,137],[255,135,84]][k])
    tint = np.float32([[124,218,213],[220,192,185],[255,145,83]][k])
    shear=np.sqrt(np.clip(y*1.23,0,1))
    if k==2: shear = np.minimum(1,1.25*shear)
    sheen = np.where(n > 1.3, .18, np.where(n > .34, .08,np.where(n<-.7,-.14,0)))
    d = 190 + 180*y
    reflection = np.exp(-((x-(1220 if k else 1030) + n*34)/d)**2)
    skycolor = np.float32([[244,239,203],[255,242,182],[255,189,86]][k])
    rgba = np.empty((h,w,4),np.float32)
    rgba[:,:,:3] = far + (near-far)*shear[:,:,None] + tint*sheen[:,:,None] * (1-shear[:,:,None]*.68)
    rgba[:,:,:3] += ((skycolor[None,None,:] - rgba[:,:,:3]) *
        ((np.clip(n+.08,0,1)*.51+.12)*reflection*(1-y*.72))[:,:,None])
    rgba[:,:,3]=255
    return image(rgba)


# Only these seeded random numbers are used for small moving particles.
@cache
def seeds(n):
    rng=random.Random(n)
    return [[rng.random() for _ in range(7)] for i in range(n)]


def water(c, k, t, horizon, sun):
    b = sea(k)
    depth = 960-horizon
    h = (1000,635,530)[k]
    c.save()
    c.translate(min(-86,sun-(1220 if k else 1030)),horizon-.45)
    for j in range(0,1060,7):
        y = h*j/1000
        if y>depth: break
        drift = (12*sin(j*.06-t*1.7)+7*sin(j*.21+t*2.3))*(.32 + j*.002)
        c.drawImageRect(b,rect(80-drift,j,1840,8),rect(80,y,1840,h*.008),sampling)
    c.restore()
    for j,(u,v,q,l,a,f,z) in enumerate(seeds(598)):
        y = v*v*h
        if y > depth: continue
        width = (.9+v*4.9)
        sparkle = .5+.5*cos(11*q+t*(2.4+3*l))
        half = width*(.25+9*f)*sparkle
        xpos = (u*1840-120 if j<284 else sun+(u+z-1)*(.19+y*.00046)*800)
        xpos += 13*sin(9*l+t*1.3) + 9*cos(t*.7+q*12)
        yp = horizon+y+3*v*sin(a*13+t*2)
        a = (.15 if j<284 else .9)*sparkle
        tint = (0xc6faf1,0xffe6ac,0xffd169)[k] if j<284 else (0xfff5db,0xfffbda,0xffffbe)[k]
        if j>=284 and f>.85 and sparkle>.89:
            glow(c,xpos,yp,width*9,tint,.35,.65,True)
        c.drawOval(rect(xpos-half,yp,2*half,width*(.67+z)),brush(tint,a))


@cache
def sunlight(k):
    surface=skia.Surface(1320,512)
    c=surface.getCanvas()
    sun=660
    suny=512-(91 if k==1 else 51)
    glow(c,sun,suny,395,0xffad42,.66)
    c.drawCircle(sun,suny,62 if k==1 else 84,brush(0xfffcc7))
    glow(c,sun,suny,195,0xfff59c,.73,1,True)
    glow(c,sun,suny+29,630,0xffefb7,.47,.065,True)
    return surface.makeImageSnapshot()


def landscape(c,k,t,horizon,sun):
    c.save()
    c.clipRect(rect(-60,-60,1720,60+horizon))
    c.drawImage(sky(k),-254-t*(8 if k else 2),horizon-1000,sampling)
    c.drawImage(clouds(k,1),-192-t*(37 if k else -18),horizon-770,sampling)
    if k == 0:
        # Dusty shafts appearing through a rolling bank of clouds.
        for x,w in [(0,95),(135,16),(161,43),(-166,130),(-196,10)]:
            p=P().moveTo(sun+x+145,horizon-393).rLineTo(w,0)
            p.lineTo(sun+x+w-225,horizon).rLineTo(-w*2,0).close()
            c.drawPath(p,grad((0,horizon-357),(0,horizon),
                              [col(0xfff0b8,0),col(0xfff5c5,.19),col(0xfff3c6,0)]))
    else:
        c.drawImage(sunlight(k),sun-660,horizon-512,sampling)
    for layer in range(3):
        c.drawImage(hill(k,layer),-300-(5+layer*24)*t,horizon-420,sampling)
    c.restore()
    water(c,k,t,horizon,sun)
    glow(c,sun,horizon,565,0xffd69b,.26 if k else .17,.45,False)


def ripple(c,x,y,r,alpha,ys,accent=False):
    if r<.3 or alpha<.01: return
    p=brush(0xfffae1 if accent else 0xdcfffa,alpha,2.45 if accent else 1.45)
    c.drawOval(rect(x-r,y-r*ys,2*r,2*r*ys),p)
    if accent or r>27:
        c.drawArc(rect(x-r*.85,y-r*ys*.75,r*1.7,r*1.5*ys),4,129,False,p)
        c.drawArc(rect(x-r*1.07,y-r*ys*1.14,r*2.14,r*2.28*ys),191,67,False,p)


def splash(c,x,y,t):
    # Follow one drop through the crown, the rebound and the widening rings.
    c.save()
    c.translate(x,y)
    if t<0:
        yy = 635*t + 178*t*t
        xx = -t*93
        sz = 20 + 9*(t+1)
        glow(c,xx,yy,174,0xa8fcff,.38)
        p=P().moveTo(xx,yy-1.8*sz)
        p.cubicTo(xx+sz*.25,yy-sz*.6, xx+sz*1.6,yy+sz*.25, xx,yy+sz)
        p.cubicTo(xx-sz*1.6,yy+sz*.25,xx-sz*.28,yy-sz*.74,xx,yy-1.8*sz)
        c.drawPath(p,grad((xx,yy-1.3*sz),(xx,yy+sz),
                    [col(0xbfffff),col(0x28486e),col(0x72dadd),col(0xfffee5)]))
        c.drawPath(p,brush(0xe9ffff,.96,2))
        oval(c,xx-8,yy-7,4,9,0xffffff)
        glow(c,0,0,158,0xffdb9b,.6*curve((t+.44)/.44),.17)
    else:
        for j in range(5):
            u=t-j*.122
            if 0<u<2.5:
                r=342*math.log(1+u*1.66)
                ripple(c,0,0,r,(1-u/2.5)**1.65/(1+j*.23),.219,True)
        u=sat(t/.61)
        a=sin(pi*sqrt(u))
        if a>.0:
            # A broken irregular crown with a translucent wall.
            w=41+158*u**.52
            p=P().moveTo(-w,0)
            for j in range(11):
                q=-w+2*w*j/11
                h=a*(60+55*cos(7*j))
                p.quadTo(q+w/9,16*a,q+w/5.5,-h)
                p.lineTo(q+w/5.5,-h*.55)
            p.lineTo(w-12,9).quadTo(0,45,-w,0)
            c.drawPath(p,grad((0,-92*a),(0,23),[col(0xfff6cf,.96*a),
                       col(0xa5ecea,.83*a),col(0x5285a4,.34*a)]))
            c.drawPath(p,brush(0xfffeec,a,1.45))
            glow(c,0,-4,326,0xacf5f9,a*.68,.14)
        if .17<t<.91:
            u=(t-.17)/.74
            y=-121*sin(pi*u)
            p=P().moveTo(-39,0).quadTo(-4,-5,-9,y).lineTo(9,y).quadTo(5,-5,39,0)
            c.drawPath(p,grad((-15,0),(16,0),
                   [col(0xacf5ff,.5),col(0x3a8294,.8),col(0xffffff,.9)]))
            oval(c,0,y,10,15,0xf0ffff)
            oval(c,-1,y-33*sin(pi*u),6,12,0xfffede)
        for q,r,l,f,v,a,b in seeds(50):
            u=t/(.35+.78*q)
            if u>1: continue
            x1=(2.2*f-1.1)*(50+265*u)
            y1=-4*u*(1-u)*(31+158*r)+19*sin(23*v)*u
            oval(c,x1,y1,l*3+1,l*4+1,0xfafff3,sqrt(1-u))
            if l>.82: glow(c,x1,y1,23,0xffffce,.52*(1-u))
    c.restore()


def rain(c,t):
    pan=curve((t-1.82)/4.4)
    horizon=-98+492*pan
    landscape(c,0,t,horizon,868+t*8)
    for j,(f,g,z,u,v,w,h) in enumerate(seeds(316)):
        phase=(t*(.62+.74*g)+8*z)%1
        size=(u**2)*.86+.14
        x=1780*f-80
        y=horizon+u*u*(927-horizon)
        a=(.15+.63*v)*(1-.77*pan)
        if j<181 and phase<.62:
            r=(8+112*size)*(phase/.62)**.67
            ripple(c,x,y,r,a*(1-phase/.62),.049+.153*size)
            if phase<.14:
                oval(c,x,y-52*sin(phase*22)*size,1.7*size,3*size,0xe0ffff,a)
        yy=(y-2510*(1-phase)+1200)%1200-173
        xx=x-yy*.15+84
        length=18+w*64
        c.drawLine(xx,yy,xx+.15*length,yy-length,brush(0xd6ffff,a*.65,1.25 if v>.47 else .85))
    splash(c,800,535+pan*220,t-1.035)
    if t>4:
        for i in range(12):
            x=-164*i**.79+706*(t-4)
            y=horizon-143-63*sin(t*1.15+i)-i*6
            little_flier(c,x,y,7+i*.74,t*3.9+i,0x254c69)


def little_flier(c,x,y,s,a,tint):
    c.save()
    c.translate(x,y)
    c.scale(s,s)
    h=sin(a)*.83
    p=P().moveTo(-2.1,h+.16)
    p.quadTo(-1,h-.52,-.1,-.16).quadTo(.72,h-.74,1.33,h-.14)
    p.quadTo(.53,h-.14,.18,.15).lineTo(-.27,.18).quadTo(-1,h-.16,-2.1,h+.16)
    c.drawPath(p,brush(tint))
    c.restore()


def wing(c,z,a,near,big):
    # The near and far fins have slightly different timing and foreshortening.
    blue = 0x1f3559 if near else 0x385481
    gold = 0xffb96c
    shoulder=-21+z*69
    tip=-68+z*149
    h=-32+123*sin(a)
    b=-15+75*sin(a+.46)
    p=P().moveTo(41,0)
    p.cubicTo(shoulder+28,.74*b,shoulder+18,b*1.18,tip,h)
    p.quadTo(.86*tip,h+25,shoulder-7,b*.72+11)
    p.quadTo(shoulder-11,b*.58+21,-53,11).close()
    c.drawPath(p,brush(blue,.99))
    c.drawPath(P().moveTo(41,0).cubicTo(shoulder+28,.74*b,shoulder+18,b*1.18,tip,h),
               brush(0xffe6a9,.93,2 if big else 3))
    if not big:return
    c.save()
    c.clipPath(p,doAntiAlias=True)
    for j,offset in enumerate([5,13,23,35,50]):
        p=P().moveTo(43-offset,2)
        p.cubicTo(shoulder+25-offset,.74*b,
                shoulder+17-offset,b*1.18+offset*.27,tip-offset*.1,h+offset*.22)
        c.drawPath(p,brush(gold if j<2 else 0x70cad3,.95-j*.14,5-j*.75))
    for j in range(9):
        s=j/9
        xx=22*(1-s)**2+2*s*(1-s)*(shoulder+7)+s*s*tip
        yy=2*s*(1-s)*(b*.8+14)+s*s*h
        c.drawCircle(xx,yy,2.6-1.9*s,brush(0xfdf2b6,.9))
    c.restore()


def flier(c,x,y,s,a,angle):
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.scale(s,s)
    big=s>.55
    wing(c,1,a+.32,False,big)
    # Streamers trail the motion of the wings.
    for j in range(3):
        p=P().moveTo(-35,0)
        p.cubicTo(-127,5+37*sin(a+j),-166,-39*sin(a*.73+j),-232-j*34,23+28*sin(a-2+j))
        c.drawPath(p,brush(0x214067 if not j else 0xffcc8d,.91,3 if j==0 else 1.47))
        oval(c,-232-j*34,23+28*sin(a-2+j),4,2.6,0xffffb9)
    p=P().moveTo(-99,3)
    p.cubicTo(-14,-3,-3,-33,58,-16)
    p.quadTo(77,-12,96,-14).quadTo(78,-5,65,3)
    p.quadTo(35,31,-22,15).quadTo(-55,6,-99,3)
    c.drawPath(p,brush(0x182d50))
    c.drawPath(P().moveTo(-13,-12).quadTo(19,-31,58,-16).quadTo(77,-12,96,-14),
               brush(0xffffc6,.95,2))
    c.drawPath(P().moveTo(-54,6).quadTo(27,18,65,3).quadTo(35,31,-22,15).close(),
               brush(0x71bed1,.82))
    for j in range(3):
        c.drawCircle(48-5*j,-6+3*j,2.2-.42*j,brush(0xffed91))
    if big:
        glow(c,48,-6,22,0xffbf52,.42,1,True)
    wing(c,-1,a,True,big)
    c.restore()


def flock(c,t):
    rise=curve(t/5)
    horizon=570+269*rise
    sun=1133-11*t
    landscape(c,1,t,horizon,sun)
    for i,(f,q,r,g,h,z,l) in enumerate(seeds(62)):
        x=-280+1920*f+t*(79+54*g)
        y=horizon-217-194*q-103*sin(x*.005+3)+9*sin(2*t+f*9)-t*32
        little_flier(c,x,y,4+r*r*12,4*t+z*19,0x63496b if i<28 else 0x644367)
    for i in range(9):
        phase=t*2.89+2.07*i
        x=1250-i*191+t*(119+i*11)
        y=horizon-196+(i%3)*97-t*38+38*sin(t*.9+i*3)
        flier(c,x,y,.31+.12*cos(i*34),phase,-5+11*sin(i))
    for i in range(3):
        x=(-163,270,-620)[i]+t*(370,260,315)[i]
        y=(450,178,624)[i]+88*sin(.78*t+i)+rise*70-21*t
        flier(c,x,y,(.77,.57,.91)[i],t*2.72+i*4,-8+7*cos(t*.72+i))
    # Match the hero's ascending bank with the camera tilt.
    x=-340+415*t-41*t*t+3*t**3
    y=537+74*sin(t*1.28)-86*rise+33*cos(t*.8)-128*curve((t-4)/2)
    flier(c,x,y,1.35+.55*sin(t*.7),2.25*t-.7,9*cos(t)-10)
    if t>4.4:
        flier(c,-420+(t-4.4)*2100,633-172*(t-4.4),3.6,2*t,-15)


# Running cycle. The heels stay planted on the same point of the beach
# during contact. The knee angles are solved from hip and ankle positions.
step_time=5.82/16
pace=323
body=0x251c39
rim=0xffb86b


def ankle(phase):
    if phase<.31:
        roll=curve((phase-.16)/.15)
        return 36-2*pace*step_time*phase+9*roll, -10-15*roll, 56*roll
    keys=[(.31,-27.84,-25,56),(.485,-77,-74,93),(.64,-22,-84,57),
          (.806,52,-55,24),(.941,49,-20,-9),(1,36,-10,0)]
    for i in range(1,len(keys)):
        if phase<=keys[i][0]:
            a,b=keys[i-1:i+1]
            u=curve((phase-a[0])/(b[0]-a[0]))
            return tuple(a[k]+(b[k]-a[k])*u for k in [1,2,3])


def leg(c,phase,hip,near):
    skin=body if near else 0x522b44
    x,y,angle=ankle(phase)
    d=math.hypot(x,y-hip)
    w=sqrt(max(0,61**2-.25*d*d))
    kx=x*.5+w*(y-hip)/d
    ky=(y+hip)*.5-w*x/d
    p=P().moveTo(0,hip).lineTo(kx,ky).lineTo(x,y)
    c.drawPath(p,brush(skin,1,15))
    c.drawLine(0,hip,kx,ky,brush(skin,1,21))
    c.drawLine(kx,ky,x*.6+kx*.4,y*.6+ky*.4,brush(skin,1,17))
    c.drawLine(0,hip,.76*kx,hip*.24+.76*ky,brush(skin,1,28))
    c.drawLine(kx+8,ky+4,x+7,y,brush(rim,.77,1.6))
    c.save()
    c.translate(x,y)
    c.rotate(angle)
    c.drawPath(P().moveTo(-8,-12).lineTo(7,-12).quadTo(9,-2,21,1)
               .quadTo(29,3,25,9).lineTo(-5,9).quadTo(-10,9,-8,-12),brush(skin))
    c.drawLine(-4,8,24,8,brush(0xe87a65,.8,2))
    c.restore()


def arm(c,ph,hip,reach,front):
    skin=body if front else 0x592c44
    a=sin(ph*tau-.32)
    x,y=14,hip-59
    u=1-reach
    elbowx=x+u*(a*35-11)+reach*36
    elbowy=y+u*(26+10*(1-abs(a)))-reach*7
    handx=elbowx+u*(32+6*a)+reach*32
    handy=elbowy-u*(29*a+11)-reach*31
    c.drawLine(elbowx,elbowy,handx,handy,brush(skin,1,12))
    c.drawLine(x,y,elbowx,elbowy,brush(skin,1,19))
    c.drawLine(x,y,(x+elbowx*2)/3,(y+elbowy*2)/3,brush(skin,1,23))
    oval(c,handx+2,handy-2,9,7,skin)
    if front:
        c.drawLine(x-10,y+6,elbowx-7,elbowy+4,brush(0x744957,.61,2))
        c.drawLine(handx-3,handy-5,handx+6,handy-9,brush(skin,1,4.5))
        c.drawLine(handx+4,handy-3,handx+13,handy-9*reach,brush(skin,1,5))
        c.drawLine(handx-7,handy-4,handx+3,handy-10,brush(rim,.95,2))
    return handx+6,handy-18


def child(c,t):
    ph=((t+.16)/(2*step_time))%1
    hip=-116+11*cos((ph-.147)*tau*2)
    reach=curve((t-3.14)/1.18)
    leg(c,ph,hip,False)
    arm(c,ph,hip,0,False)
    leg(c,(ph+.5)%1,hip,True)
    c.save()
    c.translate(0,hip)
    # Flaring hem of a travelling coat.
    hem=3*sin(t*13)
    p=P().moveTo(-44,10+hem).quadTo(-17,-11,-10,-50).quadTo(-5,-82,28,-70)
    p.quadTo(42,-53,27,-39).quadTo(18,-21,32,11-hem)
    p.quadTo(-4,23,-44,10+hem)
    c.drawPath(p,brush(body))
    c.drawPath(P().moveTo(-40,9+hem).quadTo(-2,17,29,8-hem),brush(0xcd5b55,1,3))
    c.drawPath(P().moveTo(29,-69).quadTo(41,-56,27,-39)
        .quadTo(18,-21,32,10-hem),brush(rim,.9,2.6))
    c.drawLine(-11,-30,23,-28,brush(0x62324b,.91,5))
    c.drawLine(18,-66,24,-98,brush(body,1,22))
    c.save()
    c.translate(23,-104)
    c.rotate(-13*reach+3*sin(t*9))
    face=P().moveTo(-25,8).cubicTo(-61,-33,20,-58,31,-13)
    face.lineTo(31,-5).lineTo(38,3).lineTo(31,5)
    face.quadTo(34,23,18,24).lineTo(0,27).close()
    c.drawPath(face,brush(0x4b293e))
    c.drawPath(P().moveTo(29,-15).quadTo(31,-11,31,-5).lineTo(38,3).lineTo(31,5)
        .quadTo(34,23,18,24),brush(0xffcb79,.94,2.5))
    hair=P().moveTo(37,-20).quadTo(15,-49,-17,-38).quadTo(-40,-34,-45,-12)
    hair.quadTo(-51,5,-69,8).quadTo(-55,16,-37,13).lineTo(-48,23)
    hair.quadTo(-14,28,6,13).lineTo(13,22).quadTo(19,6,15,-12)
    hair.lineTo(21,-5).lineTo(21,-16).lineTo(29,-10).lineTo(28,-19).close()
    c.drawPath(hair,brush(body))
    c.drawPath(P().moveTo(37,-20).quadTo(15,-49,-17,-38)
        .quadTo(-40,-34,-45,-12),brush(rim,.8,2))
    c.drawPath(P().moveTo(-15,9).quadTo(-38,-1,-56,-29).quadTo(-17,-17,4,1)
        .quadTo(1,15,-15,9),brush(0x71364b))
    c.drawPath(P().moveTo(-56,-29).quadTo(-17,-17,4,1),brush(0xffbc7c,.96,1.7))
    oval(c,24,-2,2.5,4.6,0xffdfa0)
    # Two lit feelers bow backwards in the oncoming wind.
    for i in range(2):
        fy=-54-i*20+5*sin(t*9-i*.6)
        fx=-66-14*i
        c.drawPath(P().moveTo(-8,-29).quadTo(-11,-67-i*13,fx,fy),brush(body,1,2.9))
        glow(c,fx,fy,22,0xffc660,.53)
        c.drawCircle(fx,fy,3.7,brush(0xfffaae))
    c.restore()
    # A red scarf makes the wind and the running speed legible.
    for i in range(2):
        u=16*sin(t*9+i)+10*i
        v=23*cos(t*7+i)+18*i
        z=24*sin(t*6.9+3+i)+20*i
        x=-166+22*i
        p=P().moveTo(8,-82).cubicTo(-62,-108+u,-74,-62+v,x,-89+z)
        p.lineTo(x+16,-78+z).lineTo(x+1,-71+z)
        p.cubicTo(-85,-49+v,-55,-88+u,6,-67)
        c.drawPath(p,brush(0xae3551 if i else 0xe64d43))
        c.drawPath(P().moveTo(8,-82).cubicTo(-62,-108+u,-74,-62+v,x,-89+z),
                   brush(0xffb066,.97,2.1))
    c.drawPath(P().moveTo(-5,-84).quadTo(17,-75,38,-82)
               .quadTo(45,-67,29,-62).lineTo(1,-67).close(),brush(0xf36146))
    c.drawLine(34,-81,37,-72,brush(0xffdd80,1,3))
    c.restore()
    return arm(c,ph+.5,hip,reach,True)


def firefly(c,x,y,r,a):
    glow(c,x,y,r*9,0xffad3d,.52*a)
    glow(c,x,y,r*3,0xffdf66,a,1,True)
    c.drawCircle(x,y,r,brush(0xfffed5,a))
    if r>4:
        for d in (1,-1):
            c.drawLine(x,y,x+2*r*d,y-2*r,brush(0xfff9ac,a*.8,1.7))


def tracks(c,x,y,t,s):
    # Little splashes continue to travel once the foot has lifted.
    for j in range(17):
        u=t+.16-step_time*j
        if not 0<=u<2.68: continue
        xx=x+s*(36-u*pace)
        a=sat(1-u/2.68)
        ripple(c,xx,y,21+133*sqrt(u),.8*a,.085,True)
        glow(c,xx,y,84,0xffbd61,.51*a,.18)
        for f,g,h,r,z,b,l in seeds(31):
            q=u/(.23+.29*f)
            if q>=1: continue
            px=xx+(g-.65)*167*q
            py=y-4*q*(1-q)*(17+63*z)
            oval(c,px,py,1+2*b,2+2*l,0xffeeaa,1-q*.64)


def shore(c,t):
    x=47+224*t+49*sin(t*.91)
    y=725-24*sin(t*.36)
    size=1.32-.23*curve(t/6)
    horizon=518+24*sin(t*.27)
    landscape(c,2,t,horizon,1133-18*t)
    for j in range(18):
        little_flier(c,1480-51*t-23*j,horizon-186+sin(t+j)*21-5*j,
                      6+2*sin(j),t*3.65+j,0x884059)
    # Lines of foam follow the angle of the shore.
    for j,(u,v,z,d,g,a,b) in enumerate(seeds(280)):
        xx=((u*2110-t*(pace*size-224+16*j%3)+190)%2110)-190
        yy=571+3*v+14*(j%3)+33*sin(xx*.004-t*.7)
        yy+=z*13+6*sin(xx*.013+t)
        oval(c,xx,yy,7+72*d,1+b*3,0xffddab,(.3+.4*cos(a*14+t)*.4)*g)
    tracks(c,x,y,t,size)
    c.save()
    c.translate(x,y)
    c.scale(size,size)
    # Rippling reflected silhouette, made from the same pose.
    surface=skia.Surface(404,388)
    cc=surface.getCanvas()
    cc.translate(216,365)
    hand=child(cc,t)
    pose=surface.makeImageSnapshot()
    for j in range(0,330,6):
        offset=10*sin(.35*j+6*t)*min(1,j*.03)
        c.drawImageRect(pose,rect(0,359-j,404,6),rect(-216+offset,.64*j,404,4.3),
            sampling,_alpha(int(136*(1-j/330)),False))
    c.drawImage(pose,-216,-365,sampling)
    c.restore()
    # The child reaches for a wandering light, which settles on their palm.
    hx=x+hand[0]*size
    hy=y+hand[1]*size
    u=curve((t-3.96)/1.39)
    fx=(x+264+55*cos(t*3.26))*(1-u)+hx*u
    fy=(361+62*sin(t*3.22)+53*cos(t*1.2))*(1-u)+hy*u
    firefly(c,fx,fy,6.1+2*cos(t*9),1)
    glow(c,fx,fy,136,0xffac46,.52*u,1,True)
    for j,(p,q,r,g,f,n,l) in enumerate(seeds(64)):
        px=(p*2124-t*(139+133*g))%2124-252+35*sin(t*1.8+g*9)
        py=217+492*q+46*cos(f*12+t*1.5)
        firefly(c,px,py,1.4+3.7*r**4,.29+.63*(.5+.5*cos(t*5+14*n)))
    # Fast-moving reeds give a foreground plane for the tracking shot.
    for j,(p,q,r,g,f,n,l) in enumerate(seeds(75)):
        px=(p*2630-t*291)%2630-360
        py=911-(36+n**3*143)*(1-.82*exp(-((px-800)/365)**2))
        dx=-54+21*sin(t*2+g*5)-57*f
        c.drawPath(P().moveTo(px,932).quadTo(px+dx*.46,py+27,px+dx,py)
            .quadTo(px+dx*.5,py+55,px-12,932),brush(0x17162f,.96))
        if r>.68:
            c.drawLine(px+dx,py,px+dx-9,py-26,brush(0x211633,.95,6))
            firefly(c,px+dx-9,py-26,2,.99)


def memory(c,t):
    """Draw 18 seconds of recovered weather, life, and childhood."""
    c.save()
    c.clipRect(rect(0,0,1600,900))
    if t<6:
        rain(c,t)
    elif t<12:
        flock(c,t-6)
    else:
        shore(c,t-12)
    c.restore()
