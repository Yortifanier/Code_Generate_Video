"""MERIDIAN 03. The climbing car is a single, flat-shaded multi-material mesh.

Call create() in Blender 4.3+. Metres, Z up. Cable axes (+/-9, 0), thrust
axes (+/-9, +/-2.65); all four nozzle mouths end at z = -3.70.
"""
import bpy
from math import pi, sin, cos
import os


def create():
    mats, verts, faces, slots = [], [], [], []

    def material(name, rgb, metal=.12, rough=.34, light=0):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.use_nodes = True
        node = m.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value = (*rgb,1)
        node.inputs['Roughness'].default_value = rough
        node.inputs['Metallic'].default_value = metal
        if light:
            node.inputs['Emission Color'].default_value = (*rgb,1)
            node.inputs['Emission Strength'].default_value = light
        elif rough > .23:
            # Subtle differences in sheen across adjoining ceramic panels.
            n = m.node_tree.nodes
            noise = n.new('ShaderNodeTexNoise')
            noise.location = (-670,0)
            noise.inputs['Scale'].default_value = 175
            noise.inputs['Detail'].default_value = 4
            ramp = n.new('ShaderNodeMapRange')
            ramp.location = (-400,0)
            ramp.inputs[3].default_value = rough*.53
            ramp.inputs[4].default_value = rough*1.52
            m.node_tree.links.new(noise.outputs['Fac'], ramp.inputs[0])
            m.node_tree.links.new(ramp.outputs[0], node.inputs['Roughness'])
        mats.append(m)
        return len(mats)-1

    pearl = material('Ceramic shell', (.73,.682,.576),.26)
    ivory = material('Ceramic tile', (.81,.765,.661),.21)
    warm = material('Anodized enamel', (.52,.494,.43),.35)
    wear = material('Magnesium', (.355,.342,.313),.60)
    iron = material('Titanium', (.155,.165,.185),.72)
    zinc = material('Nickel', (.45,.47,.49),.87,.2)
    dark = material('Carbon laminate', (.057,.062,.076),.57)
    soot = material('Heat baffle', (.022,.026,.033),.36)
    black = material('Gasket', (.006,.009,.014),.23)
    ink = material('Graphite stencil', (.031,.033,.036),.06)
    orange = material('Signal amber', (.965,.285,.018),.34)
    copper = material('Burnished copper', (.485,.191,.055),.69)
    glass = material('Polarized glass', (.012,.046,.068),.56,.11)
    glint = material('Visor reflection', (.086,.174,.20),.66,.18)
    lamp = material('Glow • Porcelain', (1,.83,.57),light=5)
    cold = material('Glow • Ice', (.58,.79,1),light=4)
    gold = material('Glow • Amber', (1,.254,.015),light=4)
    teal = material('Glow • Green', (.015,1,.69),light=3)
    red = material('Glow • Red', (1,.017,.003),light=4)

    # Face coordinate systems. Tuples encode the direction of local U,V,W
    # as signed indices of (X,Y,Z); W is always the outward normal.
    top, base = (1,2,3),(1,-2,-3)
    def front(s): return (-s,3,2*s)
    def end(s): return (s*2,3,s)
    def vertex(ax,u,v,w):
        a=[0.,0.,0.]
        for i,x in zip(ax,(u,v,w)):
            a[abs(i)-1]=x if i>0 else -x
        verts.append(tuple(a))

    def face(m, ids):
        faces.append(tuple(ids))
        slots.append(m)

    def loft(ax, m, u, v, rings, cap=True):
        start = len(verts)
        for k,(w,xy) in enumerate(rings):
            j=len(verts)
            n=len(xy)
            for x,y in xy:
                vertex(ax,u+x,v+y,w)
            if k:
                for i in range(n):
                    a,b=j+i,j+(i+1)%n
                    face(m,(a-n,b-n,b,a))
            elif cap:
                face(m, reversed(range(j,j+n)))
        if cap:
            face(m,range(j,j+n))
        elif start!=j:
            for i in range(n):
                a,b=i,(i+1)%n
                face(m,(start+b,start+a,j+a,j+b))

    def rect(w,h,r=0,q=1):
        a,b = w*.5,h*.5
        if not r: return [(-a,-b),(a,-b),(a,b),(-a,b)]
        r=min(r,a*.995,b*.995)
        return [(sx*(a-r)+r*cos((i+j/q)*pi/2),
                 sy*(b-r)+r*sin((i+j/q)*pi/2))
                for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for j in range(q+1)]

    def box(ax,m,u,v,w,x,y,d,r=0,b=0,q=1):
        shape=rect(x,y,r,q)
        rings=[(w-d/2,shape)]
        if b:
            b=min(b,d*.85,x*.3,y*.3)
            rings.extend([(w+d/2-b,shape),
                          (w+d/2,rect(x-b*2,y-b*2,max(.001,r-b*.5) if r else 0,q))])
        else:
            rings.append((w+d/2,shape))
        loft(ax,m,u,v,rings)

    def lathe(ax,m,u,v,profile,n=16,hole=False):
        theta=[(cos(2*pi*i/n), sin(2*pi*i/n)) for i in range(n)]
        loft(ax,m,u,v,[(w,[(x*r,y*r) for x,y in theta]) for w,r in profile],not hole)

    def disk(ax,m,u,v,w,r,h,n=12):
        lathe(ax,m,u,v,[(w-h/2,r),(w+h/2,r)],n)

    def strip(ax,m,u,v,w,x,y):
        # A fine marking that can be read even in a flat-shaded exporter.
        i=len(verts)
        for a,b in rect(x,y): vertex(ax,u+a,v+b,w)
        face(m,range(i,i+4))

    def ring(ax,m,u,v,w,r,t,d,n=24):
        lathe(ax,m,u,v,[(w-d*.5,r),(w+d*.32,r),(w+d*.5,r-t*.18),
                          (w+d*.5,r-t),(w-d*.5,r-t)],n,True)

    def bolts(ax,u,v,w,x,y,rad=.018,m=iron):
        for s in (-1,1):
            for t in (-1,1):
                disk(ax,m,u+s*x*.5,v+t*y*.5,w,rad,.012,6)

    def lampbar(ax,u,v,w,x,h,color=lamp):
        box(ax,black,u,v,w,x+.08,h+.07,.043,.02)
        box(ax,color,u,v,w+.025,x,h,.022,min(h,x)*.17)

    def louvre(ax,u,v,w,x,y,n,m=iron):
        box(ax,m,u,v,w,x,y,.055,.078,.009)
        box(ax,black,u,v,w+.026,x-.066,y-.057,.026,.05)
        for k in range(n):
            b=v+(k-(n-1)*.5)*(y-.106)/n
            box(ax,dark,u,b,w+.052,x-.106,.42*(y-.106)/n,.038)
            strip(ax,iron,u,b+.15*(y-.106)/n,w+.072,x-.106,.009)
        if x>1:
            box(ax,soot,u,v,w+.064,.027,y-.04,.02)

    def hatch(ax,u,v,w,x,y,m=ivory):
        box(ax,iron,u,v,w,x,y,.032,.045)
        box(ax,m,u,v,w+.024,x-.038,y-.036,.038,.042,.008)
        bolts(ax,u,v,w+.045,x-.13,y-.13,.015)
        strip(ax,dark,u,v+.12*y,w+.044,.47*x,.012)
        box(ax,wear,u,v-.095*y,w+.048,.4*x,.072,.024,.012)
        strip(ax,dark,u,v-.086*y,w+.062,.34*x,.025)

    # Vector lettering is converted to triangles so exporters need no font files.
    fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    font=bpy.data.fonts.load(fontpath,check_existing=True) if os.path.exists(fontpath) else None
    def label(ax,m,u,v,w,x,y,word):
        curve=bpy.data.curves.new('Stencil','FONT')
        curve.body=word
        if font: curve.font=font
        curve.resolution_u=3
        obj=bpy.data.objects.new('Stencil',curve)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.update()
        mesh=obj.to_mesh()
        coords=[v.co.xy for v in mesh.vertices]
        xmin,xmax=min(a.x for a in coords),max(a.x for a in coords)
        ymin,ymax=min(a.y for a in coords),max(a.y for a in coords)
        j=len(verts)
        for a,b in coords:
            vertex(ax,u+x*((a-xmin)/(xmax-xmin)-.5),v+y*((b-ymin)/(ymax-ymin)-.5),w)
        for tri in mesh.loop_triangles:
            face(m,[i+j for i in tri.vertices])
        obj.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)

    # Central pressure vessel and the two insulated outer girdles.
    long=end(1)
    def beam(m,a,b,profile):
        loft(long,m,0,0,[(a,profile),(b,profile)])
    shell=[(-3.31,-1.72),(-2.31,-2.86),(2.31,-2.86),(3.31,-1.72),
           (3.31,1.67),(2.48,2.82),(-2.48,2.82),(-3.31,1.67)]
    beam(dark,-7.37,7.37,shell)
    for s in (-1,1):
        for pos,dx,dd,m in [(5.33,.19,.025,soot),(5.57,.27,.19,warm),
                            (5.97,.49,.26,pearl),(6.30,.12,.23,orange),
                            (6.52,.28,.14,warm),(6.77,.19,.065,black)]:
            profile=[(y+(dd if y>0 else -dd),z+(dd if z>0 else -dd)) for y,z in shell]
            beam(m,s*pos-dx*.5,s*pos+dx*.5,profile)
    for s in (-1,1):
        a=front(s)
        box(a,warm,0,.19,3.334,10.62,3.05,.146,.18,.05)
        box(a,pearl,0,.982,3.435,10.61,1.239,.095,.065,.024)
        box(a,black,0,-.103,3.448,10.68,.94,.125,.12,.022)
        box(a,orange,0,-.603,3.44,10.57,.078,.09)
        box(a,orange,0,-1.585,3.35,10.55,.086,.098)
        for i in range(18):
            x=(i-8.5)*.58
            z=-.087
            box(a,iron,x,z,3.518,.562,.628,.077,.128,.018,2)
            box(a,soot,x,z,3.555,.518,.577,.05,.115,0,2)
            box(a,wear,x,z,3.58,.463,.478,.017,.087,0,2)
            box(a,glass,x,z,3.59,.43,.443,.018,.081,0,2)
            strip(a,glint,x,z+.157,3.602,.398,.037)
            strip(a,black,x,z-.154,3.603,.394,.035)
            strip(a,dark,x,z+.24,3.591,.166,.017)
            # Seats below the reflection and a row of small grab handles.
            for seat in range(2):
                xx=x+(seat-.5)*.193
                box(a,black,xx,z-.108,3.603,.149,.155,.011,.034)
                strip(a,glint,xx,z-.043,3.611,.067,.008)
            strip(a,ink,x,z+.195,3.611,.023,.031)
            if i%6==0: strip(a,wear,x,z+.155,3.611,.137,.014)
            if i%3==0: strip(a,cold,x,z+.171,3.606,.306,.008)
            if i%4==1: disk(a,gold,x,z-.364,3.518,.025,.026,8)
        for i in range(8):
            x=(i-3.5)*1.324
            box(a,pearl if i%3 else ivory,x,-1.07,3.445,1.308,.845,.102,.039,.014)
            if i in (0,1,6,7): louvre(a,x,-1.061,3.505,1.047,.54,7,wear)
            else: hatch(a,x,-1.1,3.509,1.034,.55)
            strip(a,orange,x+.36,-1.42,3.509,.2,.025)
            for tick in range(7):
                strip(a,iron,x-.482+tick*.032,-1.429,3.509,.016,.039)
            if i in (2,4):
                lampbar(a,x,-.924,3.576,.354,.045)
        for x in [-5.227,-2.787,2.787,5.227]:
            for z in (.529,1.431):
                disk(a,dark,x,z,3.506,.036,.036,6)
        for x in [-4.538,-3.35,3.35,4.538]:
            lampbar(a,x,1.538,3.509,.352,.041)
        for sign in (-1,1):
            for j in range(3):
                strip(a,dark,sign*(3.035+j*.149),.532,3.518,.093,.035)
        for sign in (-1,1):
            x=sign*4.57
            hatch(a,x,.97,3.494,1.24,.87,pearl)
            louvre(a,sign*3.36,.96,3.497,.888,.655,9,wear)
            strip(a,wear,sign*2.73,.96,3.488,.017,1.13)
            for k in range(3):
                box(a,iron,sign*(5.82+k*.175),.15,3.59,.145,2.73,.072,.043)
            box(a,dark,sign*5.99,.15,3.643,.438,2.517,.139,.16,.022)
            lampbar(a,sign*5.99,.575,3.715,.13,.96)
            lampbar(a,sign*5.99,-.52,3.715,.13,.688,cold)
            box(a,orange,sign*6.58,-1.16,3.516,.46,.16,.086)
            for z in (-1.33,1.45):
                for j in range(3):
                    disk(a,iron,sign*(5.8+j*.176),z,3.577,.048,.054,8)
        label(a,ink,.055,1.063,3.49,3.54,.419,'MERIDIAN')
        label(a,dark,2.31,1.045,3.49,.557,.57,'03')
        label(a,ink,.056,.643,3.49,3.43,.074,'E Q U A T O R I A L    /    O R B I T A L     T R A N S I T')
        strip(a,orange,1.927,1.04,3.49,.03,.713)
        disk(a,orange,-2.235,1.276,3.49,.115,.015,24)
        strip(a,orange,-2.235,.907,3.49,.159,.446)
        strip(a,orange,-2.235,.669,3.49,.563,.085)
        # Tile the two inclined faces above and below the window band.
        for sign in (-1,1):
            y0,z0,y1,z1=(3.31,1.67,2.48,2.82) if sign==1 else (3.31,-1.72,2.31,-2.86)
            for i in range(9):
                x=(i-4)*1.17
                def slope(m,dx,ratio0,ratio1,depth):
                    def stripe(t,d):
                        return (s*(y0*(1-t)+y1*t+d*.77),z0*(1-t)+z1*t+sign*d*.64)
                    p=[stripe(ratio0,0),stripe(ratio1,0),stripe(ratio1,depth),stripe(ratio0,depth)]
                    if s*sign>0: p.reverse()
                    beam(m,x-dx/2,x+dx/2,p)
                slope((pearl,warm,ivory)[i%3] if sign==1 else iron,1.149,.02,.978,.099)
                if sign==-1 and i in [1,3,5,7]:
                    slope(soot,1.128,.084,.933,.148)
                    slope(black,.937,.213,.811,.203)
                    slope(iron,.883,.253,.777,.228)
                    slope(dark,.826,.309,.724,.246)
                    slope(black,.526,.406,.617,.256)
                    slope(lamp if i in (1,7) else copper,.383,.475,.537,.265)
                elif sign==1 and i in [1,4,7] or sign==-1:
                    slope(black,.929,.18,.768,.127)
                    for k in range(6):
                        t=.233+.08*k
                        slope(iron if sign==1 else dark,.866,t,t+.042,.15)
                else:
                    slope(warm,.856,.314,.715,.134)
                    slope(iron,.343,.42,.446,.148)
    # End assemblies. Each carries two independently skirted thrusters.
    for side in (-1,1):
        X=side*9
        a=end(side)
        box(top,dark,X,0,-.016,3.81,3.73,5.9,.45,.155)
        box(top,iron,X,0,.012,3.92,3.42,5.75,.245,.115)
        box(top,soot,side*7.332,0,0,.944,7.534,4.723,.137,.127)
        for y in (-2.85,-2.19,2.19,2.85):
            disk(top,iron,side*7.32,y,0,.288,5.15,12)
        for sign in (-1,1):
            Y=sign*2.65
            b=front(sign)
            # Tapered octagonal cowlings with shadow lines under each seam.
            def skirt(m,z0,z1,r0,r1):
                loft(top,m,X,Y,[(z,rect(3.93*r,2.89*r,.514*r)) for z,r in ((z0,r0),(z1,r1))])
            skirt(dark,-3.03,-2.18,.72,.965)
            skirt(iron,-2.89,-2.64,.78,.865)
            skirt(wear,-2.627,-2.14,.865,.969)
            skirt(soot,-2.14,-1.835,.982,1.006)
            skirt(copper,-1.833,-1.785,1.006,1.004)
            skirt(black,-1.785,1.98,.996,.988)
            for z0,z1,m in [(-1.759,-1.358,warm),(-1.343,-.25,pearl),
                            (-.232,.275,pearl),(.294,1.525,ivory),(1.54,1.925,warm)]:
                skirt(m,z0,z1,1,1)
            skirt(orange,1.958,2.083,1.009,1)
            skirt(warm,2.09,2.448,1,.901)
            skirt(iron,2.449,2.484,.901,.89)
            skirt(pearl,2.49,2.96,.89,.734)
            skirt(soot,2.965,3.13,.728,.627)
            strip(b,wear,-sign*X+side*.841,.365,4.105,.022,1.98)
            strip(b,wear,-sign*X-side*.967,.365,4.105,.022,1.98)
            U=-sign*X
            louvre(b,U,-.814,4.134,1.952,.868,10,wear)
            label(b,iron,U,.604,4.113,1.221,.758,'S1' if side>0 else 'P1')
            label(b,dark,U,-.049,4.114,1.273,.082,'V E R T I C A L    /    L I F T')
            strip(b,orange,U+.792,.582,4.115,.077,1.137)
            strip(b,wear,U-.827,.584,4.115,.022,1.133)
            louvre(b,U,1.651,4.13,1.443,.362,4,wear)
            for k in (-1,1):
                strip(b,dark,U+k*1.152,.51,4.1,.059,.838)
                lampbar(b,U+k*.726,-1.987,4.115,.602,.107)
                for z in [1.377,.058,-1.374]:
                    disk(b,iron,U+k*1.247,z,4.104,.037,.023,7)
            box(b,dark,U,-1.43,4.133,1.35,.182,.088,.06,.012)
            for j in range(4):
                disk(b,wear,U+(j-1.5)*.238,-1.43,4.192,.064,.047,10)
                disk(b,black,U+(j-1.5)*.238,-1.43,4.218,.043,.008,10)
            # Outward air intake, radiator channels, and top heat sink.
            v=side*Y
            box(a,iron,v,-.047,10.989,1.742,2.804,.111,.12,.02)
            box(a,black,v,-.151,11.055,1.554,2.259,.062,.08)
            louvre(a,v,-.174,11.117,1.361,1.975,23,dark)
            lampbar(a,v,1.173,11.066,.578,.077)
            lampbar(a,v,-1.105,11.205,.52,.062,gold)
            for t in (-1,1):
                box(a,wear,v+t*.794,-.205,11.041,.076,1.648,.123,.023)
                for z in [-.755,.605]: disk(a,dark,v+t*.794,z,11.111,.029,.043,6)
            for z,r,m in [(3.146,.864,dark),(3.223,.771,zinc),(3.269,.752,soot)]:
                disk(top,m,X,Y,z,r,.079,24)
            ring(top,iron,X,Y,3.316,.571,.102,.09)
            disk(top,black,X,Y,3.33,.363,.074)
            for k in range(9): strip(top,dark,X,Y+.073*(k-4),3.379,.418,.026)
            disk(top,red,X+.83,Y,3.196,.058,.127)
            # Nozzle profile ends in an open skirt, with a recessed throat.
            disk(base,black,X,-Y,3.037,.975,.132,24)
            ring(base,wear,X,-Y,3.132,.953,.192,.163)
            lathe(base,iron,X,-Y,[(3.097,.841),(3.349,.539),
                        (3.471,.539),(3.656,.664),(3.70,.664),
                        (3.70,.58),(3.453,.433),(3.171,.487)],32,True)
            ring(base,copper,X,-Y,3.43,.594,.077,.071,32)
            ring(base,dark,X,-Y,3.643,.672,.045,.043,32)
            disk(base,soot,X,-Y,3.218,.46,.074,24)
            ring(base,lamp,X,-Y,3.28,.418,.055,.046)
            for k in range(12):
                ph=k*pi/6
                disk(base,iron,X+1.073*cos(ph),-Y+1.073*sin(ph),2.99,.081,.206,8)

        for ax in (top,base):
            for k in (-1,1):
                x=X+1.37*k
                box(ax,dark,x,0,2.976,.755,2.449,.192,.092,.044)
                louvre(ax,x,0,3.073,.546,.862,9)
                lampbar(ax,x,.883,3.099,.416,.078)
                bolts(ax,x,0,3.077,.595,2.222,.036,zinc)
        # The central guide sleeve climbs the car's axis between the engines.
        for ax in (top,base):
            for w,r,t,d,m in [(2.98,1.15,.426,.352,dark),(3.18,1.022,.309,.158,iron),
                              (3.25,.941,.346,.122,wear),(3.344,.818,.356,.145,black),
                              (3.41,.692,.225,.077,copper),(3.466,.605,.136,.108,zinc)]:
                ring(ax,m,X,0,w,r,t,d,32)
            for k in range(12):
                p=k*pi/6
                disk(ax,iron,X+.867*cos(p),.867*sin(p),3.319,.048,.056,6)

        # Rescue airlock between paired wheel boxes.
        box(a,dark,0,.0,11.063,2.68,5.715,.23,.121,.034)
        box(a,black,0,0,11.201,2.546,5.421,.132,.146)
        for k in (-1,1):
            box(a,iron,0,k*1.827,11.282,2.41,1.338,.175,.149,.03)
            box(a,soot,0,k*1.827,11.356,2.25,1.157,.11,.093)
            for u in (-.567,.567):
                v=k*1.827
                disk(a,black,u,v,11.441,.547,.164,24)
                ring(a,wear,u,v,11.546,.503,.044,.069)
                ring(a,iron,u,v,11.558,.396,.107,.101)
                ring(a,zinc,u,v,11.615,.246,.036,.046)
                disk(a,dark,u,v,11.625,.193,.055)
                disk(a,copper,u,v,11.672,.077,.057,8)
                for i in range(10):
                    phi=i*pi/5
                    disk(a,black,u+.348*cos(phi),v+.348*sin(phi),11.618,.034,.024,7)
            for l in (-1,1):
                lampbar(a,l*.669,k*2.645,11.298,.828,.064,cold if k>0 else gold)
                lampbar(a,l*1.183,k*1.864,11.377,.035,.591,cold)
        box(a,wear,0,0,11.321,2.244,2.117,.221,.17,.039)
        box(a,dark,0,0,11.426,2.033,1.924,.097,.199,.023)
        box(a,black,0,0,11.482,1.467,1.512,.096,.281)
        for k in (-1,1):
            box(a,warm,k*.302,-.01,11.573,.562,1.218,.172,.129,.024)
            box(a,soot,k*.295,.088,11.672,.338,.557,.084,.083)
            box(a,glass,k*.295,.088,11.735,.245,.471,.061,.058)
            lampbar(a,k*.886,.129,11.513,.064,.317,cold)
            disk(a,teal,k*.875,-.331,11.517,.05,.084,8)
            disk(a,gold,k*.875,-.529,11.517,.05,.084,8)
            for z in (-.956,.966):
                for j in range(4):
                    disk(a,iron,k*(.72+j*.077),z,11.459,.027,.05,6)
        lampbar(a,0,.724,11.551,.67,.066)
        label(a,ivory,0,.908,11.489,.944,.115,'L O C K    //    0 3')
        label(a,ivory,0,-.886,11.489,.96,.084,'K E E P   C L E A R')

    # Longitudinal service tunnels. Fore and aft pipework casts hard raking
    # shadows across the underbody in the liftoff view.
    for a in (top,base):
        box(a,soot,0,0,2.88,10.6,4.541,.118,.19)
        for j in range(7):
            x=(j-3)*1.45
            box(a,iron,x,0,2.973,1.426,2.318,.12,.135,.032)
            if (j+a[2])%3:
                hatch(a,x,0,3.047,1.239,1.837,dark if a==base else warm)
                louvre(a,x,-.426,3.104,.879,.47,6)
                strip(a,orange,x,.414,3.101,.437,.042)
            else:
                ring(a,iron,x,0,3.133,.629,.155,.207)
                disk(a,black,x,0,3.136,.47,.102)
                ring(a,copper,x,0,3.19,.382,.045,.067)
                ring(a,wear,x,0,3.207,.245,.07,.087)
                for k in range(8):
                    r=k*pi/4
                    disk(a,zinc,x+.54*cos(r),.54*sin(r),3.258,.033,.053,8)
            for sign in (-1,1):
                box(a,dark,x,sign*1.871,3.02,1.342,.585,.158,.054,.018)
                bolts(a,x,sign*1.871,3.102,1.235,.477,.024,wear)
                if j%2:
                    louvre(a,x,sign*1.871,3.143,.887,.362,4)
                else:
                    lampbar(a,x,sign*1.871,3.111,.718,.083)
        for sign in (-1,1):
            for i in range(3):
                y=sign*(1.191+.141*i)
                z=3.128 if a==top else -3.128
                disk(long,[copper,zinc,iron][i],y,z,0,.059,10.715,10)
            for j in range(9):
                x=(j-4)*1.272
                box(a,iron,x,sign*1.337,3.123,.175,.646,.192,.053,.029)
                strip(a,copper,x,sign*1.337,3.225,.043,.528)
            for side in (-1,1):
                x=side*6.038
                box(a,dark,x,sign*1.052,3.161,1.06,1.971,.161,.167,.022)
                box(a,iron,x,sign*1.052,3.224,.84,1.724,.152,.132,.03)
                lampbar(a,x,sign*1.596,3.308,.515,.115)
                for k in range(4):
                    box(a,black,x,sign*(.52+k*.247),3.309,.736,.105,.037,.031)
    # Recessed pipes and throw clamps bordering the underside.
    for side in (-1,1):
        for i,m in enumerate([dark,copper,iron]):
            disk(long,m,side*(2.309+i*.071),-2.928+i*.069,0,.057,10.55,10)
        for i in range(12):
            x=(i-5.5)*.937
            box(base,iron,x,side*2.36,2.868,.118,.413,.291,.033,.019)
            strip(base,dark,x,side*2.381,3.018,.066,.288)
    mesh=bpy.data.meshes.new('MERIDIAN 03 • car')
    mesh.from_pydata(verts,[],faces)
    for m in mats: mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',slots)
    mesh.update()
    cabin=bpy.data.objects.new('MERIDIAN 03',mesh)
    bpy.context.collection.objects.link(cabin)
    return cabin
