"""第四声  ·  An acoustic score and foley synthesizer in pure Python.

No recordings or MIDI inputs. All timing is in picture seconds. The little
glass call spells D5–A5–E5 and leaves a space for an answering D5.
Run python score.py to write score.wav beside this file.
"""
from pathlib import Path
from functools import lru_cache
import math
import time
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy import signal as sig
from scipy.io import wavfile

SR = 32000                  # working rate, 48 kHz stereo delivery
PI = np.pi
R = np.random.default_rng(2334)
dur = 180
frames = dur * SR
main = np.zeros((2, frames), np.float32)
space, room = np.zeros_like(main), np.zeros_like(main)
start = time.monotonic()

# Common synthesis tools ----------------------------------------------------
def clock(d):
    return np.arange(round(SR*d), dtype=np.float32)/SR

def seconds(t):
    return np.round(t * SR).astype(int) if isinstance(t,np.ndarray) else round(SR*t)

def hz(note):
    if isinstance(note,str):
        k = 'C D EF G A B'.index(note[0]) + 12*(int(note[-1])+1)
        k += ('#' in note)-('b' in note)
    else:
        k = note
    return 440 * 2**((k-69)/12)

def interp(t, *points):
    pts = np.reshape(points,(-1,2))
    return np.interp(t,pts[:,0],pts[:,1]).astype('f')

def gate(t, attack=.01, release=.05):
    return np.sin(PI*.5*np.minimum(1,t/attack))**2 * np.sin(
        PI*.5*np.minimum(1,(t[-1]-t)/release))**2

def lp(x,hz,order=2):
    return sig.sosfilt(sig.butter(order,hz,fs=SR,output='sos'),x).astype('f')

def bp(x,a,b,order=2):
    return sig.sosfilt(sig.butter(order,[a,b],btype='bandpass',fs=SR,output='sos'),x).astype('f')

def noise(t,lo,hi,order=2):
    x = bp(R.standard_normal(t.size,dtype='f'),lo,hi,order)
    return x / (x.std()+1e-7)

def phase(freq):
    return np.cumsum(freq, dtype=np.float64)*(2*PI/SR)

def envelope(t, points):
    return interp(t,*points)*gate(t,.008,.020)

def sc(t0, x, gain=1., pan=0., wet=.18, far=.12):
    """Equal-power panning with independent early and long-tail sends."""
    a = seconds(t0)
    b = min(a+x.size,frames)
    if a>=b or b<=0: return
    x = x[max(-a,0):b-a]
    a=max(0,a)
    if not np.isscalar(pan):
        pan=pan[:x.size]
    angle=(pan+1)*PI*.25
    for k,g in enumerate([np.cos(angle),np.sin(angle)]):
        v = x * np.float32(gain) * np.float32(g)
        main[k,a:b] += v
        if wet: room[k,a:b] += v * np.float32(wet)
        if far: space[k,a:b] += v * np.float32(far)

def stereo(t0, maker, gain, width=.8, wet=.1, far=.05):
    for p in [-width,width]:
        sc(t0,maker(),gain*.69,p,wet,far)

def fir_space(bus, length, seed):
    """Decorrelated room impulse with a frequency-dependent decay."""
    rg = np.random.default_rng(seed)
    t = clock(length)
    cutoff = min(.11, length*.019)
    for k in range(2):
        x = rg.standard_normal(t.size,dtype='f')*np.minimum(1,t/cutoff)
        x = (bp(x,170,1750)*np.exp(-6.9*t/length) +
            bp(x,1750,6000)*np.exp(-14*t/length)*.73 +
            bp(x,70,170)*np.exp(-8*t/length)*.72)
        x /= np.sqrt((x*x).sum())
        early = np.concatenate([np.zeros(seconds(cutoff*.34),'f'),x])
        # Short reflections are unusually prominent in the ice vault.
        for _ in range(14):
            u = rg.uniform(.025,.16)
            early[seconds(u)] += rg.uniform(.045,.125)*np.exp(-6*u/length)
        early *= .63
        cross = .77*bus[k]+.36*bus[1-k]
        for a,b in [(0,46*SR),(46*SR,137*SR),(137*SR,frames)]:
            main[k,a:b] += sig.oaconvolve(early,cross[a:b],mode="full")[:b-a]

# Instruments ---------------------------------------------------------------
@lru_cache(None)
def glass(last=False):
    # Split, slightly inharmonic modes, e.g. a hand-turned glass bowl.
    # The three variants share the same hammer and spatial impression.
    rg = np.random.default_rng(1321)
    out=[]
    for n in ('D5','A5','E5','D5'):
        t=clock(9.1 if last else 6.2)
        f=hz(n)
        v=np.zeros_like(t)
        for i,(ratio,level,tau) in enumerate([
            (1.,1.,1.5),(1.002,.33,1.22),(2.003,.37,.74),
            (2.681,.134,.29),(3.057,.19,.43),(3.91,.065,.13),
            (4.98,.05,.08),(5.48,.05,.065),(6.88,.027,.032),
            (.5,.34,1.48),(.5012,.13,1.58)]):
            p=2*PI*(t*f*ratio+.025*ratio*(1-np.exp(-90*t)))
            v += np.sin(p+rg.random()*2*PI)*level*np.exp(-t/(tau*(1.5 if last else 1.)))
        v = v*(1-np.exp(-470*t))*gate(t,.002,.6)
        out.append(v)
    return out

def ring(at, i, gain=1., final=False, remote=False):
    x = glass(final)[i]
    # Keep the first note from masking the second through the room modes.
    if i==0:
        x=x*np.exp(-clock(x.size/SR)*.68)
    response=[.69,.93,.91,1][i]
    sc(at,x,gain*[.149,.155,.125,.142][i],[-.11,.17,-.06,0.][i],
       wet=.36*response,far=(.67 if remote else .42)*response)
    # Very soft mallet knock a few ms after the first edge.
    t=clock(.14)
    sc(at+.004, (noise(t,360,1800)+.4*noise(t,2400,5300))*gate(t,.001,.03)*
       np.exp(-t*99), gain*.035,0,.4,.19)

def ask(at,level=1.,remote=False):
    for i,u in enumerate((0,1,2.5)):
        ring(at+u,i,level,remote=remote)

@lru_cache(192)
def string_sample(note, pick=0, damp=False):
    """String displacement plucked at one point and heard at the bridge.
    The small wooden body has broad resonances at 106, 195 and 373 Hz.
    Each harmonic decays faster, and is sharpened by string stiffness.
    """
    f=hz(note)
    t=clock(1.05 if damp else 3.7)
    pluck=[.162,.221,.183,.275][pick]
    stiff=.000075*(1 if f<220 else .7)
    v=np.zeros_like(t)
    strike=np.exp(-31*t)
    q=t*f+.00015*f*(1-strike)
    for n in range(1, min(33,round(12000/f))):
        rate=f*n
        vol = .52 + .47*np.exp(-((rate-106)/24)**2)+.78*np.exp(-((rate-195)/35)**2)
        vol += .49*np.exp(-((rate-373)/104)**2)+.15*np.exp(-((rate-900)/165)**2)
        vol *= np.sin(PI*n*pluck)/(n**1.04)*np.exp(-rate/5700)
        p = 2*PI*n*(q*(1+.5*stiff*n*n))+.2*n
        decay=(1.4+.21*n+.0013*rate)*(3.5 if damp else 1.)
        v += vol*np.sin(p)*np.exp(-decay*t)
    # Finger brushing the wound string, body modes induced by the nail.
    z=clock(.25)
    click = noise(z,1200,5000)*.034 + noise(z,220,620)*.043
    click += np.sin(PI*2*195*z)*.045
    v[:z.size] += np.exp(-67*z)*click
    v*=gate(t,.0016,.15)
    return v

def pluck(at, note, amp=.14, pan=-.23, damp=False, far=.145):
    p=int(R.integers(0,4))
    v=string_sample(note,p,damp)
    sc(at,v,amp*R.uniform(.91,1.08),pan+R.uniform(-.07,.07),.43,far)
    sc(at+.015,v,.23*amp,-pan*1.9,.03,.08)

def roll(at,notes,amp=.12,delay=.034,pan=-.3):
    for i,n in enumerate(notes.split()):
        pluck(at+i*delay+R.uniform(-.004,.004),n,amp*.95**i,pan)

def felt(at, note, gain=.11, pan=.17, length=5, far=.23):
    # Quiet, detuned piano strings with felt hammer transients.
    f=hz(note)
    t=clock(length)
    q=2*PI*f*(t+.00015*(1-np.exp(-23*t)))
    z=np.zeros_like(t)
    for n in range(1,9):
        p=n*q*(1+.00011*n*n)
        x=np.sin(p)+.46*np.sin(p*1.00191+.05)+.27*np.sin(p*.9983-.12)
        w=[.68,.49,.19,.102,.095,.062,.035,.02][n-1]
        z += x*w*np.exp(-(n**1.26*.26+.00091*f+.47)*t)
    z *= gate(t,.006,min(.64,length*.38))
    sc(at,z,gain,pan,.31,far)
    sc(at+.023,z,gain*.14,-.66,.21,far)

def bass(at, note, length, amp=.095, attack=.18):
    f=hz(note)
    t=clock(length)
    p=2*PI*f*(t+.0003*np.sin(PI*t*.57))
    v=np.sin(p)+.33*np.sin(p*2+.5)+.19*np.sin(p*3)+.11*np.sin(p*4)
    v*= gate(t,attack,min(.98,length*.44))*(.68+.32*np.exp(-1.1*t))
    sc(at,v,amp,0,.1,.07)

def bow(at,note,d,gain=.05,pan=0,attack=.58,release=.72,light=1.):
    """A divisi part, four virtual strings, unsynchronized bow and vibrato."""
    f=hz(note)
    t=clock(d)
    a,b=R.random(2)*2*PI
    for j,offset in enumerate((-.004,-.001,.0012,.0044)):
        vib=(.56+.37*np.sin(2*PI*.43*t+b))*.0001
        var=(np.sin(PI*2*R.uniform(4.6,5.35)*t+a)*vib+
             .00083*np.sin(PI*2*R.uniform(.28,.52)*t+b+.7*j))
        p=2*PI*f*(t*(1+offset)+var)+R.uniform(0,2*PI)
        tone=np.sin(p)
        for n,w in enumerate((.385,.258,.19,.089,.043,.031,.022,.016),start=2):
            tone+=np.sin(p*n+.32*n)*w*light*np.exp(-n*f/5900)
        tone*=gate(t,attack*R.uniform(.85,1.2),release)*(.83+.16*np.sin(t*2.15+a+j))
        sc(at,tone,gain*.47,np.clip(pan+(-1)**j*.46,-.86,.86),.26,.32)

def chord(at, notes, d, gain=.055, attack=.9, release=1.05, light=.87):
    ns=notes.split()
    for j,n in enumerate(ns):
        position=(j/max(1,len(ns)-1)-.5)*.52
        bow(at+R.uniform(-.04,.04),n,d,gain*(1-.32*j/len(ns)),position,
            attack,release,light)

def reed(at,note,d,amp=.08,old=None,pan=.23):
    # Breath-driven solo. Small pitch slide connects two notes.
    f=hz(note)
    t=clock(d)
    from_hz=hz(old) if old else f*.982
    p=2*PI*(t*f + .057*(from_hz-f)*(1-np.exp(-t/.057))+
        .000128*f*np.sin(2*PI*4.6*t)*np.minimum(1,t*1.47))
    x=np.sin(p)+.23*np.sin(2*p+.4)+.075*np.sin(3*p)+.05*np.sin(4*p)
    x += noise(t,900,3550)*(.018+.083*np.exp(-t*24))
    x*=gate(t,min(.26,d*.37),min(.33,d*.4))*(1+.072*np.cos(PI*2*4.6*t))
    sc(at,x,amp,pan,.29,.48)

# Foley ------------------------------------------------------------
def wind(at,d,lo,hi,gain,pts,width=.95,far=.04):
    t=clock(d)
    env=envelope(t,pts)
    stereo(at,lambda: noise(t,lo,hi)*env,gain,width,.06,far)

def thud(at,gain=.22,d=1.,base=47,pitch=94,pan=0,far=.12):
    t=clock(d)
    p=2*PI*(t*base+pitch*.037*(1-np.exp(-t/.037)))
    z=(np.sin(p)+.27*np.sin(2*p)+.25*noise(t,100,430)*np.exp(-t*13))
    z*=gate(t,.003,.08)*np.exp(-5*t/d)
    sc(at,z,gain,pan,.19,far)

def passby(at,d,gain,side=1):
    """Engine modes and filtered air. 'at' is closest approach."""
    t=clock(d)
    u=(t-d*.47)/(.085*d)
    v=u/np.sqrt(1+u*u)
    freq=91*(1.-v*.386)
    j=phase(freq)
    env=gate(t,.25,.3)/(1+u*u)**.7
    motor=np.sin(j)+.41*np.sin(2.02*j)+.23*np.sin(j*4.035)+.23*np.sin(j*.48)
    motor+= .45*noise(t,80,325)+.12*noise(t,280,1930)
    pos=v*.77*side
    sc(at-d*.47,motor*env,gain,pos,.1,.18)
    stereo(at-d*.47,lambda: noise(t,50,550)*env,gain*.74,.91,.17,.15)

def tinkle(at,pitch=.9,amp=.085,pan=.33):
    t=clock(.93)
    x=(noise(t,1650,7600)*np.exp(-t*89)*.63+np.sin(2*PI*1270*t*pitch)*np.exp(-t*19)+
       .35*np.sin(2*PI*2240*t*pitch)*np.exp(-t*11)+.47*np.sin(2*PI*3180*t*pitch)*np.exp(-t*28))
    sc(at,x*gate(t,.001,.1),amp,pan,.4,.4)

def fissure(at):
    thud(at,.38,1.9,39,176)
    wind(at-.13,1.12,55,1050,.18,[0,0,.12,.52,.15,1,.25,.64,1.12,0])
    wind(at-.06,.72,1200,7800,.058,[0,0,.063,1,.14,.37,.64,0])
    for i in range(54):
        t0=R.uniform(0,1)**2*1.7
        tinkle(at+t0,R.uniform(.44,2.25),.053*np.exp(-t0*1.7),R.uniform(-1.,1.))
    for i in range(11):
        u=R.random()**2*.51
        t=clock(.14)
        f=R.uniform(260,2460)
        q=2*PI*(t*f+f*.04*(1-np.exp(-t*26)))
        z=(np.sin(q)+noise(t,600,6200))*.55*gate(t,.001,.04)*np.exp(-32*t)
        sc(at+u,z,.075,R.uniform(-.8,.8),.28,.39)

def droplets(at,d,count,gain):
    for k in range(count):
        t=clock(.165)
        f=R.uniform(420,3340)
        q=2*PI*f*(t-.004*(1-np.exp(-78*t)))
        z=np.sin(q)*np.exp(-t*58)*gate(t,.001,.04)
        u=R.uniform(0,d)
        sc(at+u,z,gain*R.uniform(.15,1)*np.sin(PI*u/d),R.uniform(-1,1),.25,.16)

def upsweep(at,d,gain=.1):
    t=clock(d)
    for j in range(6):
        f0=36.7*2**j
        q=phase(f0*2**(t/d*1.34))
        w=gain/(1+j*.56)
        sc(at,np.sin(q)*gate(t,d*.87,.054),w,(-1)**j*.29,.11,.07)
    wind(at,d,160,2410,gain*.66,[0,0,d*.7,.19,d*.97,1,d,0])

def shore():
    # Two long breakers with a delayed foam wash.
    for at,a in ((95.4,1),(99.87,.71)):
        wind(at,6.3,120,580,.052*a,[0,0,1,.78,1.46,1,2.3,.47,4.86,.25,6.3,0])
        wind(at+.24,6.9,650,7340,.028*a,[0,0,1,.45,1.34,1,3.35,.54,6.9,0])
    wind(96,9.4,3300,10300,.015,[0,0,.96,.7,4.6,1,7,.54,9.4,0])
    droplets(95.7,8.1,1000,.025)
    # Individual flocks answer one another.
    for at,base,vol,x in [(101.45,1060,.043,-.54),(102.00,1230,.027,-.4),
             (102.33,920,.022,.48),(103.57,1450,.046,.26),(104.1,1290,.022,.34),
             (105.67,1170,.036,.59),(106.13,819,.021,.72),(107.1,1200,.014,-.48)]:
        d=R.uniform(.29,.69)
        t=clock(d)
        f=interp(t,0,.76,d*.17,1.,d*.32,1.045,d*.39,.98,d*.74,.89,d,.57)
        q=phase(f*base*(1+.011*np.sin(t*PI*2*27)))
        y=(np.sin(q)+.27*np.sin(q*2)+.19*np.sin(q*3)+.052*noise(t,1200,4200))*gate(t,d*.22,d*.52)
        sc(at,y,vol,x,.45,.42)
    for k in range(14):
        u=k/13
        t=clock(.28)
        z=noise(t,200,1180)*.48+noise(t,470,4350)*.12
        sc(103.4+u*2.8,z*gate(t,.11,.17),.04*np.sin(PI*u),1.67*u-.86,.36,.2)
    # Padding feet on a wooden pier. The two shoes sound different.
    for k in range(17):
        u=k/16
        a=(.17+.83*np.sin(PI*u)**1.5)
        at=107.84+u*5.82+R.uniform(-.025,.025)+(.02 if k%2 else 0)
        x=u*1.5-.75
        thud(at,a*.143,.36,108+14*(k%2),117,x,.25)
        t=clock(.28)
        contact=(noise(t,190,720)+noise(t,2010,6300)*.49)*gate(t,.003,.073)
        contact*= (np.exp(-t*31)+.37*np.exp(-np.abs(t-.07)*30))
        sc(at+.007,contact,.07*a,x,.43,.24)
        sc(at+.072,contact*.55,.043*a,x,.3,.18)

# Picture score -----------------------------------------------------
def swell(at,d,notes,volume=.08,direction=1):
    ns=notes.split()
    for j,n in enumerate(ns):
        x=string_sample(n,j%4)
        x=x[:seconds(min(3.7,d))]
        t=clock(x.size/SR)
        sc(at+d*j/len(ns),x*gate(t,.015,.31),volume,
           direction*(j/(len(ns)-1)-.5)*1.3,.44,.56)

def rub(at,x=-.53):
    t=clock(.16)
    snd=noise(t,280,3600)+noise(t,2460,2650)*.63
    snd*=.77+.21*np.sin(PI*2*(120*t+400*t*t))
    sc(at,gate(t,.11,.05)*snd,.011,x,.33,.14)

def harp(at,names,volume=.22,step=.50):
    # Fingerstyle thumb, index, middle. Some beats are left empty.
    for j,n in enumerate(names.split()):
        if n=='-': continue
        for i,name in enumerate(n.split('+')):
            a=volume*[1.,.64,.78,.83,.61,.68][j%6]
            pluck(at+step*j+R.uniform(-.007,.016)+.012*i,name,a,-.34+i*.38)

def stars():
    # The question
    wind(0,13,34,129,.014,[0,0,.53,.84,5,.42,8,1,13,0])
    wind(.13,8,900,3240,.004,[0,0,1,.39,3.5,.17,6.8,1,8,0])
    ask(1)
    bass(4.6,'A1',4.6,.046,2.9)
    chord(5.83,'A3 D4 E4',4.5,.040,2.23,1.33,.37)
    # A lone instrument, then a distant reed answering it
    pattern=[
       ('D2+A3 D3 F#3 E4 A3 F#3','D2','A3 D4 F#4'),
       ('C#3 E3 A3 E4 A3 -','C#2','E3 A3 C#4'),
       ('B2+D4 F#3 A3 D4 F#3 A3','B1','F#3 A3 D4'),
       ('G2 D3 B3 A3 B3 D4','G1','D3 G3 B3 D4'),
       ('E2+B3 B2 G3 D4 G3 B3','E2','G3 B3 F#4'),
       ('B2 A3 D4 F#3 B3 D4','B1','F#3 B3 D4'),
       ('A2+D4 E3 A3 C#4 E3 A3','A1','E3 A3 C#4 E4'),
       ('D2+A3 A2 D3 F#3 E4 A3','D2','F#3 A3 D4 E4')]
    for j,(p,root,ns) in enumerate(pattern):
        at=8+j*3
        harp(at,p,.26 if j<2 else .212)
        if j in (1,2,4,6,7):
            rub(at-.177)
        bass(at-.08,root,3.72,.072 if j<3 else .093,.3)
        chord(at-.26,ns,4.15,.035 if j<3 else .052,.94,1.12,.52)
    for u,n,d,old in [
       (13.4,'A4',.72,None),(13.96,'F#4',1.31,'A4'),(15.04,'D4',.65,None),
       (15.5,'C#4',.67,'D4'),(16,'B3',1.04,None),
       (17,'D4',1.9,None),(18.52,'A4',1.29,None),
       (19.92,'G4',1.29,None),(20.94,'F#4',.65,None),
       (21.39,'E4',1.22,'F#4'),(22.45,'B4',.73,None),(22.95,'A4',1.7,'B4'),
       (24.34,'F#4',1.,None),(25.08,'D4',1.21,None),
       (26.02,'E4',2.36,None),(28.02,'C#4',1.16,None),
       (28.97,'D4',3.0,None)]:
        reed(u,n,d,.072,old)
    passby(17.7,5.6,.083)
    wind(20.2,15.5,55,225,.022,[0,0,4.2,.69,6,.23,10,.82,11.8,1,15.5,0])
    # Fine ice dust hitting the hull
    for j in range(27):
        u=R.uniform(-1.29,1.29)
        tinkle(31.8+u,R.uniform(.62,1.80),.034*(1-abs(u)/1.29),u*.71)
    passby(31.83,2.79,.098,-1)
    # Sudden change of key at the descent
    for j,(root,v,ost) in enumerate([
        ('Bb1','F3 A3 D4 F4','Bb2 D3 F3 D4'),
        ('G1','G3 Bb3 D4 A4','G2 Bb2 D3 A3'),
        ('D2','A3 D4 F4 A4','D3 A3 D4 E4'),
        ('G1','D3 Bb3 D4 G4','G2 D3 G3 A3'),
        ('A1','E3 G3 D4 G4','A2 E3 A3 D4'),
        ('A1','E3 G3 C#4 E4','A2 E3 A3 C#4')]):
        at=32+2*j
        bass(at-.22,root,2.62,.117,.26)
        chord(at-.35,v,3.12,.059+j*.008,.81,.91,.62+j*.1)
        thud(at,.14+.018*j,1.6,43,98,far=.23)
        ns=ost.split()
        for i,m in enumerate([0,1,2,3,1,3,1,2]):
            pluck(at+i*.25,ns[m],(.18 if i%4==0 else .116),.37,True)
    # The horizon turns white, then sound vanishes.
    wind(34,12,32,117,.088,[0,0,6,.34,10,.61,11.91,1,12,0])
    upsweep(39.2,6.77,.111)
    chord(42.9,'Bb3 D4 A4 E5',3.4,.115,2.14,.27,1.13)
    wind(42,3.97,900,8900,.081,[0,0,2.15,.14,3.56,.57,3.9,1,3.97,0])
    thud(45.78,.36,.28,53,164)
    wind(45.76,.23,70,8800,.14,[0,0,.087,1,.19,.66,.23,0])
    for bus in (main,room,space):
        bus[:,46*SR:48*SR]=0
    print('I  ·  surface',int(time.monotonic()-start),flush=True)

def reprise():
    # Rewind fragments of the initial call.
    for j in range(3):
        n=seconds(.46+.22*j)
        x=glass()[j][:n][::-1]
        sc(47.75-n/SR,x*gate(clock(n/SR),.12,.035),.046,(j-1)*.62,.18,.13)
    wind(47.19,.97,90,1370,.045,[0,0,.48,1,.8,.12,.97,0])
    wind(48,9,34,129,.016,[0,0,.53,.84,5,.67,8,1,9,0])
    ask(49)
    for j in range(6):
        at=51.+j*.995
        thud(at,.119,.44,63,20,far=.032)
        thud(at+.189,.077,.33,76,25,far=.031)
    bass(51.2,'A1',3.5,.083,1.93)
    chord(52.,'B3 C#4 F#4',2.78,.055,1.95,.35,.5)
    passby(54.02,3.08,.168)
    # Hurrying down a different route, a 7+5-note sequence.
    for j,(root,notes,broken) in enumerate([
            ('B1','F#3 B3 D4 A4','B2 D3 F#3 B3 D4'),
            ('G1','D3 G3 B3 F#4','G2 B2 D3 G3 F#4'),
            ('D2','A3 D4 E4 F#4','D3 E3 A3 D4 F#4'),
            ('A1','E3 A3 C#4 E4','A2 E3 A3 C#4 E4'),
            ('G1','B3 D4 A4 B4','G2 D3 A3 B3 D4'),
            ('F#1','C#3 F#3 A#3 C#4','F#2 C#3 F#3 A#3 C#4')]):
        at=54+j*2
        bar=2 if j!=5 else 1.
        bass(at-.11,root,bar+.46,.13,.17)
        chord(at-.14,notes,bar+.48,.054+.004*j,.43,.46,.97)
        for i,k in enumerate([0,2,1,2,3,2,4,2,0,3,2,1][:int(bar*6)]):
            v=.062 if i%3 else .153
            pluck(at+i/6,broken.split()[k],v,.43 if i%2==1 else -.4,True)
        thud(at,.216,1.25,51,127)
        if j<5:
            thud(at+.75,.101,.7,78,65,.17)
            thud(at+1.48,.133,.57,62,93,-.14)
        felt(at+.04,notes.split()[-1],.093)
    passby(60.04,2.61,.096,-1)
    upsweep(62.43,2.58,.129)
    fissure(65)
    # Blue water filtered by the ice lid. High bubbles answer the swell.
    wind(65.,15.8,35,162,.061,[0,0,.43,1,1.48,.61,4,.29,12,.25,15.8,0])
    wind(65.,8.,213,840,.019,[0,0,.43,.76,1.69,1,4,.49,8,0])
    droplets(65.05,5.47,97,.016)
    for j,(n,v) in enumerate([
        ('B1','F#3 B3 C#4 D4'),('G1','G3 D4 A4'),('E2','E3 B3 F#4 G4')]):
        at=65.34+4.6*j
        bass(at,n,6.,.079,.92)
        chord(at-.19,v,6.75,.054,2.,2.,.36)
    for u,n in [(67.4,'F#4'),(68.12,'C#5'),(68.72,'D5'),(71.1,'B4'),
                (71.8,'A4'),(73.19,'D4'),(75.19,'E4'),(76.19,'B4'),(77.68,'F#4')]:
        felt(u,n,.072,length=5,far=.6)
    for u,ns in [(69.8,'B3 D4 F#4 A4 B4'),(74.66,'G4 D4 B3 G3 D3')]:
        swell(u,1.28,ns,.058,-1)
    # Stone archive opens, rotating into the ring.
    wind(77.7,6.8,42,135,.066,[0,0,1.83,1,3.08,.82,4.3,.55,6.8,0])
    thud(79.59,.29,2.07,43,188,far=.32)
    for i in range(12):
        u=(i/11)**1.45
        at=79.64+u*3.46
        thud(at,.121*(1-u**2),.62,108+13*i,86,.52-u,.36)
        tinkle(at+.03,.22+.034*i,.052-.024*u,.72-u*1.6)
    bass(79.47,'A1',6.8,.102,.26)
    chord(78.86,'E3 A3 D4 E4',6.56,.064,1.47,2.0,.69)
    ask(84,.87,True)
    # An engraved memory starts to move.
    chord(87.19,'D3 G3 B3 F#4',6.4,.058,1.92,1.78,.62)
    bass(87.87,'G1',5.26,.089,1.61)
    swell(89.76,1.74,'D3 B3 D4 G4 A4 B4 D5 F#5 A5',.116)
    for j in range(6):
        tinkle(90.08+j*.25,[.611,.911,1.03,1.22,1.84,1.64][j],.023, -.71+.26*j)
    bass(92.33,'A1',4.91,.082,1.26)
    chord(92.2,'A3 B3 C#4 E4',5.08,.062,1.2,1.52,.61)
    reed(91.64,'D4',2.26,.049)
    reed(93.51,'E4',2.26,.061,'D4')
    wind(93.36,3.4,480,2770,.019,[0,0,2.1,.68,2.59,1,3.4,0])
    print('II  ·  vault',int(time.monotonic()-start),flush=True)

def memories():
    shore()
    for i,(root,notes,arpeggio) in enumerate([
      ('G1','G3 B3 D4 F#4','G2 D3 B3 A3 D3 B3'),
      ('A1','E3 A3 C#4 E4','A2 E3 C#4 E4 A3 E3'),
      ('B1','F#3 A3 D4 F#4','B2 F#3 D4 A3 F#3 -'),
      ('F#1','D3 F#3 A3 D4','F#2 D3 F#3 A3 D4 -'),
      ('E2','G3 B3 D4 F#4','E2 B2 G3 D4 G3 B3'),
      ('A1','E3 A3 B3 D4','A2 E3 B3 D4 A3 -')]):
        at=96+i*3
        bass(at-.28,root,4.,.076,.33)
        chord(at-.36,notes,4.33,.041 if i<4 else .048,1.19,1.31,.48)
        harp(at,arpeggio,.17 if i<4 else .147)
        if i==2 or i==4:
            rub(at-.14)
    for u,n,d in [(96.01,'B4',2.1),(97.67,'A4',1.66),(99.06,'E4',2.59),
              (101.56,'C#4',.67),(102.04,'D4',2.),(103.7,'F#4',1.33),
              (105.12,'A4',1.95),(106.83,'F#4',1.29),(107.92,'E4',2.44),
              (110.04,'D4',.93),(110.93,'B3',2.14),(112.66,'A3',1.65)]:
        reed(u,n,d,.056,None,-.06)
    # As the last child passes, the low pedal comes back.
    for j,(root,ns,hi) in enumerate([
        ('B1','F#3 A3 B3 D4','F#4'),
        ('A1','E3 A3 B3 C#4','E4'),
        ('G1','D3 G3 B3 D4','B4'),
        ('E2','G3 B3 D4 E4','G4'),
        ('F#1','C#3 F#3 B3 D4','F#4'),
        ('G1','G3 B3 D4 A4','D5')]):
        at=114+j*2
        bass(at-.22,root,2.67,.106,.31)
        chord(at-.3,ns,3.05,.061+j*.004,.81,1.08,.85)
        felt(at,hi,.124,pan=.27)
        bow(at-.15,hi,2.69,.055,.24,.66,.78,.56)
        if j<5:
            pluck(at+.98,ns.split()[2],.151)
        if j in (0,3,5):
            roll(at,root+' '+ns,.137,.043)
    wind(114.2,13.,40,270,.044,[0,0,3,.16,8,.48,11,1,13,0])
    # The pulse accelerates as the tide comes back.
    at=116
    while at<136.91:
        u=(at-116)/21
        thud(at,.157+.07*u,.41,51,48,far=.06)
        thud(at+.21-.093*u,.075+.062*u,.27,69,41,far=.045)
        at+=1.18-.87*u
    for j,(root,ns,arp) in enumerate([
        ('G1','B3 D4 F#4 A4','G2 D3 G3 B3 D4'),
        ('A1','A3 C#4 E4 A4','A2 E3 A3 C#4 E4'),
        ('B1','F#3 B3 D4 F#4','B2 F#3 A3 B3 D4'),
        ('A1','G3 A3 C#4 E4','A2 E3 G3 A3 C#4'),
        ('G1','G3 B3 D4 A4','G2 D3 G3 B3 D4'),
        ('A1','E3 A3 B3 E4','A2 E3 A3 B3 E4')]):
        at=126+2*j
        bass(at-.21,root,2.65,.149,.24)
        chord(at-.36,ns,3.03,.082 if j<3 else .071,.84,.93,1.3)
        thud(at,.198,1.63,39,201)
        for i,n in enumerate([0,1,2,3,2,4,1,3]):
            v=.159 if i%2==0 else .108
            pluck(at+i*.25,arp.split()[n],v if j<3 else v*.71,(-1)**i*.38,True)
    wind(125.79,11.26,46,197,.065,[0,0,3,.4,8,.48,10.91,1,11.26,0])
    upsweep(126.05,10.95,.087)
    wind(131.,6.,640,6200,.043,[0,0,2,.23,4.6,.48,5.97,1,6,0])
    ask(131,1.34)
    for bus in (main,room,space):
        bus[:,137*SR:141*SR]=0
    # An almost inaudible inhalation in the visor.
    wind(137.56,1.97,480,1900,.0057,[0,0,.32,.52,.88,.98,1.07,1,1.35,.65,1.89,0])
    print('III  ·  memories',int(time.monotonic()-start),flush=True)

def answer():
    ring(140,3,1.28,True)
    # The last note finds its root, then the rest of the orchestra enters.
    felt(140.024,'D3',.189,pan=-.16,length=8,far=.49)
    bass(140.,'D2',5.,.154,.88)
    bow(140.12,'A3',6.65,.09,.22,2.17,2.,.72)
    chord(140.08,'D3 A3 D4 E4 F#4',5.96,.085,2.4,1.75,.95)
    swell(141.28,2.73,'D2 A2 D3 F#3 A3 D4 E4 F#4 A4 D5',.138)
    # Wide wavefront.
    upsweep(141.92,2.17,.057)
    thud(144,.33,3.52,36.7,97,far=.35)
    wind(143.18,9.76,42,192,.055,[0,0,.91,1,2.24,.61,5.26,.34,9.76,0])
    wind(143.94,6.1,800,8300,.032,[0,0,.23,1,1.26,.64,3.91,.23,6.1,0])
    # Six bars recover the rhythm that was lost at the first reset.
    for j,(root,ns,p) in enumerate([
      ('G1','G3 B3 D4 F#4 A4','G2+D4 D3 B3 F#4 A3 D4'),
      ('A1','A3 C#4 E4 A4','A2+E4 E3 C#4 A3 E4 D4'),
      ('B1','F#3 B3 D4 F#4 A4','B2+D4 F#3 A3 D4 F#4 D4'),
      ('F#1','A3 D4 F#4 A4','F#2+A3 D3 F#3 A3 D4 E4'),
      ('G1','G3 A3 B3 D4 F#4','G2+B3 D3 A3 D4 F#4 D4'),
      ('A1','E3 A3 B3 D4 E4','A2+A3 E3 B3 D4 E4 -')]):
        at=144+j*3
        bass(at-.25,root,3.84,.136 if j<4 else .105,.36)
        chord(at-.36,ns,4.26,.093 if j<4 else .068,1.05,1.17,1.22)
        harp(at,p,.217)
        if j in (1,2,3):
            thud(at,.188,1.97,41,88,far=.3)
        if j<5:
            felt(at,root,.104,pan=.06,far=.36)
    for at,n,d in [(143.88,'D5',1.34),(144.96,'B4',.78),(145.45,'A4',1.77),
           (146.91,'E5',1.84),(148.49,'C#5',1.04),(149.19,'A4',.86),
           (149.85,'F#5',2.02),(151.61,'E5',.86),(152.21,'D5',1.12),
           (152.95,'A4',2.74),(155.19,'F#4',.86),(155.89,'G4',1.57),
           (157.23,'B4',1.92),(158.92,'A4',2.28),(160.87,'E4',2.79)]:
        bow(at,n,d,.094,.03,min(.41,d*.31),min(.53,d*.32),.53)
        felt(at+.085,n,.094 if at<156 else .069,pan=.28)
    bass(161.88,'D2',4.9,.065,.82)
    chord(161.39,'D3 A3 E4',5.49,.044,1.3,2.11,.39)
    wind(158.,21.,33,139,.016,[0,0,2,1,6,.55,10,.72,16,.52,21,0])
    ask(166,.68,True)
    ring(171,3,.67,True,True)
    roll(171.07,'D2 A2 D3 F#3 A3 D4',.18,.069)
    bass(171.07,'D2',6.87,.061,.64)
    chord(171.25,'A3 D4 F#4',6.9,.033,1.53,3.1,.41)
    print('IV  ·  answer',int(time.monotonic()-start),flush=True)

def finish(path):
    fir_space(room,1.85,14)
    fir_space(space,7.3,16)
    # Fade the direct sound on the two edits. The second gap holds a breath.
    t=clock(dur)
    edits = interp(t,0,0,.3,1,45.924,1,45.995,0,46.93,0,47.22,1,
                     136.944,1,137.,0,137.47,0,137.56,1,176.,1,179.81,0)
    x=bp(main,26,14500)
    x*=edits
    # Broad automation preserves the difference between the vault and the tide.
    x*=interp(t,0,1,6,1,10,1.16,26,1.13,32,.94,40,.92,45.98,.8,
              47,1,51,1,54,.90,62,.88,65,.84,66.4,.53,69.8,1.08,78,1.09,80,.96,
              84,1,95,1.14,108,1.13,113,1.13,121,.99,126,.93,136.9,.84,
              138,1,140,1,144,.98,153,.98,157,1.01,165,1.03,180,1.03)
    # Stereo-linked soft limiter. Peak reduction is reserved for transients.
    from scipy.ndimage import maximum_filter1d
    x *= 1.245
    peak=maximum_filter1d(np.abs(x).max(axis=0),seconds(.028))
    alt=np.maximum(1,peak/.78)
    gain=sig.sosfilt(sig.butter(1,48,fs=SR,output='sos'),1/alt)
    x*=gain
    x=x / (1. + (x/.94)**6)**(1/6)
    y=sig.resample_poly(x,3,2,axis=1).T
    wavfile.write(str(path),48000,(np.clip(y,-.93,.93)*32767.).astype('<i2'))
    print('Stereo mix',path.name,'in',round(time.monotonic()-start,2),'s',flush=True)

if __name__ == '__main__':
    stars()
    reprise()
    memories()
    answer()
    finish(Path(__file__).with_name('score.wav'))
