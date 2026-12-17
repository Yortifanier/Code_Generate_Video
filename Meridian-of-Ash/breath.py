"""Meridian of Ash • algorithmic percussion, winds, flying cloth, choir.
No samples, third-party recordings or network calls."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
from math import pi
rate=48000
track=np.zeros((32*rate,2),dtype=np.float64)
rand=np.random.default_rng(625)
tau=2*pi
D=73.41619197935

def clock(duration):
    return np.arange(int(rate*duration),dtype=np.float64)/rate

def noise(t,lo,hi,n=2):
    filt=butter(n,[lo,hi],fs=rate,btype='bandpass',output='sos')
    a=sosfilt(filt,rand.standard_normal(len(t)))
    return a/max(np.std(a),.0001)

def taper(a):
    x=np.clip(a,0,1)
    return x*x*(3-2*x)

def place(pos,s,amp,pan=.5):
    start=int(rate*pos)
    n=min(len(s),len(track)-start)
    if n<1:return
    part=s[:n]*amp
    pan=np.broadcast_to(pan,len(s))[:n]
    track[start:start+n,0]+=part*np.sqrt(1-pan)
    track[start:start+n,1]+=part*np.sqrt(pan)

def drum(pos,amp,pan=.5,tone=1):
    t=clock(2.2/tone)
    k=t*tone
    boom=np.sin(tau*(46*k+2.1*(1-np.exp(-k*22))))*np.exp(-4.9*k)
    skin=noise(t,42,195)*.17*np.exp(-6*k)
    rattle=noise(t,330,2200)*.09*np.exp(-26*k)
    snap=noise(t,3000,7400)*.022*np.exp(-98*k)
    rim=np.sin(104*tau*k+.5)*.2*np.exp(-9.75*k)
    place(pos,(boom+skin+rattle+snap+rim)*taper(t/.004),amp,pan)

def bell(pos,f,amp,pan=.5):
    t=clock(6)
    bars=[(1,1),(1.26,.35),(2.007,.47),(2.93,.061),(3.6,.16),(5.34,.09),(6.68,.055),(10.01,.04)]
    c=np.zeros(len(t))
    for i,(factor,power) in enumerate(bars):
        a=tau*(t*factor*f+.05*np.sin(t*(i+7)))
        c+=np.sin(a)*power*np.exp(-t*(.73+.27*i))
    c+=noise(t,2300,7000)*.058*np.exp(-45*t)
    place(pos,c*taper(t/.003)*taper((6-t)/.87),amp,pan)

def silk(pos,duration,amp,pan):
    t=clock(duration)
    w=noise(t,142,1247)*.52+noise(t,30,196)*.37+noise(t,2490,5500)*.17
    l=t/duration
    pulse=np.sin(tau*(9*t+1.07*np.sin(4*t)))**4
    place(pos,w*(.46+.54*pulse)*np.sin(pi*l)**2,amp,pan)

def pipe(pos,duration,f,amp,pan):
    t=clock(duration)
    env=taper(t/.31)*taper((duration-t)/.61)
    phase=tau*(f*t+.018*np.sin(t*31)+.024*np.sin(t*22)+.41*np.exp(-t*14))
    sound=(np.sin(phase)+.06*np.sin(3.02*phase)+.13*np.sin(2*phase)+.071*noise(t,650,3620))*env
    place(pos,sound*(.9+.09*np.sin(8*t)),amp,pan)

def choir(pos,duration,score,level):
    t=clock(duration)
    for f in score:
        for i in range(4):
            freq=f*rand.uniform(.987,1.013)
            wobble=rand.uniform(.019,.069)*np.sin(t*rand.uniform(24,38))
            phi=tau*(freq*t+wobble+rand.uniform(0,1)+.24*np.exp(-t))
            source=np.zeros(len(t))
            for h in range(1,14):
                boost=(.16/h+.158*np.exp(-((h*freq-560)/164)**2)+.062*np.exp(-((h*freq-947)/137)**2))
                source+=boost*np.sin(phi*h+rand.uniform(0,tau))
            env=(.85+.15*np.cos(t*rand.uniform(1,5)))*taper(t/(duration*.44))*taper((duration-t)/(duration*.275))
            place(pos,source*env,level,.125+.25*i)

# Sand through the formation, cold upper air as the plane turns.
t=clock(32)
for i in range(2):
    motion=.58+.19*np.sin(2.13*t+2*i)+.17*np.cos(t*.75)+.06*np.sin(5.7*t)
    base=noise(t,42,142)+noise(t,161,530)*.42+noise(t,1850,5300)*.12
    env=(.78+.37*taper((t-7)/2)+1.98*taper((t-17)/4.8))*(1-.95*taper((t-23)/.72)+.76*taper((t-25.78)/.76))
    place(0,motion*env*base,.053,.125+.75*i)
for pos in [.6,2.3,3.08,4.79,5.53,6.7,7.73,7.99,8.47,9.06,10.56]:
    silk(pos,rand.uniform(.45,.97),rand.uniform(.084,.18),rand.uniform(.11,.9))

# D pentatonic, gliding into one minor second as the middle star goes dark.
drum(.26,.48,.46,.88)
bell(.38,2*D,.178,.32)
bell(2.05,4*D*1.5,.084,.75)
pipe(1.03,3.05,D*4,.135,.7)
pipe(3.35,1.34,D*4.5,.091,.7)
pipe(4.29,2.64,D*3,.093,.7)
choir(0,7,[D,D*1.5],.18)
for n in range(20):
    pos=6+n*.5
    drum(pos,.68 if n%4==0 else .4,.32 if n%2 else .63,1.2 if n%2 else .91)
    if n in [3,6,9,11,12,14,15,16,17,18,19]:
        drum(pos+.25,.245,.74,1.6)
    if n%4==0:
        bell(pos,D*[4,3,4.5,5,6][n//4],.138,.2+.5*rand.random())
# A pulse moves past the spectator, tracing the black-and-white blocks.
for i in range(65):
    pos=8+i*.125
    k=clock(.121)
    snap=(noise(k,810,3870)*.41+np.sin(k*776*tau))*np.exp(-64*k)*taper(k/.0009)
    place(pos,snap,.118 if i%4==0 else .069,.5+.47*np.sin(i*.32))
choir(5.62,6.46,[D,D*1.5,3*D],.21)
choir(10.86,5.77,[D*1.33,D*2,D*3],.234)
drum(16,1.1,.5,.75)
bell(16,D,.34)
choir(15.48,8.48,[D*1.5,D*2,D*3,D*4,D*4.19],.28)
for pos in [16.5,18,19,19.5,20.5,21,21.5,22,22.25,22.5,22.75,23]:
    drum(pos,.41,rand.uniform(.33,.72),1.16)
u=clock(7.66)
swirl=(np.sin((D/2*u+.94*u**2)*tau)*.33+noise(u,33,154)*.2+noise(u,730,1450)*.072)
place(16,swirl*taper(u/7.3)*taper((7.66-u)/.13),.95,.5+.32*np.sin(u*3))
bell(24.07,8*D,.079,.51)
drum(26,1.22,.48,.693)
bell(26,2*D,.3,.48)
choir(25.52,6.48,[D,D*2,D*3,D*4,D*6],.273)
pipe(27.89,3.68,D*4,.147,.31)
bell(29.61,D*4,.081,.8)
for i in range(15):
    silk(26+rand.random()*4,rand.uniform(.4,1.5),.063,.06+.88*rand.random())

# Open-air reflections from a city wall.
dry=track.mean(axis=1)
k=clock(3.56)
for i in (0,1):
    ir=noise(k,92,6500,1)*np.exp(-k*1.69)*taper(k/.079)
    ir/=np.linalg.norm(ir)
    track[:,i]+=.345*fftconvolve(dry,ir)[:len(t)]
    for ms,a in [(83,.152),(169,.131),(394,.099),(673,.069)]:
        n=int((ms+rand.uniform(0,28))*(rate/1000))
        track[n:,i]+=dry[:-n]*a
track*=taper(t/.24)[:,None]*taper((32-t)/1.25)[:,None]
track=.896*np.tanh(1.42*track)
write("breath.wav",rate,np.round(32767*track).astype('<i2'))
