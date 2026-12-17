"""Generate all spherical albedos and the dust & plasma fields."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np, math
from scipy.ndimage import map_coordinates as sample, gaussian_filter

cache=Path("build")
cache.mkdir(exist_ok=True)
def worldMask():
    """Optional refresh of the included raster. Public domain Natural Earth via GeoPandas 0.14.4."""
    import struct, zipfile
    b=zipfile.ZipFile(next(cache.glob('geopandas-0.14.4*.whl'))).read('geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp')
    p=100
    out=Image.new("L",(2048,1024))
    canvas=ImageDraw.Draw(out)
    while p+8<=len(b):
        n=struct.unpack_from(">I",b,p+4)[0]*2
        p+=8
        parts,count=struct.unpack_from("<ii",b,p+36)
        edges=struct.unpack_from("<%di"%parts,b,p+44)+(count,)
        coords=struct.unpack_from("<%dd"%(count*2),b,p+44+4*parts)
        for j in range(parts):
            canvas.polygon([((coords[k*2]+180)*2048/360,(90-coords[k*2+1])*1024/180) for k in range(edges[j],edges[j+1])],255)
        p+=n
    out.save('continents.png')

if not Path('continents.png').exists(): worldMask()
rng=np.random.default_rng(2139)
clip=lambda x: np.clip(x,0,1)
def init(n):
    global h,w,x,y,lon,lat
    h=n; w=h*2
    y,x=np.mgrid[:h,:w].astype('f')
    lon=x*360/w-180; lat=90-y*180/h
def warp(a,dx,dy):
    return sample(a,[y+dy,x+dx],order=1,mode='grid-wrap')
def noise(k,ky=None):
    ny=ky or k
    a=rng.standard_normal((ny,k*2),dtype='f')
    return sample(a,[y*(ny/h),x*(2*k/w)],order=1 if k>90 else 3,mode='grid-wrap')
def fb(n=4,fall=.68,stop=1024):
    total=noise(n)
    q=fall
    while n<stop:
        n*=2;total+=q*noise(n);q*=fall
    return total
def save(name,r,g,b,a=None):
    colors=np.uint8(255*clip(np.stack([r,g,b]+([] if a is None else [a]),axis=2)))
    Image.fromarray(colors).convert("RGB").save(cache/(name+'.jpg'),quality=94,subsampling=0)
    Image.fromarray(colors).convert("RGBA").tobytes()
    (cache/(name+'.rgba')).write_bytes(Image.fromarray(colors).convert('RGBA').tobytes())
    print(name,flush=True)
init(1024)
A=fb(8);B=fb(9)
# Surface relief and shelf ice
shore=warp(np.asarray(Image.open("continents.png"),dtype='f')/255,fb(64)*1.6,fb(55)*1.25)
shelf=gaussian_filter(shore,sigma=4)
terrain=fb(12,.83)
ridge=fb(64,.85)
desert=clip((17-abs(abs(lat)-26)+A*6+.9*terrain)*.06)
ice=clip((abs(lat)-68+terrain*2)*.11)
coast=clip(shelf-shore)
moist=fb(13,.74)
swirl=fb(12,.74)
curl=fb(17,.62)
cloud=warp(fb(16,.8),A*16+curl*3,B*14+swirl*2)
for a,b,c in [(65,18,84),(146,22,66),(-36,24,87),(-129,42,95),(36,-31,87)]:
    dx=(lon-a)*5.689; dy=(lat-b)*5.689
    rr=np.sqrt(dx*dx+dy*dy)
    v=np.exp(-rr*rr/c**2)*3.85*np.sign(b)
    sn=np.sin(v);cs=np.cos(v)
    cloud=warp(cloud,dx*(cs-1)-dy*sn,dy-dy*cs-dx*sn)+np.exp(-rr**2/1000)-3*np.exp(-rr**2/24)
cloud=clip((cloud+ridge*.24+.1)*.31)**1.4
cloud*=.75+.25*clip(ridge*.15+.5)
cloud=1-(1-cloud)*(1-.4*clip((abs(lat)-30)*.04+.2*swirl))
cr=cloud*.9
shadow=1-.3*warp(cloud,-2,-2)
civil=np.zeros_like(x)
for a,b in [(121,31),(114,23),(104,30),(101,4),(79,24),(68,29),(53,26),(33,30),(9,48),(3,52),(-1,41),(29,40),(142,38),(136,34),(-74,40),(-83,30),(117,38),(103,15),(110,-7),(19,59)]:
    civil+=np.exp(-((lat-b)**2+(lon-a)**2*.45)/87)
cities=clip(civil*(.33+.66*shore)*(1+5*coast))*clip((fb(64,.88)+ridge*.42-1.8)*1.5)*(1-.8*cr)
save("earth",*[((land*shore+ocean*(1-shore)+s*coast)*(1-ice)+.85*ice)*shadow*(1-cr)+cr for land,ocean,s in [
    (.24+.4*desert+.05*terrain+.018*ridge,.034+.007*moist,.035),
    (.26+.22*desert+.047*terrain+.018*ridge,.105+.015*moist,.29),
    (.16+.16*desert+.044*terrain+.018*ridge,.22+.02*moist,.23)]],cities)
# Giant planet
streak=sum(noise(k,ny)*weight for k,ny,weight in [(2,14,.8),(5,41,.5),(7,107,.22),(11,510,.24),(30,1004,.17)])
haze=warp(streak,23*A,2*B+1.6*swirl)+.15*ridge
save("titan",.71+haze*.07,.59+haze*.069,.395+haze*.072)
jj=warp(streak,22*curl,B*3+5*swirl+3*curl)+.18*ridge
dx=lon-35;dy=lat+19
d=np.hypot(dx,dy*1.7);phi=3*np.exp(-(d/14)**2)
spot=clip((17-d+A)*.32)
j=warp(jj,5.69*((np.cos(phi)-1)*dx+np.sin(phi)*dy*1.7),3.34*((1-np.cos(phi))*dy*1.7+np.sin(phi)*dx))
save("giant",.77+j*.12,.62+j*.153-.25*spot,.47+j*.16-.21*spot)
# Solar granulation
field=warp(fb(6,.77),A*24+curl*3,B*13+swirl*4)
D=warp(fb(18,.81),field*11+swirl*3,4*B+1.8*ridge)
cells=clip(.97-abs(D)*.51)**3
plasma=clip(.44+.079*field+.062*D+.043*ridge+.26*cells-.04*abs(A))
save("sun",plasma**.26,plasma,plasma**2,clip(.5+.17*D))
save("flow",clip(.47+field*.12),clip(.45+D*.105),clip(.4+.18*A),clip(.56+.11*ridge))
# Stellar nursery, warm central lane and blue cirrus
init(2048)
ax=y-.55*h-.14*h*np.sin(x*2*np.pi/w)
cloud=fb(6,.79)
H=warp(fb(11,.78),cloud*18,cloud*24)
mask=np.exp(-((ax-19*cloud)/224)**2)
dust=clip(.92*mask*clip(.46+.085*cloud)*clip(.9+.25*H))**1.6
blue=(.27*clip(.6-.25*cloud)*mask+.065*clip(.4+.17*H))
stars=np.zeros_like(dust)
for r,m,b in [(50000,.65,1.9),(6700,1.,4.),(230,.9,14)]:
    a=np.zeros_like(dust)
    a[rng.integers(0,h,r),rng.integers(0,w,r)]=b*rng.random(r)**2
    stars+=gaussian_filter(a,m)+.7*gaussian_filter(a,m*3)
save('stars',.017+.41*dust+.078*blue+stars*.88,.025+.235*dust+.16*blue+stars*.91,.049+.149*dust+.3*blue+stars*(.91+cloud*.075),clip(mask*stars))
