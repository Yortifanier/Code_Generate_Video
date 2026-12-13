"""潮汐之城 · Tidal City
An original three-minute electroacoustic score for the city film.
No recordings, sample banks or MIDI files. Rebuild with python score.py.
"""
from pathlib import Path
from functools import lru_cache
from time import perf_counter
import numpy as np
from scipy import signal as dsp
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d

# Timeline and acoustic space. Synthesis at 32 kHz, final output at 48 kHz.
R = np.random.default_rng(190817)
fs = 32000
tau = 2*np.pi
N = fs*180
dry = np.zeros((2,N),'f')
hall,plate = np.zeros_like(dry), np.zeros_like(dry)
start = perf_counter()

def times(d):
    return np.arange(round(d*fs),dtype='f')/fs

def shape(t,*points):
    x,y=np.array(points).reshape(-1,2).T
    return np.interp(t,x,y).astype('f')

def gate(t,a=.008,b=.09):
    return np.sin(.25*tau*np.minimum(1,t/a))**2*np.sin(.25*tau*np.minimum(1,(t[-1]-t)/b))**2

def phase(f):
    return (np.cumsum(f,dtype='d')*(tau/fs)).astype('f')

def hz(n):
    if isinstance(n,str):
        n=12*(1+int(n[-1]))+'C D EF G A B'.index(n[0])+('#' in n)-('b' in n)
    return 440.*2**((n-69)/12.)

def band(x,lo,hi):
    h=dsp.butter(2,[lo,hi],fs=fs,btype='bandpass',output='sos')
    return dsp.sosfilt(h,x).astype('f')

def noise(t,lo,hi):
    a=band(R.standard_normal(t.size,dtype='f'),lo,hi)
    return a/(a.std()+1e-9)

def add(at,y,amp,p=0,near=.16,far=.15):
    a=round(at*fs)
    b=min(a+y.size,N)
    if b<=0 or a>=N: return
    if not np.isscalar(p): p=p[max(0,-a):b-a]
    y=y[max(0,-a):b-a]
    a=max(0,a)
    theta=.125*tau*(p+1.)
    for k,g in enumerate((np.cos(theta),np.sin(theta))):
        v=y*np.float32(g)*np.float32(amp)
        dry[k,a:b]+=v
        if near: plate[k,a:b]+=v*near
        if far: hall[k,a:b]+=v*far

def diffuse(bus,d,predelay,seed):
    rng=np.random.default_rng(seed)
    t=times(d)
    for k in range(2):
        x=rng.standard_normal(t.size,dtype='f')
        low=band(x,90,600)*np.exp(-6.7*t/d)
        mid=band(x,550,2160)*np.exp(-7.1*t/d)
        hi=band(x,2080,9610)*np.exp(-13*t/d)
        impulse=(.92*low+mid+.66*hi)*gate(t,.035*d,.04*d)
        impulse*=.75/np.linalg.norm(impulse)
        impulse=np.pad(impulse,(round(fs*predelay),0))
        for i in range(17):
            j=round((predelay+rng.uniform(.001,.112))*fs)
            impulse[j]+=rng.uniform(-.093,.093)
        cross=.87*bus[k]+.29*bus[1-k]
        dry[k]+=dsp.oaconvolve(cross,impulse)[:N]

def wind(a,d,lo,hi,amp,points=None,wet=.04):
    t=times(d)
    e=gate(t,.012,.02)*shape(t,*(points or [0,0,d*.41,1,d,0]))
    for p in (-.94,.94):
        add(a,noise(t,lo,hi)*e,.71*amp,p,.12,wet)

def sea(a,d,amp=1,interval=5.4):
    # Three moving layers: low breaker, then foam and retreating wash.
    i=0.
    while i<d:
        w=R.uniform(.86,1.27)*interval
        level=amp*R.uniform(.68,1.17)
        for f1,f2,dt,peak,g in [(58,263,0,.235,.036),(245,1060,.14,.27,.026),
                                  (940,6380,.43,.41,.017)]:
            dur=min(w*1.54,d-i-dt)
            if dur<.08: continue
            pts=[0,0,dur*peak*.65,.36,dur*peak,1,dur*.61,.43,dur*.84,.29,dur,0]
            wind(a+i+dt,dur,f1,f2,g*level,pts,.09)
        i+=w*.83

def finish(path,automation,output_gain):
    diffuse(plate,1.82,.019,116)
    diffuse(hall,5.1,.048,424)
    t=times(180)
    x=band(dry,26,14600)
    x*=gate(t,.41,2.65)*shape(t,*automation)*output_gain
    # Stereo linked look-ahead gain, with a soft knee for brief transients.
    peak=maximum_filter1d(np.abs(x).max(axis=0),round(.036*fs))
    g=1/np.maximum(1.,peak/.808)
    smooth=dsp.butter(1,39,fs=fs,output='sos')
    x*=dsp.sosfilt(smooth,g)
    x/=np.power(1+(x/.96)**6,1/6)
    x=dsp.resample_poly(x,3,2,axis=1)
    pcm=np.clip(x*32767.,-31600,31600).T.astype('<i2')
    wavfile.write(str(path),48000,pcm)
    print(path.name,pcm.shape,round(perf_counter()-start,2),'seconds',flush=True)

# Instruments -----------------------------------------------------------
@lru_cache(150)
def piano_sample(n,soft):
    f=hz(n)
    t=times(4.6 if f>230 else 5.35)
    z=np.zeros_like(t)
    q=tau*f*(t+.00012*(1-np.exp(-44*t)))
    # Three strings per key. Each partial stiffens at a different rate.
    for m,g in enumerate((1.,.535,.284,.181,.084,.065,.058,.036,.012,.007),1):
        p=q*(m*(1.+.000074*m*m))
        tone=np.sin(p+.1*m)+.66*np.sin(p*.99864+.3*m)+.47*np.sin(p*1.00158+.2*m)
        tau_d=.61+.154*m**1.31+.00072*f
        z+=tone*(g*(.84 if soft else 1.)**(m-1))*np.exp(-t*tau_d)
    u=times(.073)
    z[:u.size]+=.168*noise(u,423,2600)*np.exp(-u*76)
    return z*gate(t,.005,.6)*.48

def piano(a,n,amp=.13,pan=-.11,soft=False,echo=0.):
    x=piano_sample(n,soft)
    add(a,x,amp,pan,.34,.32)
    add(a+.017,x,.125*amp,-pan*.9,.32,.28)
    if echo:
        add(a+.375,x,echo*amp,.63,.39,.28)
        add(a+.750,x,echo**2*amp,-.52,.39,.34)

def swell(a,n,d,amp,pan=0.,rise=.84,fade=.95,bright=1.):
    # Several asynchronous oscillators with slow phase wander and breathing.
    f=hz(n)
    t=times(d)
    z=gate(t,rise,fade)
    for i,ofs in enumerate((-.0036,.0003,.0041)):
        v=R.random()*tau
        p=tau*f*((1+ofs)*t+.00043*np.sin(t*2.85+v)+.00014*np.sin(t*8.2-v))+v
        x=np.sin(p)
        edge=.62+.25*np.sin(t*1.62+v)+.1*np.cos(t*3.01+v)
        for m,g in enumerate((.49,.269,.184,.128,.091,.056,.034),2):
            x+=np.sin(m*p+.28*m)*(edge*g*bright)
        x*=z*(.89+.11*np.cos(v+.91*t))
        add(a,x,.59*amp,np.clip(pan+(i-1)*.47,-.86,.86),.28,.29)

def pad(a,notes,d=4,amp=.055,rise=1.,fade=1.2,bright=.97):
    parts=notes.split()
    for j,n in enumerate(parts):
        p=(j/(len(parts)-1)-.5)*.6
        swell(a+R.uniform(-.038,.038),n,d,amp*.94**j,p,rise,fade,bright)

def sub(a,n,d,amp=.137,attack=.03,release=.2):
    f=hz(n)
    t=times(d)
    p=tau*f*(t+.00032*(1.-np.exp(-22*t)))
    v=(np.sin(p)+.32*np.sin(2*p+.45)+.16*np.sin(3*p)+.065*np.sin(4*p+.44))
    v*=gate(t,attack,release)*(.85+.15*np.exp(-3*t))
    add(a,v,amp,0,.07,.046)

@lru_cache(140)
def prism(n,long):
    # A plucked glass tine with a soft FM transient.
    f=hz(n)
    t=times(2.4 if long else .98)
    p=tau*f*(t+.000093*(1-np.exp(-94*t)))
    x=np.sin(p+.87*np.sin(p*2.012)*np.exp(-19*t))
    x+=.46*np.sin(p*2.001+.3)*np.exp(-3.8*t)
    x+=.16*np.sin(p*3.002+.11)*np.exp(-8.1*t)
    x+=.11*np.sin(p*4.81)*np.exp(-23*t)
    return x*gate(t,.003,.16)*np.exp(-t*(2.56 if long else 6.75))

def glass(a,n,amp=.085,p=.32,long=False,echo=.18):
    x=prism(n,long)
    add(a,x,amp,p,.37,.31)
    if echo:
        add(a+.375,x,amp*echo,-p,.27,.31)
        add(a+.75,x,amp*echo**2,p,.28,.31)

def lead(a,n,d,amp=.083,old=None):
    t=times(d)
    f=hz(n)
    p=tau*((f*t+.043*((hz(old) if old else f*.984)-f)*(1-np.exp(-t/.043)))+
           .000117*f*np.sin(t*29)*np.minimum(1,t*2.26))
    v=np.sin(p)+.21*np.sin(2*p+.34)+.128*np.sin(3*p)+.062*np.sin(4*p)+.031*np.sin(p*5)
    v+=.037*noise(t,1180,4400)*np.exp(-10*t)
    v*=gate(t,min(.128,d*.23),min(.255,d*.39))*(.88+.12*np.cos(6*t))
    add(a,v,amp,.139,.21,.35)
    add(a+.043,v,.23*amp,-.37,.32,.29)

# A compact family of percussive voices, with no recorded samples.
def kick(a,amp=.193):
    t=times(.57)
    p=tau*(53.24*t+121*.023*(1-np.exp(-t/.023)))
    x=np.sin(p)+.178*np.sin(2*p)+.104*noise(t,320,2200)*np.exp(-115*t)
    add(a,x*np.exp(-7.2*t)*gate(t,.002,.12),amp,0,.057,.018)

def snap(a,amp=.069):
    t=times(.27)
    x=noise(t,720,5800)*.67+noise(t,204,430)*.58
    h=np.exp(-26*t)+.69*np.exp(-np.abs(t-.018)*96)+.34*np.exp(-np.abs(t-.033)*91)
    add(a,x*gate(t,.002,.07)*h,amp,.14,.29,.067)

def tick(a,amp=.025,p=.32,open_=False):
    t=times(.24 if open_ else .094)
    x=noise(t,4830,11900)*.62+noise(t,6100,8700)*.28
    x*=gate(t,.003,.026)*np.exp(-t*(13 if open_ else 39))
    add(a,x,amp,p,.15,.046)

def beat(a,level,idx,drive=False):
    if idx%4!=3: kick(a,level*.215)
    else: kick(a,level*.187)
    if drive:
        kick(a+.493,level*.16)
        kick(a+1.,level*.19)
        if idx%4!=3:kick(a+1.5,level*.178)
    else:
        kick(a+(.751 if idx%3==1 else 1.),level*.166)
    if idx%4 in (1,3):kick(a+1.745,level*.119)
    snap(a+.50,level*.055)
    snap(a+1.50,level*.062)
    for j in range(8):
        tick(a+j*.25+R.uniform(-.005,.006),level*(.036 if j%2 else .012),
             .35 if j%3 else -.51,drive and j%4==3)

# Environmental voices ------------------------------------------------
def passing(closest,duration,base,amp,side,foam=False):
    # Sound of propulsion and air compression from the listener's viewpoint.
    # Changing distance controls Doppler shift, level and stereo position.
    t=times(duration)
    u=(t-duration*.49)/(duration*(.12 if foam else .086))
    pos=u/(1+u*u)**.5
    p=phase(base*(1-(.17 if foam else .31)*pos))
    engine=.74*np.sin(p)+.41*np.sin(p*1.999)+.138*np.sin(p*3.016)
    if not foam:
        engine+=.133*np.sin(p*5.013)+.087*np.sin(p*7.1)
    body=noise(t,77,415)*.49+noise(t,221,1290)*.169
    whine=noise(t,1140,6380)*(.25 if foam else .061)
    env=gate(t,.57,.83)/(1+u*u)**.57
    at=closest-.49*duration
    add(at,(engine+body+whine)*env,amp,side*pos*.91,.17,.12)
    if foam:
        wind(at+.46,duration,470,5900,amp*.39,[0,0,duration*.43,.43,
             duration*.53,1,duration*.68,.62,duration,0])
    else:
        for j in range(6):
            ut=(j-2.5)*.142
            z=times(.198)
            add(closest+ut,noise(z,150,830)*gate(z,.031,.142),amp*.225,side*ut*1.25,.16,.04)

def ripple(a,d,level):
    for i in range(int(d*2.4)):
        t=times(.25)
        f=R.uniform(370,2190)
        p=tau*f*(t-.008*(1-np.exp(-96*t)))
        x=np.sin(p)*np.exp(-32*t)*gate(t,.001,.073)
        add(a+R.random()*d,x,level*R.uniform(.27,1.),R.uniform(-.98,.98),.31,.19)

def lift(a,d,gain):
    t=times(d)
    for j in range(5):
        p=phase(hz('E2')*2**(j+t/d))
        x=np.sin(p)*gate(t,d*.79,.17)
        add(a,x,gain*.72**j,(-1)**j*.38,.31,.42)
    wind(a,d,390,4130,gain*.47,[0,0,d*.61,.21,d*.95,1,d,0],.26)

# Four harmonic colors in several inversions -----------------------------
keys={
 'A': ('A1','E3 A3 C#4 G#4','A2 E3 A3 B3 C#4 E4'),
 'EG':('G#1','E3 G#3 B3 E4','G#2 B2 E3 G#3 B3 E4'),
 'C': ('C#2','G#3 B3 C#4 E4','C#3 E3 G#3 B3 C#4 E4'),
 'B': ('B1','F#3 B3 D#4 F#4','B2 D#3 F#3 B3 D#4 F#4'),
 'Bs':('B1','E3 F#3 B3 C#4','B2 E3 F#3 B3 C#4 E4'),
 'E': ('E2','G#3 B3 E4 F#4','E3 G#3 B3 E4 F#4 B4'),
 'F': ('F#1','A3 C#4 E4 G#4','F#2 C#3 E3 A3 C#4 G#4'),
 'G': ('G#1','F#3 G#3 B3 D#4','G#2 D#3 F#3 G#3 B3 D#4'),
 'D': ('D2','A3 C#4 E4 F#4','D3 F#3 A3 C#4 E4 F#4'),
 'EB':('B1','E3 G#3 B3 E4','B2 E3 G#3 B3 E4 G#4'),
 'AC':('C#2','E3 A3 B3 C#4','C#3 E3 A3 B3 C#4 E4'),
 'Am':('A1','E3 A3 C4 F#4','A2 E3 A3 C4 E4 F#4')
}
# Distinctive pickup and falling answer; phrasing is allowed to breathe.
theme=[(0,'C#5',.78),(.74,'E5',.57),(1.25,'B4',1.53),
       (2.72,'G#4',.54),(3.23,'F#4',.31),(3.51,'G#4',.43),
       (3.98,'E4',1.08),(4.99,'B4',.55),(5.49,'C#5',.57),
       (6,'D#5',.78),(6.74,'F#5',.55),(7.26,'B4',.78)]
answer=[(0,'C#5',.75),(.76,'E5',.54),(1.24,'B4',1.04),
        (2.25,'A4',.51),(2.74,'G#4',.8),(3.49,'E4',.55),
        (4.,'F#4',1.16),(5.21,'A4',.54),(5.73,'C#5',.6),
        (6.26,'B4',1.37),(7.5,'G#4',.56)]

def melody(a,notes,volume=.155,rate=1.,sing=False,quiet=False):
    old=None
    for j,(at,n,d) in enumerate(notes):
        amp=volume*(.76 if d<.68 else .99)*R.uniform(.94,1.08)
        start=a+at*rate+R.uniform(-.008,.009)
        piano(start,n,amp*(.72 if sing else 1.),-.2,quiet,.148)
        if sing:
            lead(start-.042,n,d*rate+.144,amp*.53,old if j%3 else None)
        old=n

def bars(a,order,b=2,amp=.052,base=.099,bright=.77):
    for j,k in enumerate(order.split()):
        root,ch,seq=keys[k]
        at=a+j*b
        pad(at-.39,ch,b+1.31,amp,.91,1.04,bright)
        sub(at-.044,root,b+.43,base,.22,.57)

def opening():
    sea(0,26.,.99)
    wind(0,16,41,174,.019)
    glass(1.51,'E5',.051,.49,True,.35)
    glass(2.72,'B4',.052,-.38,True,.35)
    pad(.33,'B3 C#4 E4',5.1,.043,2.3,1.57,.41)
    sub(1.,'E2',4.16,.063,1.9,.83)
    bars(4,'A EG C B A E F Bs',amp=.054,base=.089,bright=.51)
    melody(4,theme,.171)
    melody(12,answer,.153,sing=True)
    for j,n in enumerate('A2 G#2 C#3 B2 A2 E3 F#2 B2'.split()):
        piano(4+j*2,n,.139,-.3,True)
    for a,n in [(8.72,'G#3'),(9.48,'B3'),(11.1,'F#3'),(12.77,'E3'),
                (13.28,'C#4'),(14.74,'B3'),(15.22,'E4'),(17.29,'C#4'),
                (18.73,'B3'),(19.25,'F#4'),(19.52,'C#4')]:
        glass(a,n,.084,.41,False,.25)
    lift(17.15,2.88,.056)
    print('Skyline',round(perf_counter()-start,1),flush=True)

def transit():
    for at,d,n,l,s in [(23.5,5.1,108,.118,1),(33.2,5.8,94,.131,-1),(43.8,6.05,122,.114,1)]:
        passing(at,d,n,l,s)
    wind(19.35,29.12,62,230,.026)
    seq='C A E B C A EG Bs F G A B C Bs'.split()
    for j,k in enumerate(seq):
        at=20+2*j
        root,ch,ns=keys[k]
        pad(at-.31,ch,3.04,.049,.76,.93,.91)
        sub(at,root,.91,.12,.034,.188)
        sub(at+1.015,root,.76,.102,.038,.17)
        beat(at,.88 if j<12 else .62,j)
        for i,m in enumerate(([0,2,3,2,4,2,5,3],[0,2,3,5,1,4,2,3])[j%2]):
            if j%4==3 and i in [2,5]:continue
            glass(at+i*.25,ns.split()[m],.093 if i%4==0 else .068,
                  .37 if i%3 else -.39)
    for a,n,d in [(24.02,'G#4',1.21),(25.26,'B4',.71),(25.94,'F#4',1.83),
                  (27.52,'D#4',.56),(28.01,'E4',1.51),(29.4,'G#4',.68),
                  (29.96,'C#5',1.41),(31.3,'B4',1.12),(32.21,'G#4',.89),
                  (33.05,'E4',1.12),(34.07,'F#4',1.69)]:
        lead(a,n,d+.14,.089)
        piano(a+.01,n,.091,echo=.16)
    response=[(0,'A4',.99),(1.03,'E5',.75),(1.74,'C#5',.54),
              (2.28,'B4',.94),(3.26,'D#5',.76),(4.02,'E5',1.12),
              (5.21,'B4',.78),(6.03,'F#5',1.15),(7.21,'D#5',.75)]
    melody(36,response,.148,sing=True)
    for i,n in enumerate('E5 C#5 G#4 E4 B3 F#3'.split()):
        piano(44.+i*.486,n,.146-i*.01,.23,echo=.22)
    print('Rail',round(perf_counter()-start,1),flush=True)

def canals():
    sea(46.45,30.7,.74,3.64)
    ripple(48,26,.021)
    passing(54.2,7.91,83,.104,1,True)
    passing(64.67,7.42,87,.096,-1,True)
    passing(70.11,4.08,173,.062,1)
    progression='A E F EG D A E F G A EG F Bs'
    bars(48,progression,amp=.045,base=.082,bright=.4)
    for j,k in enumerate(progression.split()):
        at=48+2*j
        root,ch,seq=keys[k]
        for i,m in enumerate([0,2,4,5,3,1]):
            if (i+j)%7==3: continue
            piano(at+i/3+R.uniform(-.01,.01),seq.split()[m],
                  .14 if i==0 else .085,.16,True)
    top=[(0.,'C#5',.8),(.71,'E5',.68),(1.35,'B4',1.72),(3.3,'G#4',.73),
         (4.,'A4',1.02),(5.,'C#5',.78),(6.,'B4',1.6),(7.42,'G#4',.58),
         (8.,'A4',1.28),(9.35,'F#4',.74),(10.,'E4',1.26),(11.38,'C#4',.67),
         (12.,'B3',1.48)]
    melody(48.12,top,.126,sing=True,quiet=True)
    for a,n,d in [(62.22,'C#4',1.61),(63.62,'G#4',.77),(64.32,'B4',1.5),
             (65.78,'D#5',.74),(66.4,'C#5',1.81),(68.32,'B4',1.32),
             (69.54,'G#4',.72),(70.12,'A4',1.83),(72.12,'F#4',1.77)]:
        swell(a,n,d+.44,.069,.17,.31,.43,.39)
        glass(a,n,.076,-.33,True,.31)
    lift(72.,2.18,.037)
    print('Water',round(perf_counter()-start,1),flush=True)

def spires():
    # Rising, interlocking solar arrays. The two figures use different meters.
    seq='E B C A E B A EG F C D A B'.split()
    for j,k in enumerate(seq):
        at=74+j*2
        root,ch,ns=keys[k]
        pad(at-.25,ch,3.37,.052+.013*j/12,.84,.99,1.11)
        sub(at,root,2.31,.115,.18,.49)
        if j<12:
            kick(at,.151)
            if j%4!=3:kick(at+1,.11)
        for i,m in enumerate([0,3,1,4,2,5,4,3]):
            if i in (2,6) and j%3: continue
            glass(at+i*.25,ns.split()[m],.092*(1-.27*(i%2)),.32 if i%2 else -.21,False,.24)
            if i%2: tick(at+i*.25,.029,.49)
    for j in range(8):
        n='E5 F#5 G#5 E5 B4 C#5 B4 A4'.split()[j]
        at=74.45+1.5*j
        swell(at,n,2.58,.051,.28,.77,1.08,.47)
        piano(at+.31,n,.089,.33,echo=.25)
    for at,n,d in [(86.44,'A4',1.33),(87.68,'C#5',.76),(88.45,'B4',1.58),
                   (89.93,'C#5',1.02),(90.95,'E5',1.1),(92.05,'G#5',1.49),
                   (93.5,'E5',.82),(94.26,'F#5',1.32),(95.57,'D5',.67),
                   (96.09,'E5',1.84),(98.01,'D#5',2.17)]:
        lead(at,n,d+.08,.084)
        piano(at+.055,n,.107)
    wind(74.,28.21,130,834,.023)
    wind(84.6,5.7,1100,4500,.008)
    lift(97.47,3.49,.068)
    sub(99.8,'B1',2.1,.096,.63,.61)
    print('Solar',round(perf_counter()-start,1),flush=True)

def sundown():
    # Suspended half-time while the facades illuminate.
    sea(100,24,.31,7.1)
    bars(101,'A EG C B F Am E',b=3.,amp=.053,base=.098,bright=.66)
    melody(101,theme,.146,rate=1.5,quiet=True)
    for j,n in enumerate('A2 G#2 C#3 B2 F#2 A2 E3'.split()):
        piano(101+j*3,n,.135,.08,True)
    for j,(at,n) in enumerate([(112.97,'C#5'),(114.12,'E5'),(114.69,'A4'),
              (115.52,'G#4'),(116.,'A4'),(117.,'C5'),(117.64,'E5'),
              (118.49,'F#5'),(119.,'B4'),(120.12,'G#4'),(120.8,'B4')]):
        piano(at,n,.146,.04,True,.24)
        glass(at+.024,n,.067,(-1)**j*.58,True,.17)
    for j in range(16):
        at=118+j*.25
        tick(at,.009+.0021*j,-.48+.06*j)
        if j%4==0:kick(at,.068+.006*j)
    lift(119.1,2.94,.057)
    print('Dusk',round(perf_counter()-start,1),flush=True)

def rush():
    # Main theme returns with octave doubles, wider pads and syncopated bass.
    progression='A EG C B A E F Bs C A E B F G A B'
    for j,k in enumerate(progression.split()):
        at=122+2*j
        root,ch,ns=keys[k]
        beat(at,1.,j,True)
        pad(at-.23,ch,2.99,.067,.72,.93,1.09)
        for i in range(4):
            sub(at+.083+i*.5,root,.408,.153 if i%2==0 else .121,.057,.085)
        for i,m in enumerate(([0,2,4,3,1,2,5,3],[0,2,3,4,1,3,2,4])[j%2]):
            glass(at+i*.25+R.uniform(-.004,.004),ns.split()[m],
                  .097 if i%2 else .086,.46*(-1.)**i,False,.23)
    melody(122,theme,.167,sing=True)
    melody(130,answer,.158,sing=True)
    passing(125.4,4.6,128,.084,-1)
    passing(136.6,4.1,152,.075,1)
    passing(149.14,6.3,94,.097,-1)
    response=[(0,'G#4',1.01),(1.01,'B4',.55),(1.54,'C#5',.73),
      (2.26,'E5',1.16),(3.41,'C#5',.55),(3.96,'B4',1.36),(5.4,'E5',.74),
      (6.09,'F#5',1.74),(8.03,'A4',1.08),(9.,'C#5',.56),(9.54,'B4',.54),
      (10.08,'D#5',1.26),(11.25,'B4',.82),(12.04,'C#5',.74),(12.74,'E5',1.36),
      (14.,'F#5',.74),(14.76,'D#5',1.18)]
    melody(138,response,.171,sing=True)
    for at,n,d in [(138.,'E4',2.04),(140.,'A4',2.42),(142.15,'G#4',2.25),
                   (144.18,'F#4',1.93),(146.12,'E4',2.41),(148.,'F#4',1.99),
                   (150.,'A4',2.26),(152.,'F#4',2.46)]:
        swell(at-.13,n,d+.58,.062,-.21,.57,.94,.57)
    lift(151.4,2.68,.048)
    kick(154.,.197)
    piano(154.,'B2',.174,.12)
    glass(154.,'B4',.147,.13,True,.47)
    print('Night',round(perf_counter()-start,1),flush=True)

def horizon():
    sea(153.8,26.2,.89,6.36)
    wind(156.,22.9,124,690,.018)
    bars(155,'A EG C B F Am',b=3,amp=.047,base=.073,bright=.36)
    melody(155,theme,.151,1.5,quiet=True)
    for i,n in enumerate('A2 G#2 C#3 B2 F#2 A2'.split()):
        piano(155+3*i,n,.137,-.26,True)
    for a,n in [(167.,'C#5'),(168.13,'E5'),(168.84,'A4'),
                (170.,'C5'),(171.11,'B4'),(172.,'F#4')]:
        piano(a,n,.14,.19,True,.13)
    pad(172.55,'G#3 B3 E4 F#4',6.78,.051,.92,3.84,.27)
    sub(173.,'E2',6.55,.082,.68,3.38)
    for j,n in enumerate('E2 B2 E3 G#3 B3 E4'.split()):
        piano(173.+.063*j,n,.137-.009*j,-.36+.11*j,True,.13)
    glass(174.71,'E5',.052,.27,True,.22)
    print('Receding tide',round(perf_counter()-start,1),flush=True)

if __name__=='__main__':
    opening()
    transit()
    canals()
    spires()
    sundown()
    rush()
    horizon()
    finish(Path(__file__).with_name('score.wav'),[
        0,1.08,4,.71,8,.91,15,.87,21,1.,40,.99,45,.89,48,.69,
        53,.76,58,.83,64,.71,71,.75,77,.98,92,1.04,98,1.,103,.71,
        110,.72,118,.8,122,1.,141,1.02,151,1.,154,.8,155,.69,
        162,.72,169,.79,173,.68,180,.73],1.19)
