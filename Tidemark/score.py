"""TIDEMARK · Glass in the wake. A synthetic shoreline, tuned steel and air."""
import numpy as np
import scipy.signal as sp
import scipy.io.wavfile as wav
from math import pi
F=48000
duration=24
N=F*duration
stems=np.zeros((N,2))
rng=np.random.default_rng(406)
S=np.sin
def tone(hz,t):
    return S(2*pi*hz*t)
def env(t,start,end,attack=.03,decay=.1):
    t=(np.clip((t-start)/attack,0,1)*np.clip((end-t)/decay,0,1))
    return t*t*(3-2*t)
def noise(t,f1,f2):
    a=sp.sosfilt(sp.butter(2,(f1,f2),'bandpass',fs=F,output='sos'),rng.normal(size=t.size))
    return a/(a.std()+1e-6)
def axis(d=duration):
    return np.arange(int(d*F))/F
def add(at,z,pan=0):
    a=int(at*F)
    z=z[:N-a]
    if len(z)==0:return
    if isinstance(pan,np.ndarray):pan=pan[:len(z)]
    stems[a:a+len(z),0]+=z*np.sqrt(1-pan)
    stems[a:a+len(z),1]+=z*np.sqrt(1+pan)
t=axis()
# Open-channel swells and two throttled diesel banks.
for side in [-1,1]:
    mod=.65+.25*S(2.1*t+side)+.14*S(4.7*t-side)
    bedenv=env(t,0,23.97,.6,1.1)*(1-.91*env(t,11.75,14.9,.65,1.7))
    add(0,bedenv*(.012*noise(t,180,1500)*mod+.004*noise(t,2500,7200)*mod**2+.018*noise(t,55,108)),side*.9)
    engine=env(t,0,12.52,1.8,.4)*(.48+.52*env(t,2,12,4,4))
    drift=t+.00045*S(t*1.65+side)
    add(0,engine*((.075+.012*tone(7.2,t))*tone(55+.19*side,drift)+.039*tone(110,drift)+.035*noise(t,26,77)),.21*side)
# Original harmonic arc. Soft bow attacks spread over the stereo field.
for start,end,notes in [(0,9.82,[110,164.81,220,261.63,329.63]),(5.3,12.53,[82.41,123.47,164.81,233.08,349.23,493.88]),(12.59,20.98,[65.41,98,130.81,146.83,196,277.18]),(18,24,[220,329.63,493.88,659.25])]:
    for i,f in enumerate(notes):
        a=env(t,start+.11*i,end,2.17,.84 if end<=12.54 else 2.73)
        for side in [-1,1]:
            q=2*pi*((f+.21*side)*t+.032*tone(4.3+i*.11,t)+.16*tone(.22,t))
            add(0,a*(.054/(1+i*.76))*(S(q)+.173*S(q*2)+.054*S(q*3)),rng.uniform(.31,.81)*side)
# Distant horn, with a slow breath in the lowest register.
for at,vol in [(1.41,.14),(4.85,.036)]:
    u=axis(3.84)
    e=env(u,0,2.82,.31,.48)
    h=110*u+.25*(1-np.exp(-8*u))+.024*tone(3.24,u)-4*np.maximum(u-2.3,0)**2
    harm=sum(S(2*pi*k*h+.3*k)*w for k,w in enumerate([0,1,.45,.27,.13,.08,.03,.014]))
    add(at,vol*e*(harm+.065*noise(u,600,1600)),.34)
# The glowing seam glisses from right to left. Inharmonic metallic glissandi.
u=axis(6)
pan=np.clip(.9-u*.35,-.93,.93)
for i in range(9):
    freq=440*(2**(i/4))
    phase=2*pi*freq*(u+.043*u*u+.0006*tone(1.31,u))
    cut=env(u,.18*i,4.98,.82,.65)
    add(7.51,cut*(S(phase)+.36*S(phase*1.0022)+.23*S(phase*.50))*.014,pan)
add(7.27,env(u,0,5.22,1.99,.29)*(.037*noise(u,3700,7100)+.074*noise(u,380,1350)),pan)
for i in range(370):
    at=rng.uniform(7.76,12.35)
    u=axis(rng.uniform(.015,.15))
    f=rng.uniform(510,7100)
    a=np.exp(-u*rng.uniform(35,201))*env(u,0,u[-1],.0004,.006)
    add(at,a*(noise(u,800,12000)+tone(f,u))*.037, np.clip(.91-(at-7.76)*.46+rng.uniform(-.22,.22),-1,1))
# Sub pressure and hull resonance. The cadence accelerates with collapse.
for i,at in enumerate([7,8.8,10.61,12.54,13.57,14.63,15.34,15.92,16.38,16.96,17.51,17.82,18.11,18.51]):
    u=axis(2.36)
    e=env(u,0,2.36,.009,.4)
    v=.57 if i<3 else 1 if i==3 else .6
    sub=S(2*pi*(37*u+4*(1-np.exp(-19*u))))*.37
    add(at,e*np.exp(-3.7*u)*v*(sub+.13*noise(u,43,186)),0)
    if i in [0,1,3]: continue
    freq=rng.uniform(105,221)
    clang=sum(tone(freq*k,u)*np.exp(-u*k*1.5)/k for k in [1,2.44,3.09,4.76,7.91,11.33])
    add(at,e*(clang*.076+noise(u,131,2018)*np.exp(-4*u)*.12),rng.uniform(-.84,.84))
# Aerated water. Late shallow-water wash and the last, lone tender.
for j in [-1,1]:
    v=env(t,13.4,21.5,3.9,3.1)
    add(0,v*(.082*noise(t,42,200)+.043*noise(t,330,1430)+.015*noise(t,2500,6300)),.83*j)
for i in range(210):
    u=axis(.85)
    at=rng.uniform(14.3,20.65)
    k=rng.uniform(.53,1.38)
    add(at,env(u,0,u[-1],.079,.39)*(.012*noise(u,550*k,4100*k)+.016*noise(u,140*k,500*k)),rng.uniform(-1,1))
for n in range(23,29):
    at=(pi*.5+2*pi*n)/7.6
    u=axis(.79)
    add(at,env(u,0,.175,.016,.065)*(.048*tone(988,u)+.017*tone(1976,u)),.031)
    add(at,env(u,0,.79,.07,.3)*tone(988.5,u)*np.exp(-4.1*u)*.027,-.27)
# A short stereo diffusion and two distant reflections.
for side in [0,1]:
    u=axis(2.23)
    impulse=sp.sosfilt(sp.butter(2,2600,fs=F,output='sos'),rng.normal(size=len(u)))
    impulse*=np.exp(-u*3.18)*env(u,.042,2,.021,.6)
    impulse*=.27/np.linalg.norm(impulse)
    impulse[int(F*(.32+.038*side))]+=.108
    impulse[int(F*(.51-.036*side))]+=.073
    stems[:,side]+=sp.fftconvolve(stems[:,side],impulse)[:N]
stems*=env(t,0,23.99,.43,.7)[:,None]
master=np.tanh(stems*1.49)
master*=.903/np.max(abs(master))
print('Peak',np.max(abs(master)), 'RMS',np.mean(master**2)**.5)
wav.write('score.wav',F,np.round(master*32767).astype('int16'))
