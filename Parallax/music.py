"""Under two skies | original stereo score, 48 kHz, no samples."""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write

out = Path(__file__).resolve().parent / 'cache'
out.mkdir(exist_ok=True)
rate, seconds = 48000, 44
rng = np.random.default_rng(247)
mix = np.zeros((rate*seconds,2),np.float32)
tau = np.pi*2

def clock(length):
    return np.arange(round(rate*length))/rate

def envelope(t, a, d):
    return (1-np.exp(-t/a))*np.exp(-t/d)

def put(a, signal, gain, pan=0):
    k=round(rate*a)
    length=min(len(signal),len(mix)-k)
    pan=pan*np.pi/4+np.pi/4
    v=signal[:length]*gain
    if length>1000:
        v[-900:]*=np.linspace(1,0,900)
    mix[k:k+length]+=v[:,None]*np.array([np.cos(pan),np.sin(pan)])

def color(t,lo,hi):
    filt=butter(3,[lo,hi],btype='bandpass',fs=rate,output='sos')
    n=sosfilt(filt,rng.normal(size=len(t)))
    return n/np.std(n)

def choir(a,d,root,chord,level,attack=.5):
    t=clock(d)
    env=(1-np.exp(-(t/attack)**2))*(1-np.exp(-((d-t)/1.17)**2))
    for i,m in enumerate(chord):
        f=root*2**(m/12)
        for j in [-1,1]:
            slow=tau*(f+j*.15)*t+.22*np.sin(tau*(3.8+.37*j)*t+rng.uniform(0,tau))
            wave=np.sin(slow)+.33*np.sin(slow*1.9998)+.18*np.sin(3*slow)+.09*np.sin(5*slow)
            resonant=np.sin(round(729/f)*slow)*.064
            put(a,env*(wave+resonant)*(.87+.13*np.sin(t*4+i)),level/(2+i*.25),j*.63)

def impact(at, strength=1):
    t=clock(3.25)
    pitch=tau*(37.2*t+3.41*(1-np.exp(-t*23)))
    body=np.sin(pitch)+.52*np.sin(pitch*2.011)+.13*np.sin(pitch*4.17)
    put(at,body*envelope(t,.011,.64),strength*.52)
    for pan in [-.73,.73]:
        put(at,(.34*color(t,47,129)+.062*color(t,811,7102))*envelope(t,.007,.48),strength*.26,pan)

def bell(at,f,level,pan,d=2):
    t=clock(d)
    a=tau*f*t+.016*np.sin(5*t)
    x=np.sin(a)+.28*np.sin(2.725*a)+.246*np.sin(4.15*a)
    put(at,x*envelope(t,.008,.24*d),level,pan)

def swell(a,d,lo,hi,level):
    t=clock(d)
    u=t/d
    env=np.sin(np.pi*u)**2
    for pan in [-.85,.85]:
        x=color(t,lo,hi)
        put(a,x*env*(.81+.19*np.sin(4*t)),level*.48,pan)

# Broken strings, shards arriving in fifths
choir(0,8.1,73.416,[0,7,12,19],.093,1.6)
swell(0,6,2770,11941,.036)
for i in range(81):
    start=i*.061+rng.random()*.075
    f=587.33*2**(rng.choice([0,5,7,12,14,17,24])/12)
    t=clock(.73)
    put(start,np.sin(tau*f*(t-.207*t*t))*envelope(t,.012,.122),rng.uniform(.003,.024),rng.uniform(-.96,.96))
impact(4.89)
choir(4.35,6.8,48.99,[0,7,13,19],.16)
for i in range(8):
    bell(5.06+i*.53,146.83*2**([7,12,14,10,7,5,2,0][i]/12),.113,rng.uniform(-.76,.76))
swell(8,3.7,121,1280,.099)
# The chorus, then light well
impact(10.47,.8)
choir(9.7,6.4,109.99,[0,1,7,12,13,19],.085,1.12)
for i in range(17):
    t=clock(.41)
    put(10.4+i*.26,color(t,1647,5200)*envelope(t,.065,.079),.033,np.sin(i*.89))
choir(14.74,5.95,48.999,[0,7,12,19,24],.148,1)
for i in range(9):
    t=clock(4.95)
    f=98*2**(i*.5)
    gliss=tau*f*(.53*t+.124*t*t)
    put(15.02,np.sin(gliss)*np.sqrt(t/4.95),.012+i*.00077,(-1)**i*.76)
swell(16.3,5.2,54,315,.234)
swell(17,4.7,1071,8800,.069)
impact(19.96,1.4)
# Inverted city and orbital emergence
choir(20.1,6.73,73.416,[0,12,14],.081)
for i in range(5):
    t=clock(2.3)
    rev=np.sin(tau*t*293.66*2**([0,7,9,12,14][i]/12))*envelope(t,.12,.38)
    put(20.4+i*.518,rev[::-1],.125,(-1)**i*.56)
swell(22.12,3.52,62,2904,.152)
impact(25,.92)
choir(24.8,6.35,73.416,[0,7,12,15,22,26],.177,.75)
swell(25,5,89,526,.071)
choir(29.58,6.1,58.27,[0,7,12,16,23],.147)
choir(34.1,6.94,65.406,[0,7,12,14,19,24],.157)
# Gold via clock
for i in range(62):
    t=29.95+i*.15789
    motifs=[0,19,12,22,7,14,19,10]
    f=146.83*2**((motifs[i%8]+(0 if i<32 else 5))/12)
    bell(t,f,.071+.022*(i%4==0),np.sin(i*.72)*.6,1.13)
    if i%8==0:impact(t,.55)
    if i%2:
        a=clock(.118)
        put(t,color(a,4955,9441)*envelope(a,.001,.018),.034,(-1)**(i//2)*.88)
swell(37.5,4.41,96,312,.12)
swell(38.9,2.72,1904,8745,.089)
impact(41.09,.53)
bell(41.19,1174.66,.13,.05,2.57)
bell(41.2,587.33,.111,-.12,2.62)
# Diffuse late reflections, separately seeded for the two ears
for ch in range(2):
    t=clock(3.82)
    ir=color(t,175,8888)*envelope(t,.029,.72)
    ir=ir/np.linalg.norm(ir)
    wet=fftconvolve(mix[:,ch],ir,mode='full')
    mix[:,ch]+=.27*wet[:len(mix)]
    for delay,level in [(.18,.087),(.337,.056)]:
        k=round(rate*delay)
        mix[k:,ch]+=level*mix[:-k,1-ch]
mix*=np.clip(clock(seconds)/.7,0,1)[:,None]
mix*=np.clip((seconds-clock(seconds))/1.13,0,1)[:,None]
mix=np.tanh(mix*1.64)
mix*=.875/np.max(np.abs(mix))
write(out/'parallax.wav',rate,np.int16(mix*32767))
print('Stereo RMS',np.sqrt(np.mean(mix**2,axis=0)))
