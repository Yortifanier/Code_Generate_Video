"""Generate the editable lift and export the camera, materials and triangle stream."""
import bpy,os,sys,math
from pathlib import Path
from mathutils import Vector, Quaternion
import numpy as np
from math import cos,sin,pi
src=Path(__file__).resolve().parent
os.chdir(src)
sys.path.insert(0,str(src))
import cabin,platform_models as yard
bpy.ops.wm.read_factory_settings(use_empty=True)
Path('build').mkdir(exist_ok=True)
s=bpy.context.scene
s.name='MERIDIAN 03   /   Day Arc'
s.frame_start=1;s.frame_end=720;s.render.fps=24
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.samples=12
s.world=bpy.data.worlds.new('Sky fill')
s.world.color=(.18,.22,.31)
s.render.filepath='//build/preview'
base=yard.base()
lift=cabin.create()
high=yard.station()
def cables():
    out=[]
    m=yard.Module('Guideways / ground',yard.kit(),out)
    for x in [-9,9]:
        m.cyl((x,0,470),.29,940,'graphite',24)
        for i in range(14):
            a=2*pi*i/14
            m.cyl((x+.29*cos(a),.29*sin(a),470),.062,940,'plate' if i%3 else 'metal',8)
        for k in range(1,93):
            m.cyl((x,0,k*10),.354,.14,'iron',18)
            if k%5==0:m.cyl((x,0,k*10+.18),.36,.063,'GlowWarm',16)
    m.finish()
    other=yard.Module("Parallel track",yard.kit(),out)
    for x in (9,27):
        for j in range(3):
            other.cyl((x+(j-1)*.156,-18,506),.066,860,"graphite" if j==1 else "metal",10)
    other.finish()
    m=yard.Module('Guideways / orbit',yard.kit(),out)
    for d in [-1,1]:
        m.cyl((0,0,.84*d),.14,3400,'plate',12,0)
        for j in range(-14,21):
            m.cyl((j*12,0,.84*d),.18,.39,'GlowWarm',10,0)
    m.finish()
    return out
ground,other,orbital=cables()
def export(name,objects):
    parts=[]
    for obj in objects:
        mesh=obj.data
        mesh.calc_loop_triangles()
        v=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',v.ravel())
        n=len(mesh.loop_triangles)
        ix=np.empty((n,3),'i')
        mesh.loop_triangles.foreach_get('vertices',ix.ravel())
        mi=np.empty(n,'i')
        mesh.loop_triangles.foreach_get('material_index',mi)
        normals=np.empty((n,3),'f')
        mesh.loop_triangles.foreach_get('normal',normals.ravel())
        palette=[]
        for m in mesh.materials:
            node=m.node_tree.nodes.get('Principled BSDF')
            p=node.inputs
            palette.append([*m.diffuse_color[:3],float(m.name.startswith('Glow')),p['Metallic'].default_value,p['Roughness'].default_value])
        attrib=np.column_stack((normals,np.array(palette,'f')[mi]))
        parts.append(np.concatenate((v[ix].reshape(-1,3),np.repeat(attrib,3,axis=0)),axis=1))
    mesh=np.vstack(parts)
    mesh.astype('<f4').tofile('build/'+name+'.bin')
    print(name,len(mesh)//3,'triangles',mesh[:,:3].min(0),mesh[:,:3].max(0))
export('basin',base)
export('lift',[lift])
export('strand',[ground,other])
export('station',high+[orbital])
for ob in high+[orbital]:ob.location.z=2400
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.name='Day Arc | camera'
cam.rotation_mode='QUATERNION'
cam.data.clip_end=1100
s.camera=cam
bpy.ops.object.light_add(type='SUN', location=(12,-15,34))
sun=bpy.context.object;sun.data.energy=4;sun.data.angle=.03
for sec,label in [(0,'01  Ground control'),(4.5,'02  Ignition'),(10,'03  Cumulus'),(15,'04  Kármán line'),(21,'05  High port')]:
    s.timeline_markers.new(label,frame=1+round(24*sec))
def ease(x):return x*x*(3-2*x)
def setup(t):
    z=9+max(0,t-4.7)**2*1.025
    if t<4.5:
        v=t/4.5
        return (12-17*v,-28-2*v,1.61+v*1.8),(0,0,6.1+v*2.15),29+v*5,-.027+.038*v,z
    if t<10:
        v=(t-4.5)/5.5
        return (-11+13*v,-31-6*v,z-4-v*6),(0,0,z-1.05),36-v*4,.035+v*.028,z
    if t<15:
        v=(t-10)/5
        return (21-12*v,-31+v*4,z-12+v*14),(0,0,z-.3),29+v*5,.135-.16*v,z
    if t<21:
        v=(t-15)/6
        return (-26-19*v,-25+v*13,z+6+v*6),(2,-2.8,z),37+v*1.7,-.07-.054*v,z
    v=(t-21)/9
    distance=74+82*(1-(1-v)**1.75)
    az=.90-v*.356
    pos=Vector((-distance*cos(az),-distance*sin(az),17-v*18))
    target=Vector((27+v*217,0,3-4*v))
    return tuple(pos),tuple(target) ,27.5+v*1.75,.055+.058*v,z
track=[]
for i in range(720):
    t=i/24;f=i+1
    eye,focus,lens,roll,z=setup(t)
    delta=Vector((0,0,2400 if t>=21 else 0))
    cam.location=Vector(eye)+delta
    cam.rotation_quaternion=(Vector(focus)-Vector(eye)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),roll)
    cam.data.lens=lens
    lift.location.z=z
    light=Vector((.72,-.58,.64) if t<10 else (1,-.41,.54) if t<21 else (-.12,-.81,.52)).normalized()
    sun.rotation_euler=(-light).to_track_quat('-Z','Y').to_euler()
    for ob,attr in [(cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens'),(lift,'location'),(sun,'rotation_euler')]:
        ob.keyframe_insert(data_path=attr,frame=f)
    track.append([*eye,*np.asarray(cam.rotation_quaternion.to_matrix()).ravel(),lens/36,z,*light])
np.save('build/track.npy',np.array(track,'f'))
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.overlay.show_overlays=False
            a.spaces.active.shading.color_type='MATERIAL'
            a.spaces.active.clip_end=6000
s.frame_set(128)
bpy.ops.wm.save_as_mainfile(filepath=str(src/'Meridian.blend'),compress=True)
