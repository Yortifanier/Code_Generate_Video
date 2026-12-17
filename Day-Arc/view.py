"""OpenGL 3.3 off-screen renderer for the exported Blender geometry."""
from pathlib import Path
import sys,os,time
os.environ.setdefault('LP_NUM_THREADS','3')
import numpy as np
import moderngl as gl
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
root=Path('build')
ctx=gl.create_standalone_context(backend='egl')
W,H=1280,720
timeline=np.load(root/'track.npy')
def write(p,name,data):
    if name not in p:return
    if isinstance(data,np.ndarray) and data.ndim==2:
        p[name].write(data.T.astype('f').tobytes())
    else:p[name].value=tuple(float(x) for x in data) if isinstance(data,(np.ndarray,tuple,list)) else data
def program(v,f):
    return ctx.program(vertex_shader='#version 330\n'+v,fragment_shader='#version 330\n'+f)
fullscreen="""out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}"""
vertex="""in vec3 P,N;in vec4 diffuse;in vec2 surface;
uniform mat4 mvp;uniform vec3 offset;
out vec3 point,normal;out vec4 base;out vec2 spec;
void main(){
    point=P+offset;normal=N;base=diffuse;spec=surface;
    gl_Position=mvp*vec4(point,1);
}"""
shadow=program('in vec3 P;uniform mat4 shadow;void main(){gl_Position=shadow*vec4(P,1);}','void main(){}')
paint=program(vertex,Path('steel.frag').read_text())
resolve=program(fullscreen,Path('light.frag').read_text())
quad=ctx.vertex_array(resolve,[])
vbo={};meshes={};casters={}
for name in ('basin','lift','station','strand'):
    b=ctx.buffer((root/(name+'.bin')).read_bytes())
    vbo[name]=b
    meshes[name]=ctx.vertex_array(paint,[(b,'3f 3f 4f 2f','P','N','diffuse','surface')])
    casters[name]=ctx.vertex_array(shadow,[(b,'3f 36x','P')])
def texture(src):
    im=Image.open(root/src)
    tex=ctx.texture(im.size,4,im.tobytes())
    tex.build_mipmaps()
    return tex
earth=texture('world.png')
wind=texture('wind.png')
def unit(x):return x/np.linalg.norm(x)
shadows={}
def cast(tag,name,light,target,radius):
    side=unit(np.cross([0.,0.,1.],light))
    up=np.cross(light,side)
    matrix=np.eye(4)
    matrix[:3,:3]=np.stack((side/radius,up/radius,-light/(2*radius)))
    matrix[:3,3]=-(matrix[:3,:3]@target)
    depth=ctx.depth_texture((2048,2048))
    depth.repeat_x=depth.repeat_y=False
    fbo=ctx.framebuffer(depth_attachment=depth)
    fbo.use();fbo.clear(depth=1)
    ctx.enable(gl.DEPTH_TEST)
    write(shadow,'shadow',matrix)
    casters[name].render()
    shadows[tag]=matrix,depth
cast('ground','basin',timeline[0,14:17],[0,0,20],39)
cast('hull','lift',timeline[0,14:17],[0,0,0],14)
cast('high','lift',timeline[300,14:17],[0,0,0],14)
cast('hub','station',timeline[600,14:17],[20,0,0],66)
hdr=ctx.texture((W*2,H*2),4,dtype='f2')
hdr.repeat_x=hdr.repeat_y=False
depth=ctx.depth_texture((W*2,H*2));depth.compare_func=''
lit=ctx.framebuffer([hdr],depth)
screen=ctx.simple_framebuffer((W,H),components=3)
def frame(i):
    t=i/24
    row=timeline[i]
    cam,rot,f,z,L=row[:3],row[3:12].reshape(3,3),row[12],row[13],row[14:]
    stage=0 if t<10 else 1 if t<15 else 2 if t<21 else 3
    proj=np.array([[2*f,0,0,0],[0,2*f*W/H,0,0],[0,0,-1.0002,-.20002],[0,0,-1,0]])
    view=np.eye(4);view[:3,:3]=rot.T;view[:3,3]=-rot.T@cam
    vp=proj@view
    lit.use();lit.clear(depth=1)
    wind.use(0)
    ctx.enable_only(gl.DEPTH_TEST)
    for p in [paint,resolve]:
        for name,v in [('eye',cam),('sun',L),('stage',stage),('t',t),('height',float(z)),('wind',0),('camera',rot),('focal',float(f))]:
            write(p,name,v)
    write(paint,'mvp',vp)
    for i,tag in enumerate(('hub' if stage==3 else 'ground','hull' if stage==0 else 'high')):
        mat,tex=shadows[tag]
        tex.use(i+1)
        write(paint,'map'+str(i),i+1)
        write(paint,'shadow'+str(i),mat)
    for name in (['station'] if stage==3 else (['basin'] if stage==0 else [])+['lift','strand']):
        write(paint,'offset',[0,0,z if name=='lift' else 0])
        meshes[name].render()
    screen.use()
    ctx.disable(gl.DEPTH_TEST)
    hdr.build_mipmaps(max_level=6)
    for n,img,k in [('picture',hdr,1),('dist',depth,2),('earth',earth,3)]:
        img.use(k);write(resolve,n,k)
    quad.render(vertices=3)
    return screen.read(components=3,alignment=1)
if __name__=='__main__':
    start=time.time()
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1:]):
            p=Image.frombytes('RGB',(W,H),frame(i)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            p.save(root/f'test{i}.jpg',quality=95)
    else:
        for i in range(720):
            sys.stdout.buffer.write(frame(i))
            if not i%24:print(i,round(time.time()-start,2),file=sys.stderr,flush=True)
