"""Tidemark • Blender 4.3.2. Build the broken ship, animate, write triangle cache."""
import bpy, math, random, struct
from mathutils import Vector, Euler
from pathlib import Path
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parent
scene=bpy.context.scene
scene.render.fps=24
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.frame_end=576
scene.render.resolution_percentage=100
scene.render.engine='CYCLES'
scene.cycles.samples=32
random.seed(71)
def sat(a):
    return min(1,max(0,a))
def ease(t):
    t=sat(t)
    return t*t*(3-2*t)
def move(i,t):
    if i==11:
        dt=t-15
        lift=ease((dt-1.7)/1.4)
        return (dt*.68,dt*.31,-14+lift*(14+.11*sin(3*t))),(.008*sin(2*t),.006*cos(t),.03*sin(.7*t))
    f=ease((t-10.61-i*.09)/4.0)
    g=sat((t-13.20-i*.23)/5.06)
    h=g*g*(2-g)
    k=i-5
    x=1.9*(t-9)-5*h+f*(3.5*k)+h*(i%3-1)*12+sin(1.73*i)*f*5.7
    y=(9.8*k-5)*f*(.9+.82*g)+3.7*sin(i*2.3)*g
    z=.15*sin(.77*t)+i*1.03*f-(max(0,i*4.2-2)+23)*h - max(0,t-20)*3.5+g*1.6*cos(i)
    return (x,y,z), (.007*sin(t*1.1)+h*(1.10+sin(i)*.66),.003*cos(t*.62)+h*.23*cos(i),f*(.048*k+.045*sin(i))+h*.41*sin(3*i))
def camera(t):
    if t<7:
        return (139-10*t,-70+2*t,4.8+.42*sin(t*1.8)+1.3*t), (6*t-7,0,8.0+.43*t),38+t*.7,-.012
    if t<12.5:
        u=t-7
        return (75-15.5*u,-39+1.85*u,6+1.35*u),(46-14.4*u,0,8.7+.96*u),35,-.043+u*.019
    if t<21:
        u=t-12.5
        a=.39-.094*u
        return (14+188*sin(a),-172*cos(a)+32*ease((u-1)/6),28+138*ease((u+.8)/7)),(1,-4,10-.71*u),32-1.32*ease(u/4)+7*ease((u-4)/5),-.112*sin(.7*u)
    u=t-21
    return (-72-4*u,-108-7*u,6-.65*u),(3,0,4.8),42,-.008
cache=(root/'frames.bin').open('wb')
def binary(*f):
    cache.write(struct.pack('<%df'%len(f),*f))
def mat(hexcode):
    c=tuple(int(hexcode[j:j+2],16)/255 for j in range(0,6,2))
    if hexcode not in mats:
        m=bpy.data.materials.new(hexcode)
        m.diffuse_color=tuple(x**2 for x in c)+(1.,)
        m.metallic=.22
        m.roughness=.49
        mats[hexcode]=m
    return hexcode
mats={}
black,blue,iron,paint,rust,glass,cream,yellow,glass2,light,red,white=map(mat,['1A2531','304557','485967','535E60','B64629','102731','E5CFAD','F0A13D','365865','FFCF70','DE4E2A','E1DDCA'])
pal=list(map(mat,['B2472B','8F3320','355266','497073','B98A59','C8672B','AD5532','E4D3B5','58645A']))
verts=[]; faces=[]; cs=[]
def poly(pts,c):
    j=len(verts)
    verts.extend(pts)
    for k in range(1,len(pts)-1):
        faces.append((j,j+k,j+k+1));cs.append(c)
def link(a,b,c):
    for i in range(len(a)):
        poly([a[i-1],a[i],b[i],b[i-1]],c)
def rect(x,y,z,l,w):
    return [(x+a*l*.5,y+b*w*.5,z)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def box(x,y,z,l,w,h,c):
    a,b=(rect(x,y,Z,l,w) for Z in (z-h*.5,z+h*.5))
    link(a,b,c)
    poly(b,c)
    poly(a[::-1],c)
def tube(a,b,r,c,n=5,r2=0):
    a,b=Vector(a),Vector(b)
    d=(b-a).normalized()
    u=d.cross(Vector((1,0,0)) if abs(d.z)>.97 else Vector((0,0,1))).normalized()
    v=d.cross(u)
    dirs=[u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
    aa=[tuple(a+r*l) for l in dirs]
    bb=[tuple(b+(r2 or r)*l) for l in dirs]
    link(aa,bb,c)
    poly(bb,c)
    poly(aa[::-1],c)
def rail(a,b):
    A,B=map(Vector,(a,b)); d=B-A
    N=1+int(d.length/2)
    for i in range(N+1):
        p=A+d*i/N
        tube(p,p+Vector((0,0,1.05)),.041,cream,4)
    for z in (.45,1.):
        q=Vector((0,0,z))
        tube(A+q,B+q,.045,cream,4)
def beam(x,z):
    # bow and transom loft
    L=sat((x-35)/(39+min(z,8)*.7))
    M=sat((-x-47)/(26+min(z,8)*.18))
    return max(.07,(11.55-2*max(0,1-z/3)**2)*(1-.997*L**2.15)*(1-.44*M**3))
def rim(z):
    a=-73-min(z,8)*.18
    b=74+min(z,8)*.7
    X=[a+(b-a)*j/56 for j in range(57)]
    return [(x,-beam(x,z),z)for x in X]+[(x,beam(x,z),z)for x in X[::-1]]
def hull(z1,z2,c):
    link(rim(z1),rim(z2),c)
    poly(rim(z2),iron)
    poly(rim(z1)[::-1],black)
def layout():
    # twin lifeboats, facade decks
    if i==4:
        for x in range(-70,76,4):
            if x<-56 or x>58:
                for s in (-1,1):
                    y=s*beam(x,8)
                    tube((x,y*.84,8.38),(x,y*.84,9.3),.3,black,8)
                    tube((x,y*.84,9.3),(x,y*.84,9.4),.4,iron,8)
        for s in (-1,1):
            pts=[(x,s*beam(x,8)*.984,8.38) for x in range(-72,80,4)]
            for a,b in zip(pts,pts[1:]):rail(a,b)
    if 4<=i<=7:
        z=8.35+(i-4)*3.1
        for j in range(7):
            x=-32+13.15*j
            for k in range(-3,4):
                if i==7 and (j in [1,2,5,6] or k==-3 and j==0):continue
                if i==6 and j in [1,6] and abs(k)>1:continue
                Y=k*2.94
                c=random.choice(pal)
                box(x,Y,z+1.52,12.52,2.82,2.98,c)
                # corrugated container ends
                for side in [-1,1]:
                    xx=x+side*6.29
                    for offset in (-1.23,-.77,-.12,.13,.77,1.23):
                        box(xx,Y+offset,z+1.53,.08,.055,2.88,iron if offset!=.13 else black)
                    for H in (z+.11,z+2.95):box(xx,Y,H,.09,2.83,.085,black)
                if abs(k)==3 or i>5:
                    for s in (-1,1):
                        if s*k<0:continue
                        for n in range(30):
                            xx=x+(.5-(n+.5)/30)*12.43
                            yy=Y+s*1.424
                            poly([(xx-.09,yy,z+.19),(xx+.09,yy,z+.19),(xx+.09,yy,z+2.85),(xx-.09,yy,z+2.85)][::s],c)
                            poly([(xx-.09,yy,z+.19),(xx-.09,yy+s*.048,z+.19),(xx-.09,yy+s*.048,z+2.85),(xx-.09,yy,z+2.85)],iron)
                        yy=Y+s*1.48
                        box(x+4.1,yy,z+2.43,2.35,.025,.22,cream)
                        box(x+3.4,yy,z+2.07,.76,.025,.13,cream)
        for j in [1,3,5]:
            x=-38.6+j*13.15
            for s in (-1,1):
                y=10.9*s
                box(x,y,z+1.56,.51,.48,3.1,iron)
                box(x,y,z+1.56,.2,.55,3.1,yellow)
                if i<7:
                    for d in (-1,1):
                        tube((x+d*2,y,z),(x,y,z+3),.055,paint)
    if 4<=i<=9:
        z=8.35+(i-4)*3.1
        w=[17,16,14,13,21,16][i-4]
        X=-49-.28*(i-4)
        l=15-.85*(i-4)
        box(X,0,z+1.45,l,w,2.88,cream)
        box(X,0,z+.15,l+1.8,w+1.8,.3,iron)
        for side in [-1,1]:
            y=side*w*.5
            rail((X-l*.5-.9,y+.82*side,z+.32),(X+l*.5+.9,y+.82*side,z+.32))
            for j in range(7):
                box(X-l*.5+1+j*(l-2)/6,y+side*.05,z+1.84,.66 if i<8 else 1.32,.15,1.07,light if random.random()<.11 else glass)
            for j in range(12):
                box(X+side*(l*.5+.036),w*(j/12-.46),z+1.84,.13,.69 if i<8 else w/12*.84,.98 if i<8 else 1.52,glass2 if random.random()>.28 else glass)
            if i==5:
                y=side*9.96
                tube((X-3,y,z+1.7),(X+3,y,z+1.7),1.06,red,10)
                for s in (-1,1):
                    tube((X+s*3,y,z+1.7),(X+s*4,y,z+1.7),1.06,red,10,.3)
                    box(X+s*2.57,y,z+1.58,.23,2.3,2.96,cream)
                box(X,y,z+2.13,4,1.92,.5,glass)
            if i<8:
                rail((X+l*.5+.8,0,z+.32),(X+l*.5+.8,side*(w*.5+.88),z+.32))
        if i==9:
            box(X,0,z+3,l+1,w+1,.3,cream)
            rail((X+l*.5+.4,-w/2,z+3.15),(X+l*.5+.4,w/2,z+3.15))
            for s in (-1,1):box(X+l*.5+.55,s*7,z+2.97,.3,.4,.21,light)
    if 4<=i<=8:
        z=8.35+(i-4)*3.1
        box(-60,0,z+1.55,5.7,6.1,3.08,red if i in [6,7] else black)
        for s in (-1,1):
            for j in range(8):
                box(-60-j*.56+1.96,s*3.12,z+1.55,.18,.19,3.08,black if i!=7 else cream)
        if i==8:
            for j in (-1,1):
                tube((-60,1.3*j,z+3),(-60,1.3*j,z+3.85),1.15,black,10)
    for x,h in [(61,13),(-14,22),(25,22),(-52,33)]:
        if x==-52 and i!=10:continue
        if x!=-52 and i==10:continue
        z=max(F[i],8.35)
        if z>h or F[i+1]<=z:continue
        m=min(h,F[i+1])
        tube((x,0,z),(x,0,m),.26 if x!=-52 else .18,cream,7,.2)
        for s in (-1,1):
            d=(h-z)/(h-(26.95 if x==-52 else 8.35))
            a=(h-m)/(h-(26.95 if x==-52 else 8.35))
            tube((x+.4,8*s*d,z),(x+.4,8*s*a,m),.044,black,4)
        if m==h:
            box(x,0,h-1,.32,7,.23,cream)
            for s in (-1,1):
                box(x,3.45*s,h-.85,.4,.4,.4,light)
            tube((x,0,h),(x,0,h+2.68),.08,iron,4)
            box(x,0,h+2.65,.28,.28,.3,red)
    if i==10:
        for j in range(-3,4):
            x=-49+random.uniform(-1,1)
            y=j*1.9
            h=28+random.random()*4.8
            tube((x,y,26.95),(x,y,h),.045,black,4)
        for s in (-1,1):
            tube((-54,s*6,27),(-54,s*6,28.2),.34,iron,8)
            tube((-54,s*6,28.2),(-54,s*6,29.4),.89,white,12,.75)
            tube((-54,s*6,29.4),(-54,s*6,29.94),.75,white,12,.12)
        box(-52,0,30,.38,8.42,.39,white)
        for j in (0,1):
            box(-52,0,32+j*2,.34,5-j,.26,cream)
F=[-3,1.8,4.1,6.3,8.35,11.45,14.55,17.65,20.75,23.85,26.95,44]
for i in range(12):
    verts.clear();faces.clear();cs.clear()
    if i<4:
        z,m=F[i],F[i+1]
        if i==0:
            hull(z,1.43,rust);hull(1.43,m,black)
        elif i==3:
            hull(z,8.05,blue)
            hull(8.05,m,cream)
        else: hull(z,m,blue)
        if i==3:
            for s in (-1,1):
                for x in range(-69,68,2):
                    if -40<x<50 and x%8!=1:continue
                    y=s*beam(x,7.41)
                    tube((x,y-.28*s,7.44),(x,y+.12*s,7.44),.23,black,8)
                    tube((x,y+.12*s,7.44),(x,y+.14*s,7.44),.116,light if x%9==0 else iron,8)
                for x in range(-69,52,3):
                    y=s*beam(x,7)
                    box(x,y,7.98,1.07,.22,.153,light if x%12==0 else black)
        if i==2:
            for s in (-1,1):
                for x in (-58,-57,35,36):
                    for j in range(8):
                        box(x,s*beam(x,5.3),4.27+.25*j,.36,.095,.09,cream)
                x=67
                y=beam(x,5.6)*s
                tube((x,y-.49*s,5.24),(x,y+.3*s,5.24),.74,black,12)
                tube((x,y+.31*s,5.24),(x,y+.96*s,5.24),.34,iron,10)
    if i==2:
        # Name hand lettered on both flanks
        letters={"T":"11111001000010000100001000010000100","I":"11111001000010000100001000010011111","D":"11110100011000110001100011000111110","E":"11111100001000011110100001000011111","M":"10001110111010110101100011000110001","A":"01110100011000111111100011000110001","R":"11110100011000111110101001001010001","K":"10001100101010011000101001001010001"}
        for ss in [-1,1]:
            for j,letter in enumerate("TIDEMARK"):
                for n,v in enumerate(letters[letter]):
                    if v!="1":continue
                    xx=47-ss*(j*1.61+n%5*.21)
                    zz=5.99-n//5*.23
                    yy=beam(xx,zz)*ss
                    box(xx,yy,zz,.22,.21,.24,white)
    if i<11:layout()
    else:
        # The broken deck that drifts past the stern after the impact
        for j in range(150):
            x=random.uniform(-43,57)
            y=random.uniform(-46,27)
            c=random.choice(pal)
            z=.38*sin(x*.26)+.21
            box(x,y,z,random.uniform(.8,5.7),random.uniform(.35,1.2),random.uniform(.16,.47),c)
            if j%16==0:
                box(x,y,z+.26,1.2,1.1,.31,cream)
                box(x,y,z+.43,.79,.69,.1,black)
        # A loose enclosed tender with a blinking rescue lamp
        x,y=-25,-35
        a,b=(x-3,y,1),(x+3,y,1)
        tube(a,b,1.33,red,14)
        tube(a,(x-4.21,y,1),1.33,red,14,.25)
        tube(b,(x+4.21,y,1),1.33,red,14,.25)
        for j in range(-6,7):
            for side in [-1,1]:
                box(x+.41*j,y+side*1.209,1.49,.35,.135,.28,glass)
                box(x+.41*j,y+side*1.31,.71,.42,.1,.15,black)
        for j in [-2.66,2.66]:
            tube((x+j,y,1),(x+j+.21,y,1),1.36,cream,14)
        box(x,y,2.23,1.8,1.09,.24,white)
        tube((x,y,2.23),(x,y,2.95),.06,black)
        box(x,y,2.95,.16,.16,.19,light)
    mesh=bpy.data.meshes.new('Frame %02d'%i)
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('Rift.%02d'%i,mesh)
    scene.collection.objects.link(ob)
    for color in mats.values():mesh.materials.append(color)
    ids={k:j for j,k in enumerate(mats)}
    mesh.polygons.foreach_set('material_index',[ids[c] for c in cs])
    # Geometry is static in local space; preserve frame-by-frame world transforms.
    print(i,len(faces))
    binary(len(faces))
    for (a,b,c),col in zip(faces,cs):
        binary(*verts[a],*verts[b],*verts[c],*[int(col[k:k+2],16) for k in (0,2,4)])
    for frame in range(576):
        ob.location,ob.rotation_euler=move(i,frame/24)
        binary(*ob.location,*ob.rotation_euler)
        if frame%4==0 or frame==575:
            for a in ['location','rotation_euler']:ob.keyframe_insert(a,frame=frame+1)
bpy.ops.object.camera_add()
cam=scene.camera=bpy.context.object
cam.name='A • Estuary'
for frame in range(576):
    loc,look,lens,roll=camera(frame/24)
    binary(*loc,*look,lens,roll)
    cam.location=loc
    q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y')
    cam.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler()
    cam.data.lens=lens
    for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=frame+1)
    cam.data.keyframe_insert('lens',frame=frame+1)
cache.close()
sea=bpy.data.materials.new('Ocean')
sea.diffuse_color=(.046,.123,.168,1.)
sea.metallic=.81
sea.roughness=.21
bpy.ops.mesh.primitive_plane_add(size=5000)
bpy.context.object.name='Sea level • proxy'
bpy.context.object.data.materials.append(sea)
bpy.ops.object.light_add(type='SUN',rotation=(.56,-1.12,-.34))
bpy.context.object.data.energy=6
bpy.context.object.data.color=(1,.59,.28)
scene.world=bpy.data.worlds.new('Dusk')
scene.world.color=(.28,.32,.45)
scene.frame_set(48)
for sec,label in [(0,'I • Quay'),(7,'II • Echo'),(12.5,'III • Slip'),(21,'IV • Hush')]:
    scene.timeline_markers.new(label,frame=int(sec*24)+1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tidemark.blend'),compress=True)
