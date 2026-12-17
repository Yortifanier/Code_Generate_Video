"""Synthesize the 32 s stereo miniature 'Dead letter office'. No samples."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
from pathlib import Path

rng=np.random.default_rng(397)
sr=48000; frames=32*sr
tau=2*np.pi
track=np.zeros((frames,2))
dry=np.zeros_like(track)
def noise(n,lo,hi):
    a=rng.standard_normal(n)
    a=sosfilt(butter(3,(lo,hi),fs=sr,btype='bandpass',output='sos'),a)
    return a/max(np.std(a),.00001)
def square(x):
    return np.minimum(1,np.maximum(x,0))
def smooth(x):
    x=square(x)
    return x*x*(3-2*x)
def time(d):
    return np.arange(int(d*sr))/sr
def put(at,sig,pan=.5,send=.6):
    i=int(sr*at)
    n=min(len(sig),frames-i)
    if n<=0:return
    v=np.stack((sig[:n]*np.cos(pan*np.pi*.5),sig[:n]*np.sin(pan*np.pi*.5)),axis=-1)
    dry[i:i+n]+=v*send
    track[i:i+n]+=v
def glass(at,hz,gain,width):
    t=time(5.8)
    phase=(hz*t+.011*np.sin(9*t)+1.6*np.exp(-t*20))*tau
    body=np.sin(phase)+.31*np.sin(1.997*phase+.04)+.14*np.sin(3.04*phase)
    edge=smooth(t/.006)*np.exp(-6*t)*np.sin(phase*5.146)
    put(at,gain*(body*smooth(t/.017)*np.exp(-t*1.36)+.19*edge),width,.9)
def swell(at,pitches,vol,dur):
    t=time(dur)
    envelope=smooth(t/(dur*.62))*smooth((dur-t)/(dur*.41))
    for i,p in enumerate(pitches):
        for pan in [.22,.74]:
            drift=.012*rng.random()
            phi=tau*p*(t*(.997+pan*.006)+drift*np.sin(.27*tau*t+rng.random()*tau)*.1)
            harmonics=np.sin(phi)+.32*np.sin(2*phi+.17)+.14*np.sin(3*phi-1.3)+.061*np.sin(5*phi+.5)
            put(at,harmonics*vol/(1+i)*envelope*(.77+.23*np.cos(1.5*t+i)),pan,.45)
def impact(at,hz,vol):
    t=time(4.1)
    phi=tau*hz*(t*1.03+.112*(1-np.exp(-t*19)))
    pulse=(np.sin(phi)+.23*np.sin(2.02*phi)+.14*np.sin(3.01*phi))*np.exp(-t*1.72)
    pulse+=noise(len(t),36,140)*.19*np.exp(-3*t)+noise(len(t),160,1500)*.061*np.exp(-7*t)
    put(at,smooth(t/.006)*pulse*vol,.5,.45)
def wind(at,d,gain,cut):
    t=time(d)
    env=smooth(t/d*1.42)*smooth((d-t)/d*3.4)
    for p in [.05,.91]:
        w=noise(len(t),28,cut)+.12*noise(len(t),340,3900)
        put(at,w*env*gain,p,.42)

t=time(32)
put(0,.125*(np.sin(tau*36.708*t)+.48*np.sin(tau*55.02*t)+.25*np.sin(tau*73.5*t))*smooth(t/3.6)*smooth((31-t)/2),.5,.21)
# Saturn / distant glass and ice flashes
swell(0,[73.416,110,146.8,220,277],.18,9.5)
wind(0,7.8,.069,440)
for i,(start,p) in enumerate([(1.08,440),(2.2,659.26),(3.33,587.33),(5.61,293.66)]):
    glass(start,p,.067,.28+.16*i)
for i in range(41):
    u=rng.random()
    glass(3.35+u*3.18,880*2**(rng.choice([0,2,7,9,14])/12),.0036+.013*u,rng.random())
impact(4.46,41.2,.34)
# Earth / a closer echo of the upper intervals
impact(7.5,49,.39)
swell(6,[97.999,146.83,196,246.94,293.67],.165,10.8)
wind(8.7,6.3,.083,290)
for at,p in [(8.2,293.66),(9.4,440),(10.55,392),(11.74,493.88),(12.96,369.99)]:
    glass(at,p,.061,rng.uniform(.25,.7))
impact(11.2,32.7,.36)
# Solar arcs and red-shift
impact(15,36.708,.75)
swell(13,[110,146.83,164.81,220,329.62,440],.221,11)
wind(12.2,11.4,.139,370)
wind(15,8.15,.057,3150)
for i in range(7):
    impact(16.8+.835*i,55-(3.5*i),.121+.029*i)
for i in range(14):
    pitch=[220,329.62,440,493.88,587.33,659.26,739.99][i%7]
    glass(16.75+i*.392,pitch*2**(i//7),.038,.14+.72*(i/14))
# All orbits converge to the centre, then silence
impact(22.5,36.708,.91)
swell(21.1,[73.416,110,146.83,220,293.66,329.63,440,659.26],.213,9.37)
wind(23.4,7.54,.067,900)
for i,p in enumerate([440,659.26,587.33,293.66]):
    glass(23.55+i*1.39,p,.096,.35+.1*i)
q=time(6)
put(25.35,.072*np.sin(tau*(220*q-18.29*q*q))*smooth(q/3.3)*smooth((6-q)/.81),.51,.55)
# Orthogonal diffuse tail in each channel
for k in range(2):
    q=time(4.35)
    room=noise(len(q),90,3700)*np.exp(-q*1.77)*smooth((q-.025)/.085)
    room/=np.linalg.norm(room)
    track[:,k]+=.46*fftconvolve(dry[:,k]+dry[:,1-k]*.24,room)[:frames]
track=sosfilt(butter(2,25,fs=sr,btype='highpass',output='sos'),track,axis=0)
track*=smooth(t/.45)[:,None]*smooth((31.86-t)/1.34)[:,None]
track=np.tanh(track*1.36)
track*=.9/np.max(abs(track))
Path('build').mkdir(exist_ok=True)
write('build/score.wav',sr,np.int16(track*32767))
