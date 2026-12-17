"""Meridian / terrestrial plates generated from a Natural Earth coastline.

world.png: longitude -180 .. +180, latitude +90 .. -90.  RGB is sRGB
day albedo; A is a separate night light channel, not premultiplication.
wind.png: seamless weather systems, RGBA = coverage, luminance, fBm, noise.
No on-line dependency. Requires NumPy, SciPy and Pillow.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
BUILD = ROOT/'build'
BUILD.mkdir(exist_ok=True)

def clamp(x):
    return np.clip(x, 0, 1)

def blur(a, size):
    return gaussian_filter(a, size, mode='wrap')

def write(name, *channels):
    rgba = np.stack([np.uint8(np.clip(c,0,255)+.5) for c in channels],axis=-1)
    tmp = BUILD/('baking-'+name)
    Image.fromarray(rgba).save(tmp, compress_level=2)
    tmp.replace(BUILD/name)
    print(name, rgba.shape, 'means', rgba.mean((0,1)), flush=True)

class Flow:
    def __init__(self, w, h, seed):
        self.w, self.h = w,h
        self.rng = np.random.default_rng(seed)
        self.y, self.x = np.mgrid[:h,:w].astype('f')
    def white(self):
        return self.rng.random((self.h,self.w),dtype='f')
    def layer(self, pitch, squeeze=1):
        # Padding wraps both ends before each cubic interpolation.
        nx = max(1,round(self.w/pitch))
        ny = max(1,round(self.h/pitch*squeeze))
        a = self.rng.standard_normal((ny,nx),dtype='f')
        padded = Image.fromarray(np.pad(a,2,mode='wrap'))
        return np.asarray(padded.resize((self.w,self.h),Image.Resampling.BICUBIC,
                                        (2,2,nx+2,ny+2)))
    def fb(self,pitch,fall=.7,squeeze=1,stop=1.5):
        f = self.layer(pitch,squeeze).copy()
        weight = fall
        while pitch > stop:
            pitch *= .5
            squeeze = .74*squeeze+.26
            f += weight*self.layer(pitch,squeeze)
            weight *= fall
        return f
    def warp(self,a,dx,dy):
        return map_coordinates(a, [self.y+dy,self.x+dx], order=1,mode='grid-wrap')
    def vortex(self,field,x,y,radius,strength):
        # Differentiate the core and outer spiral velocities to wrap cloud bands.
        dx = (self.x-x+self.w*.5)%self.w-self.w*.5
        dy = (self.y-y+self.h*.5)%self.h-self.h*.5
        q = (dx*dx+dy*dy)/(radius*radius)
        theta = strength*np.exp(-q*.68)
        sn,cs = np.sin(theta),np.cos(theta)
        d = self.warp(field,dx*(cs-1)-dy*sn,dx*sn+dy*(cs-1))
        return d+.9*np.exp(-q*5)-3.4*np.exp(-q*145)

def weather():
    a = Flow(2048,2048,87023)
    c = a.fb(228,.66,2.3)
    d = a.fb(159,.68,1.45)
    r = a.fb(360,.74)
    mist = a.fb(35,.81,1.55)
    u = a.warp(r,32*c+3*mist,16*d+1.3*c)
    u = a.vortex(u,583,453,228,3.3)
    u = a.vortex(u,1715,1502,123,-3.2)
    u += .16*mist+.17*a.fb(56,.65,2.2)
    w = clamp(.405+.28*u)**1.55
    dx = w-np.roll(w, (2,-3),(0,1))
    st = w-np.roll(blur(w,5), (7,-6),(0,1))
    value = clamp(.719+.09*w+.18*dx+.24*st+.033*mist)
    write('wind.png', 255*w,255*value,255*clamp(.5+.158*r),255*a.white())

def mask(a, paths):
    out = Image.new('L',(a.w,a.h))
    p = ImageDraw.Draw(out)
    for strength,width,pts in paths:
        coords = [((lon+180)*a.w/360,(90-lat)*a.h/180) for lon,lat in pts]
        if len(coords)>1:
            p.line(coords,fill=strength,width=width,joint='curve')
        for x,y in coords:
            b = width/2
            p.ellipse((x-b,y-b,x+b,y+b),fill=strength)
    return np.asarray(out,dtype='f')/255

def lights(a,land,cloud):
    # Stylised settlement belts and maritime ports. No measured occupancy data.
    routes = [
        [(-122,48),(-123,45),(-122,38),(-118,34),(-116,32)],
        [(-100,20),(-99,25),(-98,29),(-97,33),(-90,35),(-84,34),(-80,26)],
        [(-95,30),(-90,30),(-84,34),(-78,36),(-77,39),(-74,41),(-71,42)],
        [(-93,45),(-88,42),(-83,42),(-79,44),(-74,46)],
        [(-87,42),(-83,39),(-75,40),(-73,41)],
        [(-77,-12),(-71,-33)], [(-58,-35),(-54,-30),(-47,-24),(-43,-23)],
        [(-9,39),(-4,40),(2,41),(5,44),(8,45),(12,44),(13,42),(15,40)],
        [(-6,54),(-3,55),(-2,53),(0,52),(3,51),(6,52),(9,53),(13,52),(20,52)],
        [(0,52),(2,49),(5,46),(7,45)],[(6,52),(7,49),(9,47),(14,48),(19,48),(26,45)],
        [(18,59),(24,60),(30,60),(38,56),(44,56),(50,54)],
        [(24,60),(24,57),(27,54),(30,50),(32,47),(39,47)],
        [(-8,34),(0,36),(3,37),(10,37),(13,32)], [(-4,5),(0,6),(4,6),(6,5)],
        [(28,-26),(31,-30)],[(30,31),(31,30),(31,28),(32,26),(33,24)],[(31,30),(32,31)],
        [(23,38),(29,41),(34,40),(41,40),(48,40),(51,36),(53,32)],
        [(34,32),(36,33),(37,36),(40,37),(44,33),(48,30),(50,27),(55,25)],
        [(39,21),(46,25),(49,26)],
        [(67,25),(69,27),(71,30),(74,32),(77,29),(80,27),(83,25),(87,24),(89,23),(91,24)],
        [(72,22),(73,19),(74,16),(77,12),(80,13),(79,9),(77,9)],
        [(80,13),(80,16),(84,19),(88,22),(90,23)],
        [(73,19),(78,21),(81,23),(85,25)],[(77,29),(75,26),(73,23)],
        [(97,17),(100,14),(105,11),(107,11)],[(100,14),(101,4),(104,1)],
        [(106,-6),(110,-7),(113,-8)],[(121,14),(124,11)],
        [(104,31),(107,30),(112,30),(115,30),(118,32),(121,31),(120,28),(119,25),(114,23),(111,22)],
        [(103,36),(108,34),(113,35),(117,37),(117,40),(122,41),(126,46)],
        [(114,23),(113,28),(114,31),(114,35),(116,40)],
        [(121,25),(120,23)],[(127,38),(129,35)],[(130,34),(135,35),(139,36),(141,39)],
        [(116,-32)],[(145,-38),(151,-34),(153,-27)],[(175,-37)],
    ]
    roads = mask(a, [(230,3,line) for line in routes])
    cities = mask(a, [(230,12,[pt]) for line in routes for pt in line])
    wide = blur(cities,19)*14+blur(roads,16)*4
    centers = blur(cities,4)+blur(roads,3)
    u = clamp(blur(wide,8)) * (.12+.88*land)
    hot = clamp(.42*centers + u*(a.fb(16,.82)*.38+.43))
    dots = (a.white() < .52*hot**2)*hot
    dots += (a.white() < .00067)*land*.23
    k = blur(dots,.75)*1.7+blur(dots,4)*.47+.15*centers
    return clamp((k*1.12+dots*.83)*(.49+.51*land))*(1-.67*cloud)

def surface():
    a = Flow(4096,2048,11839)
    lon,lat = a.x*(360/a.w)-180, 90-a.y*(180/a.h)
    land = np.asarray(Image.open(ROOT/'continents.png').convert('L').resize((a.w,a.h)),dtype='f')/255
    east,north = a.fb(39),a.fb(42)
    land = a.warp(land,1.1*east,1.08*north)
    coast = clamp(blur(land,5)-land)
    land = clamp(land*1.25-.125)
    field = mask(a,[
        (210,22,[(-151,62),(-130,53),(-118,42),(-109,38),(-106,28),(-98,18)]),
        (255,12,[(-75,7),(-78,-5),(-72,-15),(-68,-23),(-71,-37),(-72,-50)]),
        (220,12,[(6,45),(13,47),(18,46),(22,41)]),
        (220,17,[(35,37),(41,39),(51,35),(59,30),(66,33),(73,37)]),
        (240,22,[(67,34),(76,35),(82,29),(87,28),(95,30),(102,24)]),
        (255,16,[(69,40),(80,42),(91,43),(99,40),(103,34)]),
        (210,19,[(96,28),(100,35),(106,31),(111,34),(116,39)]),
        (220,10,[(132,34),(139,36),(142,45),(151,54)]),
        (140,14,[(147,-19),(150,-28),(147,-35)]),
        (160,10,[(38,15),(36,9),(35,1),(35,-8)]),
        (160,13,[(-8,32),(2,35),(9,34)])])
    crust = a.fb(212,.79)
    small = a.fb(21,.85)
    relief = clamp(blur(field,16)*2.6+.18*east+.04*crust)
    shore = a.fb(83,.74)
    heights = (1-abs(a.warp(shore,north*5,east*4))*.5+.09*small)*relief
    shade = clamp(.44+.75*(heights-np.roll(heights,(1,-1),(0,1))))-.44
    tropic = 1-clamp((abs(lat)-12)/18)
    dry = clamp((13-abs(abs(lat)-25)+4*crust)/10)
    dry *= clamp(.43+clamp((lon+24)/9)*clamp((72-lon)/20)*clamp(lat/5)+
                 clamp((-lat-12)/9)*clamp((lon-112)/8)*clamp((152-lon)/8))
    # Continental steppe, high plateaux, ice.
    dry = clamp(dry+.79*np.exp(-((lon-85)/30)**2-((lat-41+crust)/8)**2))
    ice = clamp((abs(lat)-67+crust*2)/7+heights-.35)
    ice = np.maximum(ice,clamp((lat-60+crust)/9)*clamp((27-abs(lon+43))/5))
    ice = np.maximum(ice,clamp((heights-.81)*1.72))
    print('terrain',flush=True)
    low = a.fb(232,.67,2.3)
    high = a.fb(108,.67,2.8)
    wisp = a.fb(26,.83,1.8)
    air = a.warp(a.fb(125,.77,2.4),42*low+6*shore,12*high+4*east)
    for u,v,r,turn in [(62,16,84,.61),(137,17,70,3.86),(-36,24,90,.91),(-119,47,182,1.19),(58,-34,165,1.07),(-38,-49,175,1.92),(159,-43,118,.56),(-17,64,135,1.04)]:
        air=a.vortex(air,(u+180)*a.w/360,(90-v)*a.h/180,r,turn*np.sign(v))
    air += .32*wisp+.29*high+.21*small+.54*clamp((abs(lat)-32)/20)
    air += .82*np.exp(-((lat+2.1*low-2)/6.3)**2)
    cloud = clamp((air+.95-.95*dry*land)*.38)**1.61
    cloud = .89*cloud+.09*clamp(.56+.35*wisp)
    shadow = 1-.24*np.roll(blur(cloud,1.1),(2,-2),(0,1))
    white = .97+.034*small-.089*clamp(np.roll(cloud,(1,-2),(0,1))-cloud)
    print('weather',flush=True)
    night = lights(a,land,cloud)
    def band(ocean,shoal,forest,jungle,sand,snow,steam):
        sea = ocean+shoal*coast+2.2*crust+1.2*east
        vegetation = jungle*tropic+forest*(1-tropic)
        rock = vegetation*(1-dry)+sand*dry+11*crust+3*wisp+5*east+17*relief
        continent=rock*(1-ice)+snow*ice+shade*149
        base=(continent*land+sea*(1-land))*shadow
        return base*(1-cloud)+steam*cloud*white
    write('world.png',band(20,21,78,39,180,222,242),band(51,88,82,67,144,227,245),
          band(91,77,69,57,110,231,251),255*night)

if __name__=='__main__':
    weather()
    surface()
