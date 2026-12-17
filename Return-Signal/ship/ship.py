"""Long-range vessel · Argosy | blender -b -t 2 -P ship.py -- full"""
import bpy,math,random,sys
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
path=Path(__file__).resolve().parent
random.seed(712)
R=random.uniform
C=random.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=24 if 'full' in sys.argv else 2
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.use_denoising=False
s.render.threads_mode='FIXED'
s.render.threads=2
s.render.resolution_x=2880
s.render.resolution_y=1024
s.render.resolution_percentage=100 if 'full' in sys.argv else 33
s.render.film_transparent=True
s.world=bpy.data.worlds.new('Earth bounce')
s.world.color=(.115,.166,.29)
M=[]
def mat(name,rgb,rough=.38,metal=.65,glow=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=(*rgb,1)
    p.inputs['Emission Strength'].default_value=glow
    M.append(m)
    return len(M)-1
iron=mat('Heat shielding',(.04,.056,.07),.36)
black=mat('Carbon',(.009,.013,.022),.54)
steel=mat('Steel',(.27,.325,.34),.26,.84)
gold=mat('Inconel',(.28,.145,.066),.34,.79)
amber=mat('Rescue lacquer',(.75,.163,.018),.46,.38)
brass=mat('Argon',(.012,.29,1),.18,.3,5.1)
light=mat('Cabins',(.41,.79,1),.22,.22,4.5)
red=mat('Beacon',(1,.14,.018),.22,.1,6.5)
hot=mat('Primary',(0.3,.75,1),.16,.3,32)
white=[mat('Ceramic '+str(i),(i,i*.972,i*.93),.39,.42) for i in [.35,.44,.55,.66,.72]]
V=[];F=[];I=[]
def face(ids,m):
    F.append(ids);I.append(m)
def loft(x,h,w,y=0,z=0,m=iron,ch=.24,N=0):
    o=len(V)
    pts=[(cos(2*pi*i/N),sin(2*pi*i/N)) for i in range(N)] if N else [(1,1-ch),(1-ch,1),(ch-1,1),(-1,1-ch),(-1,ch-1),(ch-1,-1),(1-ch,-1),(1,ch-1)]
    n=len(pts)
    for i,a in enumerate(x):
        for b,c in pts:
            V.append((a,y+b*w[i],z+c*h[i]))
        k=o+i*n
        if not i: face([k+j for j in range(n-1,-1,-1)],m)
        else:
            for j in range(n):
                l=(j+1)%n
                face([k-n+j,k-n+l,k+l,k+j],m)
    face([k+j for j in range(n)],m)
def box(x,y,z,l,w,h,m=iron,c=.12):
    loft((x-l/2,x+l/2),(h/2,)*2,(w/2,)*2,y,z,m,c)
def tube(x,y,z,l,r,m=steel,n=12):
    loft((x-l/2,x+l/2),(r,r),(r,r),y,z,m,N=n)
def panel(x,y,z,l,w,h,m):
    b=min(.026,w*.1,h*.1,l*.1)
    loft([x-l/2,x-l/2+b,x+l/2-b,x+l/2],[h/2-b,h/2,h/2,h/2-b],[w/2-b,w/2,w/2,w/2-b],y,z,m,.25)
def service(x,y,z,l,h,side):
    for i in range(int(l*15)):
        a=x+R(-.46,.46)*l
        b=z+R(-.48,.48)*h
        box(a,y+side*R(0,.024),b,R(.04,.32),R(.01,.08),R(.015,.072),C([steel,iron,iron,black,gold]))
    for i in range(3):
        tube(x,y+side*.07,z+h*(i-1)*.26,l*.93,.022,C([steel,gold,iron]))
def ports(x,y,z,l,side):
    box(x,y,z,l,.055,.084,black)
    for j in range(int(l/.071)):
        if R(0,1)>.23: box(x-l/2+.05+j*.071,y+side*.032,z,.032,.018,.022,C([light,light,red,steel]))
# Through-keel, docking lines and thermal break
loft([-7.1,-5,-2.6,-1,4.5,7.6,8.7],[1.35,1.32,.84,.65,.9,.58,.28],[1.25,1.32,1.02,.86,1.1,.8,.45],ch=.35)
for i in range(32):
    a=2*pi*i/32
    tube(.2,cos(a)*.95,sin(a)*.77,13,R(.03,.114),C([iron,steel,gold]))
for d in [-1,1]:
    service(.5,d*.93,-.1,10,.72,d)
    for j in [-1,1]:
        y,z=d*1.03,j*.785
        tube(-5.6,y,z,4.1,.706,black,24)
        for k in range(17):
            tube(-7.08+k*.193,y,z,.105,.742,C([iron,steel,iron,gold]),32)
        for k in range(12):
            a=k*pi/6
            tube(-5.71,y+.72*cos(a),z+.72*sin(a),3.5,.054,C([iron,iron,steel]))
        for k in range(4):
            a=-6.82+k*.68
            tube(a,y,z,.078,.795,steel,32)
        for a,l,r,m in [(-7.59,.55,.68,iron),(-7.53,.075,.697,steel),(-7.66,.085,.706,gold),(-7.81,.12,.708,iron),(-7.883,.035,.67,steel),(-7.91,.026,.617,black),(-7.933,.023,.53,brass),(-7.951,.024,.471,iron),(-7.97,.022,.43,brass),(-7.993,.028,.315,hot)]:
            tube(a,y,z,l,r,m,48)
        for k in range(20):
            a=k*pi/10
            tube(-7.73,y+.652*cos(a),z+.652*sin(a),.32,.029,iron)
        for k in range(5):
            x=-6.65+.58*k
            panel(x,y*1.68,z,.53,.31,.74,C(white))
            box(x,y*1.81,z,.41,.1,.27,iron)
            for q in range(6):box(x-.165+q*.063,y*1.861,z,.021,.033,.24,steel)
            panel(x,y,z*1.9,.52,1.02,.22,C(white))
        for k in [-6.35,-4.78]:
            box(k,y*1.75,z,.105,.23,.81,amber)
        for k in [-7.1,-4.1]:
            box(k,y*1.79,z,.087,.08,.044,red)
    service(-5.52,d*1.58,0,3.13,.53,d)
    ports(-5.55,d*1.64,0,2.66,d)
# Engine retaining collars and ribbed central drive
for i in range(20):
    x=-4.12+i*.174
    r=1.06+.22*cos(i*.7)
    loft([x-.07,x+.07],[r*.85]*2,[r*1.12]*2,m=C([iron,steel,black]),N=24)
for a in [-3.91,-3.27,-1.42]:
    for i in range(5):
        p=a+i*.074
        r=[1.26,1.33,1.34,1.33,1.26][i]
        loft([p-.032,p+.032],[r*.99]*2,[r*1.25]*2,m=[steel,white[2],amber,white[2],steel][i],ch=.41)
    for d in [-1,1]:
        for j in [-1,1]:
            panel(a+.14,1.35*d,j*.69,.42,.45,.59,iron)
            box(a+.14,1.58*d,j*.69,.26,.033,.16,steel)
for d in [-1,1]:
    for j in [-1,1]:
        y,z=d*1.26,j*.43
        tube(-2.23,y,z,1.62,.335,steel,24)
        for k in range(10):tube(-2.25+.159*(k-5),y,z,.033,.359,iron,24)
        for k in range(3):tube(-2.29,d*1.61,z+.071*(k-1),1.71,.027,C([gold,iron,steel]))
    panel(-2.17,d*1.44,0,2.03,.61,.28,iron)
    ports(-2.25,d*1.75,0,1.28,d)
# Multideck stepped bow
for x,l,w,h,z in [(1.14,4.25,1.53,1.16,.02),(4.7,2.7,1.32,1.02,.11),(6.84,1.49,1.17,.86,.14),(8.16,1.08,.86,.655,.08)]:
    panel(x,0,z,l,w*2,h*2,iron)
    for d in [-1,1]:
        service(x,d*w,z-.215,l,.52,d)
        ports(x,d*(w+.065),z-.073,l*.88,d)
        for k in range(round(l*2)):
            u=l/round(l*2)
            a=x+u*(k+.5)-l/2
            panel(a,d*(w-.037),z-.598*h,u-.014,.31,.37*h,C(white))
            panel(a,d*(w-.096),z+.378*h,u-.017,.38,.59*h,C(white))
            if R(0,1)<.5:
                box(a,d*(w+.096),z+.48*h,u*.61,.026,.087,iron)
                for j in range(5):box(a+.05*(j-2),d*(w+.116),z+.48*h,.012,.018,.078,steel)
            box(a,d*(w+.123),z-.5*h,u-.037,.021,.036,amber)
            for q in [-1,1]:
                panel(a,d*w*.494,z+q*h,u-.014,w*.72,.24,C(white))
                panel(a,d*w*.874,z+q*h*.796,u-.012,w*.31,.323,C(white))
            if k%3==0:
                box(a,d*w*.52,z+h+.127,u*.71,.43,.045,steel)
                for j in range(7):box(a,d*w*.52+(j-3)*.05,z+h+.151,u*.5,.024,.016,black)
        box(x-l/2+.07,d*(w+.11),z+.38*h,.083,.012,.47*h,amber)
        box(x-l/2+.07,d*(w+.126),z+.36*h,.016,.011,.28*h,black)
        box(x,d*w*.18,z+h+.14,l*.95,.044,.046,iron)
# command citadel
for a,z,l,w,h in [(1.1,1.29,2.52,.89,.39),(.74,1.63,1.03,.62,.38),(.58,1.85,1.63,.74,.18),(.54,2.01,1.43,.62,.095)]:
    panel(a,0,z,l,2*w,h,C(white))
    for d in [-1,1]: ports(a,d*w,z,l*.88,d)
for k in range(18):
    x=R(-.04,1.1);y=R(-.39,.39)
    box(x,y,2.1,.07,.07,.224,iron)
    box(x,y,2.1,.017,.015,R(.27,1.2),steel)
for i in range(28):
    a=i*pi/14
    tube(8.62+R(-.1,.31),cos(a)*.56,.09+sin(a)*.38,R(.17,1.28),R(.009,.046),C([iron,steel,gold]))
for i in range(35):
    x=R(-6.71,6.84); y=R(-.42,.42)
    box(x,y,0,.025,.025,R(2.41,3.42),steel)
# Radiator identification, inspection hatches and life support lamps
for d in [-1,1]:
    for x,l,w,h,z in [(1.14,4.25,1.53,1.16,.02),(4.7,2.7,1.32,1.02,.11),(6.84,1.49,1.17,.86,.14),(8.16,1.08,.86,.655,.08)]:
        for i in range(round(l*2)):
            u=l/round(l*2)
            a=x+u*(i+.5)-l/2
            for j in [-1,1]:
                for k in [-1,1]:
                    box(a+u*.377*j,d*(w+.1),z+(.359+.173*k)*h,.018,.017,.016,iron)
            if 1.1<a<1.8 and x==1.14 and d==-1:continue
            # access studs
            if i%3==0:
                box(a,d*(w+.1),z+.255*h,.175,.017,.048,iron)
                box(a-.046,d*(w+.114),z+.255*h,.026,.018,.03,red)
            else:
                box(a-.128,d*(w+.1),z+.25*h,.076,.016,.031,C([amber,iron]))
                for j in range(6):box(a-.05+j*.026,d*(w+.1),z+.25*h,.014,.016,.034,iron)
            if i%2==0:
                box(a,d*(w+.141),z-.606*h,.302,.012,.062,steel)
                for j in range(9):box(a-.136+.034*j,d*(w+.15),z-.606*h,.022,.016,.041,iron)
        for i in range(int(l/.11)):
            a=x-.5*l+.04+i*.11
            if R(0,1)>.31:box(a,d*(w+.158),z-.094,.034,.016,.018,C([light,light,light,red]))
            if i%5==0:box(a,d*(w+.141),z-.36,.032,.023,.02,light)
    for j in [-1,1]:
        for i in range(23):
            x=-6.89+i*.136
            box(x,d*(1.89),j*1.083,.052,.025,.022,C([light,iron,red,iron]))
        for i in range(19):
            box(-6.92+i*.153,d*1.59,j*.51,.062,.076,.099,steel)
    for i in range(32):
        box(-6.91+i*.09,d*1.51,R(-.184,.184),R(.058,.182),.205,R(.034,.151),C([gold,iron,steel]))
for mat_id in white:
    m=M[mat_id]
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    color=m.diffuse_color[:3]
    b=nodes.get('Principled BSDF')
    n=nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=172.
    n.inputs['Detail'].default_value=4.
    c=nodes.new('ShaderNodeValToRGB')
    ramp=c.color_ramp
    ramp.elements[0].position=.205
    ramp.elements[1].position=.68
    ramp.elements[0].color=(*[t*.32 for t in color],1)
    ramp.elements[1].color=(*[t*1.46 for t in color],1)
    link(n.outputs['Fac'],c.inputs['Fac'])
    link(c.outputs['Color'],b.inputs['Base Color'])
    link(n.outputs['Fac'],b.inputs['Roughness'])

def make_mesh():
    mesh=bpy.data.meshes.new('Argosy')
    mesh.from_pydata(V,[],F)
    for m in M:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',I)
    mesh.update()
    ob=bpy.data.objects.new('Argosy | 71',mesh)
    s.collection.objects.link(ob)
make_mesh()
def aim(ob,v):ob.rotation_euler=(Vector(v)-ob.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Plate')
ob=bpy.data.objects.new('Plate',cam)
s.collection.objects.link(ob)
s.camera=ob
ob.location=(-14,-32,10.3)
aim(ob,(.22,0,0))
cam.type='ORTHO'
cam.ortho_scale=18
for p,e,c,a in [((4,-2,7),7.5,(1,.86,.69),.11),((-7,4,2),5.6,(.46,.7,1),.27),((-5,-1,-2),.65,(.35,.56,1),.18)]:
    bpy.ops.object.light_add(type='SUN',location=p)
    ob=bpy.context.object
    ob.data.energy=e
    ob.data.color=c
    ob.data.angle=a
    aim(ob,(0,0,0))
s.render.filepath='//ship.png' if 'full' in sys.argv else str(path/'trial.png')
if 'full' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(path/'ship.blend'),compress=True)
if 'model-only' not in sys.argv:bpy.ops.render.render(write_still=True)
