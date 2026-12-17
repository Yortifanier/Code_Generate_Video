"""Meridian of Ash: geometry and blocking. Run with Blender 4.3 in background mode."""
import bpy, struct, math, random
from math import *
from mathutils import Vector, Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parent
random.seed(445)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
s.frame_start=1
s.frame_end=32*24
s.render.resolution_x,s.render.resolution_y=1280,720
s.world=bpy.data.worlds.new('Dust')
s.world.color=(.64,.355,.16)
ink=0x24232a
lacquer=0x411b19
black=0x16151b
red=0xb5341b
plate=0x504d4c
bronze=0xb07e41
gold=0xefd185
stone=0x956348
coal=0x343137
white=0xf6deb6
mats={}
def mat(c):
    if c not in mats:
        m=mats[c]=bpy.data.materials.new('Enamel %06x'%c)
        m.diffuse_color=[(((c>>q)&255)/255)**2.2 for q in [16,8,0]]+[1.]
        m.metallic=.5 if c in (plate,bronze,gold) else .12
        m.roughness=.36
    return mats[c]
v=[];f=[];colors=[]
def face(ids,c):
    f.append(ids);colors.append(c)
def hull(layers,c):
    b=len(v);n=len(layers[0])
    for i,layer in enumerate(layers):
        v.extend(layer)
        if i:
            k=b+i*n
            for j in range(n):
                l=(j+1)%n
                face([k-n+j,k-n+l,k+l,k+j],c)
    face(list(reversed(range(b,b+n))),c);face(list(range(len(v)-n,len(v))),c)
def box(x,y,z,w,d,h,c,taper=1):
    hull([[(x+i*w*t,y+j*d*t,z+k*h) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]] for k,t in [(-.5,1),(.5,taper)]],c)
def lathe(x,y,profile,c,n=10):
    hull([[(x+w*cos(2*pi*i/n),y+d*sin(2*pi*i/n),z) for i in range(n)]for z,w,d in profile],c)
def rod(a,b,r,c,n=6,taper=1):
    a,b=map(Vector,(a,b));along=(b-a).normalized()
    X=along.orthogonal().normalized()*r;Y=along.cross(X)
    hull([[p+t*(cos(i*tau/n)*X+sin(i*tau/n)*Y) for i in range(n)] for p,t in [(a,1),(b,taper)]],c)
out=open(ROOT/'prototypes.bin','wb')
prototypes=bpy.data.collections.new('Prototypes • instancing library')
library={}
def save(name):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f)
    ob=bpy.data.objects.new(name,m);prototypes.objects.link(ob);library[name]=ob
    palette=list(dict.fromkeys(colors))
    for c in palette:m.materials.append(mat(c))
    for p,c in zip(m.polygons,colors):p.material_index=palette.index(c)
    m.calc_loop_triangles()
    out.write(struct.pack('<I',len(m.loop_triangles)))
    for tri in m.loop_triangles:
        out.write(struct.pack('<9fI',*[a for i in tri.vertices for a in m.vertices[i].co],colors[tri.polygon_index]))
    v.clear();f.clear();colors.clear()
for detail in [True,False]:
    for side in [-1,1]:
        x=side*.133
        box(x,.04,.056,.161,.316,.104,black,.82)
        rod((x,0,.087),(x,0,.72),.088,ink,8 if detail else 4,1.18)
        rod((side*.247,0,1.367),(side*.308,.017,1.056),.094,ink,8 if detail else 4)
        rod((side*.308,.017,1.056),(side*.37,.165,1.215),.088,coal,8 if detail else 4,.65)
        if detail:
            for h in [.15,.22,.29,.36,.43]:
                rod((x,0,h),(x,0,h+.025),.099,plate,8)
            for i in range(4):
                rod((side*(.25+i*.011),0,1.41-.06*i),(side*(.263+i*.011),0,1.35-.06*i),.131-.006*i,plate if i else bronze,8)
            box(side*.368,.166,1.216,.105,.113,.129,stone)
    lathe(0,0,[(.48,.335,.211),(.92,.23,.146),(1.354,.265,.159),(1.495,.136,.112)],coal,10 if detail else 5)
    lathe(0,0,[(.888,.256,.17),(.991,.25,.17)],lacquer,10 if detail else 5)
    lathe(0,0,[(1.409,.232,.17),(1.504,.162,.146)],red,10 if detail else 5)
    lathe(0,.025,[(1.47,.077,.09),(1.597,.129,.139),(1.763,.115,.12)],stone,8 if detail else 4)
    lathe(0,0,[(1.586,.151,.181),(1.719,.158,.183),(1.808,.121,.115),(1.846,.051,.064)],ink,12 if detail else 5)
    lathe(0,0,[(1.813,.045,.046),(1.957,.067,.065)],black,8 if detail else 4)
    if detail:
        lathe(0,0,[(1.619,.169,.185),(1.64,.17,.18)],bronze,12)
        lathe(0,-.075,[(1.352,.192,.15),(1.615,.153,.111)],ink)
        rod((-.125,0,1.9),(.12,0,1.9),.012,gold,6)
        for i in range(8):
            for j in range(16):
                a=(j+.5)*tau/16
                r=.249+.016*max(0,4-i)+.01*max(0,i-4);z=.543+i*.113+(.04 if i>=4 else 0)
                x=r*cos(a);y=r*.661*sin(a)
                box(x,y,z,.09*abs(sin(a))+.024,.07*abs(cos(a))+.024,.106,random.choice([0x433f40,0x555154,0x363338]),.92)
                if j%2==0:box(x*1.104,y*1.135,z+.022,.016,.02,.017,bronze)
        box(0,-.215,1.288,.093,.031,.392,red)
        box(0,-.243,1.35,.057,.018,.06,gold)
    save('Lamellar guard' if detail else 'Distant guard')
# tiered gate, hipped eaves deflected at four corners
for z,w,d,h,c in [(2,23,16,4,stone),(4,21,15,.6,bronze),(6.5,16,10,5,red),(9,20,12,.65,black),(12,11,7,5,lacquer)]:
    box(0,0,z,w,d,h,c,.88)
for z,w,d in [(9,26,16),(14,19,12),(18,12,9)]:
    if z==18:box(0,0,16,8,5,4,red)
    for side in [-1,1]:
        for i in range(-4,5):
            x=i*w*.093
            box(x,side*d*.318,z-1.91,.55,.63,4.2,lacquer)
            box(x,side*d*.33,z-.42,1.11,1.34,.63,bronze)
            for dy in [1.66,1.92]:
                box(x,side*d*.321,z-dy,1.2,.26,.174,gold)
        box(0,side*d*.338,z-3.38,w*.83,.43,.39,ink)
    box(0,0,z-.195,w*.896,d*.871,.533,red)
    box(0,0,z,w*.94,d*.922,.27,bronze)
    for j in range(2):
        layers=[]
        for k,t in [(0,1),(.36,.72),(1.59,.375),(2.27,.11)]:
            layers.append([(x*w*(.29+.71*t),y*d*t,z+k+j*.094+.87*t*t)for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
        hull(layers,bronze if j==0 else ink)
    for a in [-1,1]:
        for b in [-1,1]:
            rod((w*.365*a,0,z+2.34),(w*.525*a,d*.537*b,z+1.09),.178,bronze,5,.5)
            rod((w*.499*a,d*.507*b,z+.96),(w*.568*a,d*.579*b,z+1.74),.167,ink,5,.33)
    box(0,0,z+2.49,w*.43,.46,.302,ink)
save('Gate of bronze')
# horse
for x in [-.21,.21]:
    for y in [-.64,.64]:
        rod((x,y,1.264),(x,y*1.27,.61),.119,coal,7,.61)
        rod((x,y*1.27,.61),(x,y*1.04-.058,.108),.069,ink,7,.72)
        box(x,y*1.04-.043,.074,.142,.196,.136,black)
lathe(0,0,[(.941,.235,.73),(1.307,.422,1.025),(1.607,.27,.82)],lacquer,12)
lathe(0,-.05,[(1.102,.447,.574),(1.588,.421,.63),(1.684,.276,.591)],red)
rod((0,.578,1.32),(0,1,2.123),.344,lacquer,10,.522)
rod((0,.95,2.18),(0,1.53,1.806),.217,coal,10,.556)
for x in [-.087,.087]:
    rod((x,1,2.27),(x,.97,2.506),.073,ink,5,.123)
    rod((x*2.52,1,2.12),(x*1.83,1.351,1.892),.023,bronze)
rod((0,-.822,1.43),(.05,-1.28,.422),.067,black,8,2.41)
save('Chariot horse')
for i in range(30):
    u=i/30
    box(-.02,.1*sin(u*10),3.466+u*.074,2.3,.04,.085,red if i<2 or i>27 else ink)
rod((0,0,0),(0,0,6.15),.067,bronze)
save('Insignia')
out.close()
def link(asset,p,group=None):
    ob=library[asset].copy()
    s.collection.objects.link(ob);ob.location=p;ob.parent=group
    return ob
def smooth(u):
    u=min(1,max(0,u));return u*u*(3-2*u)
def rise(t):return 510*smooth((t-16)/16)
def shot(t):
    if t<6:
        a=t/6;return ((2.0+a*1.3,2.32+a*.54,.81+a*.58),(.78-.6*a,1,.255+.106*a),0, .9+.23*a)
    if t<12:
        a=(t-6)/6;return ((-5-a*13,-8+90*a,4+67*a*a),(.27-.33*a,1,-.07-.67*a),-.18*a,1.18)
    if t<16:
        a=(t-12)/4;return ((-50,385+146*a,462+413*a),(.33,.061,-1),-.37+.77*a,.95)
    if t<26:
        a=(t-16)/10;u=smooth(a);theta=u*1.744
        return ((-28+44*a,143-530*u,rise(t)+239*cos(theta)+24),(.11*sin(theta),sin(theta)+.012,-cos(theta)),.036*sin(u*pi),1.0)
    a=(t-26)/6
    return ((0,-64-118*a,rise(t)-19-97*a),(.176-.18*a,1,.303+.187*a),.04+2.96*smooth(a),1.11)
bpy.ops.object.empty_add(type='PLAIN_AXES')
g=bpy.context.object;g.name='The rising court'
# Screen-space simplification lives in ash.cpp. The editable scene uses shared
# much lighter rehearsal blocks for interactive scrubbing and flag timing.
def stage_object(data,name,position,parent=g):
    ob=bpy.data.objects.new(name,data)
    s.collection.objects.link(ob);ob.location=position;ob.parent=parent
    return ob
def place_blocks():
    pulse=[]
    for index in range(16):
        m=bpy.data.materials.new('Silk pulse %02d'%index)
        for fr in range(1,770,3):
            bit=abs(remainder(index/16-.31*((fr-1)/24),1))
            k=smooth((.23-bit)*19)
            m.diffuse_color=(.013+.907*k,.012+.722*k,.018+.501*k,1)
            m.keyframe_insert(data_path='diffuse_color',frame=fr)
        pulse.append(m)
    # One control tile is a full 20x20 close-up group. In distant tiles
    # one low-poly proxy stands for a cell of four guards.
    def tile(close):
        v=[];f=[];ids=[]
        def plane(a,b,c,d,slot):
            i=len(v);v.extend((a,b,c,d));f.append((i,i+1,i+2,i+3));ids.append(slot)
        step=1 if close else 2
        for i in range(0,20,step):
            for j in range(0,20,step):
                x=4+i*2+.37;y=4+j*2+.17
                phase=round(.2*(i+j))
                if close:
                    link('Lamellar guard' if j<4 else 'Distant guard',(x-.37,y-.17,0),g)
                    plane((x-.018,y,0),(x+.018,y,0),(x+.018,y,3.07),(x-.018,y,3.07),17)
                    for l in range(9):
                        def corner(k,z):
                            return (x+1.22*k/9,y+.31*k/9+.126*sin(.68*k),z+.045*sin(.74*k))
                        plane(corner(l,2.15),corner(l+1,2.15),corner(l+1,3),corner(l,3),phase)
                else:
                    for dx,dy in [(.7,0),(0,.7)]:
                        plane((x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.6,y+dy*.6,2.72),(x-dx*.6,y-dy*.6,2.72),16)
                    plane((x-1.24,y-1.1,2),(x+1.42,y-1,2),(x+1.42,y+1.13,3),(x-1.24,y+1.15,3),phase)
        m=bpy.data.meshes.new('Signal court' if close else 'Distant clock')
        m.from_pydata(v,[],f)
        for slot in pulse+[mat(ink),mat(bronze)]:m.materials.append(slot)
        for p,c in zip(m.polygons,ids):p.material_index=c
        return m
    stage_object(tile(True),'Close field',(0,0,0))
    master=tile(False)
    groups=[]
    for i in range(4):
        m=master.copy()
        for j in range(16):
            m.materials[j]=pulse[(j+12*i)%16]
        groups.append(m)
    for ix in range(-16,17):
        for iy in range(28):
            if ix==0 and iy==0:continue
            a=stage_object(groups[(ix+iy)%4],'Signal block',(46*ix,46*iy,0))
            if abs(ix)<10 and iy<12:
                a.keyframe_insert(data_path='location',frame=432)
                a.location.z=random.uniform(-11,11)
                a.keyframe_insert(data_path='location',frame=595)
                a.location.z+=random.uniform(-10,155)
                a.rotation_euler[1]=random.uniform(-.61,.61)
                a.keyframe_insert(data_path='location',frame=768)
                a.keyframe_insert(data_path='rotation_euler',frame=768)
                a.rotation_euler[1]=0
                a.keyframe_insert(data_path='rotation_euler',frame=550)
    for ix in range(-6,7):
        for iy in range(0,7,3):
            x=46*ix;y=iy*46
            if ix%3==0:
                ob=link('Gate of bronze',(x,y+17,0),g)
                ob.keyframe_insert(data_path='location',frame=541)
                ob.location.z+=random.random()*153
                ob.keyframe_insert(data_path='location',frame=768)
            link('Insignia',(x,y,0),g)
            ob=link('Chariot horse',(x+1.2,y-.5,0),g)
            ob.keyframe_insert(data_path='location',frame=480)
            ob.location.z+=random.random()*83
            ob.keyframe_insert(data_path='location',frame=768)
place_blocks()
def place_suns():
    for k in range(3):
        u=k-1
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16)
        ob=bpy.context.object;ob.name='Star %d'%(k+1)
        m=bpy.data.materials.new('Sun %d'%k);m.use_nodes=True
        bsdf=m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Emission Color'].default_value=(1,.625,.311,1)
        bsdf.inputs['Emission Strength'].default_value=4.8
        m.diffuse_color=(1,.7,.38,1)
        ob.data.materials.append(m)
        for i in range(0,769,6):
            t=i/24
            off=.136*(1-smooth((t-1)/17))
            dx=.129+u*.168+.017*sin(t*.18)+.262*smooth((6-t)/5)
            dz=.204+.035*u+off*(-.54 if k==1 else .6)+.156*smooth((6-t)/5)+.489*smooth((t-25)/6)
            ob.location=Vector(shot(t)[0])+Vector((dx,1,dz)).normalized()*4200
            radius=4200*(.024,.096,.038)[k]*(1+.29*smooth((t-12)/14))
            ob.scale=(radius,)*3
            ob.keyframe_insert(data_path='location',frame=i+1)
            ob.keyframe_insert(data_path='scale',frame=i+1)
place_suns()
for frame,name in [(1,'Flags'),(145,'Outward'),(289,'Circuit'),(385,'Lift'),(625,'Release')]:
    s.timeline_markers.new(name,frame=frame)
bpy.ops.mesh.primitive_plane_add(size=3500)
bpy.context.object.data.materials.append(mat(stone))
bpy.ops.object.light_add(type='SUN',location=(3,7,22),rotation=(1,.39,-.33));bpy.context.object.data.energy=4
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
cam.data.clip_end=6000
cam.rotation_mode='QUATERNION'
with open(ROOT/'camera.txt','w') as file:
    for fr in range(32*24):
        t=fr/24;p,d,r,f=shot(t)
        print(*p,*d,r,f,rise(t),file=file)
        if fr%6==0 or fr%24==23:
            g.location.z=rise(t);g.keyframe_insert(data_path='location',frame=fr+1)
            cam.location=p;cam.rotation_quaternion=(Vector(d).to_track_quat('-Z','Y')@Matrix.Rotation(r,4,'Z').to_quaternion())
            cam.data.lens=36/f
            cam.data.keyframe_insert(data_path='lens',frame=fr+1)
            for key in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=key,frame=fr+1)
s.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active
            a.clip_end=6000
            a.shading.color_type='MATERIAL'
            a.region_3d.view_perspective='CAMERA'
            a.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Dynasty.blend'),compress=True)
