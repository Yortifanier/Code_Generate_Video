"""Argosy / Formation · editable Blender layout.

blender -b -t 2 -P formation.py
Uses the adjacent ship.blend. Frame 1 corresponds to t=0. All measures
use the projected frame of the fleet, so the heading and camera can be
retimed without reorienting 80 animated object copies.
"""
from math import sin, cos, pi, radians, sqrt, exp, log, atan2
from pathlib import Path
import random
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root / 'ship.blend'))
scene = bpy.context.scene
scene.name = '来信 | Formation · layout'
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 24 * 312
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.filepath = '//layout/shot_'
scene.cycles.samples = 6
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = False
scene.render.use_persistent_data = True
rnd = random.Random(699)

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

def obj(coll, name, data=None, parent=None):
    o = bpy.data.objects.new(name, data)
    coll.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o

def surface(name, rgb, power=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb,1)
    if power:
        p.inputs['Emission Color'].default_value = (*rgb,1)
        p.inputs['Emission Strength'].default_value = power
    else:
        p.inputs['Metallic'].default_value = 1
        p.inputs['Roughness'].default_value = .009
    return mat

def key(o, prop, value, t):
    setattr(o, prop, value)
    o.keyframe_insert(data_path=prop, frame=1 + round(24*t))

def linear(o):
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'

def marker(name, t):
    scene.timeline_markers.new(name,frame=1+round(t*24))

def scale_keys(o, t, timing):
    for dt, a in timing:
        key(o, 'scale', (a,a,a), t+dt)
    linear(o)

def poly_mesh(name, verts, faces, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    m.materials.append(mat)
    return m

stage = collection('00 · Optics')
probe_group = collection('01 · Mirror')
fx = collection('03 · Flares')
camera = scene.camera
camera.name = '00 | Retreat'
camera.data.clip_end = 1000
camera.data.clip_start = .01
system = obj(stage, 'Fleet coordinate frame')
system.rotation_euler = camera.rotation_euler
basis = system.rotation_euler.to_quaternion()
plate = bpy.data.objects['Argosy | 71']
shipmesh = plate.data
shipmesh.name = 'Argosy | Linked hull'
bpy.data.objects.remove(plate,do_unlink=True)

# A cold step between the shaded hemisphere and the illuminated one.
# Only reflected rays see the arc lamps. The primary sky shows faint stars.
world = scene.world
world.use_nodes = True
nodes = world.node_tree.nodes
link = world.node_tree.links.new
nodes.clear()
def add(t,x,y):
    n = nodes.new('ShaderNode'+t)
    n.location = (x,y)
    return n
wc = add('TexCoord',-1060,0)
xyz = add('SeparateXYZ',-830,0)
link(wc.outputs['Normal'],xyz.inputs[0])
lamps = add('ValToRGB',-550,0)
lamps.color_ramp.elements.remove(lamps.color_ramp.elements[1])
for i,(u,c) in enumerate([(0,(.004,.007,.012)),(.12,(.008,.017,.021)),(.145,(2.3,2.6,3.1)),(.153,(.16,.21,.31)),(.24,(.09,.11,.15)),(.36,(.005,.01,.018)),(.58,(.01,.016,.033)),(.72,(.05,.13,.2)),(.75,(.87,1.2,2.4)),(.8,(.21,.26,.41)),(.97,(.014,.022,.043))]):
    e = lamps.color_ramp.elements.new(u) if i else lamps.color_ramp.elements[0]
    e.color = (*c,1)
mapz = add('MapRange',-795,-230)
mapz.inputs['From Min'].default_value = -1
link(xyz.outputs['Z'],mapz.inputs[0])
link(mapz.outputs[0],lamps.inputs[0])
star = add('TexVoronoi',-790,390)
star.inputs['Scale'].default_value = 150
link(wc.outputs['Normal'],star.inputs[0])
sparks = add('ValToRGB',-530,360)
sparks.color_ramp.elements[0].color = (2.4,2.8,3.2,1)
sparks.color_ramp.elements[1].color = (.0008,.0016,.004,1)
sparks.color_ramp.elements[1].position = .055
link(star.outputs[0],sparks.inputs[0])
rays = add('LightPath',-500,630)
mix = add('MixRGB',-180,100)
link(rays.outputs['Is Camera Ray'],mix.inputs[0])
link(lamps.outputs[0],mix.inputs[1])
link(sparks.outputs[0],mix.inputs[2])
bg = add('Background',50,100)
link(mix.outputs[0],bg.inputs[0])
out = nodes.new('ShaderNodeOutputWorld')
out.location = (300,100)
link(bg.outputs[0],out.inputs[0])

# Rotationally symmetric polished teardrop, tip facing local -X.
verts = [(-.5,0,0)]
faces = []
n, m = 128, 96
for i in range(1,n):
    t = (1-cos(pi*i/n))*.5
    radius = .49 * sqrt(1-t) * t**1.18
    for j in range(m):
        a = 2*pi*j/m
        verts.append((t-.5,radius*cos(a),radius*sin(a)))
        b = 1+(i-1)*m+j
        c = 1+(i-1)*m+(j+1)%m
        if i==1:
            faces.append((0,c,b))
        else:
            faces.append((b-m,c-m,c,b))
        if i==n-1:
            faces.append((b,c,m*(n-1)+1))
verts.append((.5,0,0))
metal = surface('Perfect reflector',(.94,.96,1))
drop = obj(probe_group,'Visitor | Reflection',poly_mesh('Spindle',verts,faces,metal),system)
for p in drop.data.polygons:
    p.use_smooth=True
drop.visible_shadow=False

# Photography rig. Sub-second keys approximate a log-space physical pullback.
step = 23.2
def place(row,col):
    return Vector(((col-4.5+(.123 if row%2 else -.123))*step,
                   (3.5-row)*step*.6,0))
focus = place(3,4) + basis.inverted() @ Vector((1.40625,-1.63,.459))
def ease(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)
anchors = [(0,.235),(60,1.36),(120,12.0),(176,72.),(216,203.),(240,287.),(252,287.),(263,258.),(300,269.),(312,301.)]
for k in range(625):
    t=k*.5
    for i in range(len(anchors)-1):
        a,l=anchors[i]
        b,r=anchors[i+1]
        if a<=t<=b:
            break
    p=(t-a)/(b-a)
    if t>=216:
        p=ease(p)
    width=l*(r/l)**p
    off = focus*(1-ease((t-102)/105))
    off.x += 22*ease((t-180)/60)*(1-ease((t-250)/9))
    key(camera,'location',basis @ (off+Vector((0,0,330))),t)
    key(camera.data,'ortho_scale',width,t)
linear(camera)
linear(camera.data)

# Additive spark cones and a thin plane of diffraction at each disappearance.
def streaks(name,count,color,power,narrow):
    v,f=[],[]
    for j in range(count):
        a=2*pi*j/count+rnd.uniform(-.016,.016)
        d=Vector((cos(a),sin(a),rnd.uniform(-.07,.07)))
        w=Vector((-sin(a),cos(a),0))*rnd.uniform(.3,1)*narrow
        center=d*rnd.uniform(.05,.25)
        k=len(v)
        v += [tuple(center+w),tuple(center+d*rnd.uniform(.3,1.1)),tuple(center-w)]
        f.append((k,k+1,k+2))
    return poly_mesh(name,v,f,surface(name,color,power))
core = streaks('Orange corona',104,(1,.19,.018),23,.056)
dust = streaks('Expanding brass',42,(1,.45,.09),5,.008)
blade = poly_mesh('Horizontal flare',[(-1,0,0),(0,-.021,0),(1,0,0),(0,.021,0)],[(0,1,2,3)],surface('Overexposure',(1,.78,.46),95))
def move(t,at,heading,length):
    key(drop,'location',at,t)
    key(drop,'rotation_euler',(0,0,heading),t)
    key(drop,'scale',(length,)*3,t)
marker('01 | Ceramic',0)
marker('02 | Vessel',120)
marker('03 | Convoy',176)
marker('04 | Reflection',240)
move(0,(203,4,130),radians(194),36)
move(185,(151,12,130),radians(188),36)
move(240,(140,12,118),radians(169),40)
move(249,(137,11,82),radians(169),39)
move(252.5,(-128,53,6),pi,7)
move(252.54,(-130,53,6),0,7)
for row in range(8):
    row_group=collection('02 · Squadron %02d'%(row+1))
    marker('Pass %02d'%(row+1),253+5.5*row)
    for j in range(10):
        col=j if row%2==0 else 9-j
        hit=253+5.5*row+.5*j
        point=place(row,col)
        ship=obj(row_group,'Argosy | %02d.%02d'%(row+1,col+1),shipmesh,system)
        ship.rotation_euler=basis.inverted().to_euler()
        ship.location=point
        ship['time_seconds']=hit
        scale_keys(ship,hit,[(-1/24,1),(1/24,0)])
        head=0 if not row%2 else pi
        move(hit,point+Vector((0,0,4)),head,7)
        for n,data,offset,keys in [
            ('Flash',core,6,[(-1/24,0),(1/24,6),(.25,4),(.54,0)]),
            ('Fragments',dust,7,[(0,0),(.12,4),(.5,8),(.95,0)]),
            ('Flare',blade,8,[(-1/24,0),(0,18),(.08,11),(.32,0)])]:
            f=obj(fx,'%02d.%02d · %s'%(row+1,col+1,n),data,system)
            f.location=point+Vector((0,0,offset))
            f.visible_shadow=False
            f.visible_diffuse=False
            if data is not blade:
                f.rotation_euler.z=rnd.random()*pi
            scale_keys(f,hit,keys)
    if row<7:
        turn=point+Vector((16 if row%2==0 else -16,-step*.3,4))
        move(hit+.46,turn,head,7)
        move(hit+.5,turn,pi-head,7)
move(296.5,(-138,-49,4),pi,7)
move(297,(-169,-56,4),pi,7)
move(312,(-400,-80,4),pi,7)
linear(drop)
marker('05 | Silence',297)
scene.use_nodes=True
scene.node_tree.nodes.clear()
r=scene.node_tree.nodes.new('CompositorNodeRLayers')
g=scene.node_tree.nodes.new('CompositorNodeGlare')
g.location.x=285
g.glare_type='FOG_GLOW'
g.quality='HIGH'
g.threshold=1.12
g.size=7
c=scene.node_tree.nodes.new('CompositorNodeComposite')
c.location.x=620
scene.node_tree.links.new(r.outputs['Image'],g.inputs['Image'])
scene.node_tree.links.new(g.outputs['Image'],c.inputs['Image'])
scene.frame_set(1+24*240)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
            space.clip_end=1000
bpy.ops.wm.save_as_mainfile(filepath=str(root/'formation.blend'),compress=True)
