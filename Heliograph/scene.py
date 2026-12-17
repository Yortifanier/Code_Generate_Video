"""Blender layout, editorial, motion and camera pass.
Execute from the project folder after maps.py.
"""
import bpy
from mathutils import Matrix,Vector,Quaternion
from math import sin,cos,tau
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='HELIOGRAPH / Four exposures'
s.frame_start=1
s.frame_end=768
s.render.fps=24
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
s.render.engine='CYCLES'
s.cycles.samples=32
s.view_settings.view_transform='AgX'
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.name='01 / probe'
cam.rotation_mode='QUATERNION'
cam.data.clip_start=.001
cam.data.clip_end=1600
s.world=bpy.data.worlds.new('Far field')
s.world.use_nodes=True
def pic(t): return bpy.data.images.load(str(Path(f'build/{t}.jpg').resolve()),check_existing=True)
sky=s.world.node_tree
env=sky.nodes.new('ShaderNodeTexEnvironment')
env.image=pic('stars')
env.location=(-560,200)
sky.links.new(env.outputs[0],sky.nodes.get('Background').inputs[0])
mats={}
for typ,label in enumerate(('Limb / Helios','Blue marble','Saturn','Jupiter','Iron / Mercury','Venus','Regolith / Mars','Uranus','Neptune','Luna','Ring dust')):
    mat=mats[typ]=bpy.data.materials.new(label)
    mat.use_nodes=True; nd=mat.node_tree.nodes; lnk=mat.node_tree.links
    bs=nd.get('Principled BSDF'); bs.inputs['Roughness'].default_value=.67
    a=nd.new('ShaderNodeTexImage')
    a.location=(-640,220)
    a.image=pic(('sun','earth','titan','giant')[typ] if typ<4 else 'flow')
    if typ<4: color=a.outputs[0]
    else:
        c=((.27,.20,.14),(.88,.51,.19),(.72,.22,.09),(.18,.62,.83),(.028,.12,.52),(.44,.42,.39),(.67,.5,.34))[typ-4]
        ramp=nd.new('ShaderNodeValToRGB')
        ramp.location=(-330,150)
        ramp.color_ramp.elements[0].color=(*[e*.24 for e in c],1)
        ramp.color_ramp.elements[1].color=(*c,1)
        lnk.new(a.outputs[0],ramp.inputs[0]); color=ramp.outputs[0]
    lnk.new(color,bs.inputs['Base Color'])
    lnk.new(color,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=4 if typ==0 else .1
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.name='02 / distant key'
sun.data.angle=.07; sun.data.energy=5.0
bpy.ops.object.light_add(type='POINT')
warm=bpy.context.object
warm.name='03 / photosphere'
warm.data.color=(1,.55,.24)
warm.data.shadow_soft_size=.8

def sm(t,a,b):
    v=min(1,max(0,(t-a)/(b-a)))
    return v*v*(3-2*v)
# Type, orbit radius, phase, radius in the atlas shot.
atlas=[(0,0,0,1.13),(4,2.7,.9,.17),(5,3.5,2.7,.26),(1,4.6,-.65,.39),(6,5.9,-1.95,.25),(3,7.8,3.8,.81),(2,9.84,.59,.66),(7,11.55,2.02,.42),(8,13.5,4.62,.53)]
names=['I   / Cassini','II  / Terminator','III / Helios','IV / Palimpsest']
groups=[[(2,0,0,1),(9,2.8,.2,.12),(9,2.66,3.6,.063)],[(1,0,0,1),(9,2.62,2.65,.204)],[(0,0,0,1)],atlas]
rigs=[]
for shot,data in enumerate(groups):
    start=[0,180,360,540][shot]+1
    end=[180,360,540,768][shot]
    s.timeline_markers.new(names[shot],frame=start)
    collection=bpy.data.collections.new(names[shot])
    s.collection.children.link(collection)
    group=[]
    for j,(typ,rho,phi,r) in enumerate(data):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64)
        b=bpy.context.object
        bpy.ops.object.shade_smooth()
        b.name=f'{shot+1}.{j}  {mats[typ].name}'
        b.data.materials.append(mats[typ])
        b['Collapse']=0.0; b['Family']=typ; b['Native radius']=r
        objects=[b]
        if typ==2:
            # Cassini & Encke gaps
            for j1,j2 in ((1.22,1.48),(1.50,1.96),(2.035,2.21),(2.22,2.32)):
                v=[(d*cos(tau*k/256),d*sin(tau*k/256),0.) for d in (j1,j2) for k in range(256)]
                f=[(k,k+256,(k+1)%256+256,(k+1)%256) for k in range(256)]
                me=bpy.data.meshes.new('ice')
                me.from_pydata(v,[],f)
                rim=bpy.data.objects.new('ring',me)
                s.collection.objects.link(rim); rim.parent=b
                rim.data.materials.append(mats[10])
                objects.append(rim)
        for obj in objects:
            for c in list(obj.users_collection):c.objects.unlink(obj)
            collection.objects.link(obj)
            for k,vis in [(1,True),(start,False),(end,False),(end+1,True)]:
                obj.hide_render=obj.hide_viewport=vis
                for p in ('hide_render','hide_viewport'):obj.keyframe_insert(p,frame=k)
        group.append(b)
    rigs.append(group)

out=open('build/takes.txt','w')
last=None
for k in range(768):
    n=min(3,k//180); t=(k-n*180)/24
    u=t/(9.5 if n==3 else 7.5)
    if n==0:
        eye=(-.78+3*u,-(2.95+1.6*u),.22+1.84*u)
        aim=(-.38+.68*u,0,.1)
        sunVec=(-.68,.92,.22)
        roll=.32-.63*u
        q=sm(t,3.35,7.42)
    elif n==1:
        eye=(-.38+.66*u,-(2.04+.94*u+.85*u*u),-.22+2.86*u*u)
        aim=(-.59+.68*u,0,.06)
        sunVec=(.88,-.48,.18)
        roll=-.14+.4*u
        q=sm(t,2.57,6.8)
    elif n==2:
        eye=(1.08-1.5*u,-(1.32+1.42*u*u),.03+1.83*u**3)
        aim=(.51*(1-u),0,.62*(1-u)**1.55)
        sunVec=(.24,.83,.07)
        roll=.27-.71*u
        q=sm(t,2.43,7.4)
    else:
        yaw=.21-1.55*u
        elev=.29+1.08*sm(t,-1,4.8)-1.37*sm(t,4.92,8.92)
        dist=7+36*sm(t,-1,6.25)-14*sm(t,6.3,9.1)
        eye=(dist*sin(yaw)*cos(elev),-dist*cos(yaw)*cos(elev),dist*sin(elev))
        aim=(0,0,0)
        sunVec=(.31,.12,.81)
        roll=-.13+.13*sm(t,4,8)
        q=1.
    cam.location=eye
    cam.data.lens=23.3
    rotation=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll)
    if last is not None and rotation.dot(last)<0: rotation.negate()
    last=rotation
    cam.rotation_quaternion=rotation
    cam.keyframe_insert('location',frame=k+1);cam.keyframe_insert('rotation_quaternion',frame=k+1)
    sun.rotation_euler=(-Vector(sunVec)).to_track_quat('-Z','Y').to_euler()
    sun.keyframe_insert('rotation_euler',frame=k+1)
    warm.data.energy=3800 if n==3 else 0
    warm.data.keyframe_insert('energy',frame=k+1)
    emit=[k,n,t,*cam.location,*[v for col in rotation.to_matrix().col for v in col],cam.data.lens/cam.data.sensor_width,*sunVec,len(groups[n])]
    for j,(typ,rho,phi,r) in enumerate(groups[n]):
        b=rigs[n][j]
        az=phi+t*(.024 if n==3 else .049)
        b.location=(rho*cos(az),rho*sin(az),0)
        b.rotation_euler.z=-tau*.25+(.069*t)+(0.23 if n==2 else 0)
        local=sm(t,4.65,7.44) if typ==9 else q
        rr=r*(1+.44*local)
        b.scale=(rr,rr,r*(1-.996*local))
        b['Collapse']=local
        for prop in ['location','scale','rotation_euler','["Collapse"]']:b.keyframe_insert(prop,frame=k+1)
        emit.extend([typ,*b.location,*b.scale,b.rotation_euler.z,b['Collapse']])
    print(*emit,file=out)
out.close()
s.frame_set(226)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active
        v.region_3d.view_perspective='CAMERA'
        v.overlay.show_overlays=False
        v.shading.color_type='TEXTURE'
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Heliograph.blend').resolve()),compress=True)
