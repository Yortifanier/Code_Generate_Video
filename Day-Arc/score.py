"""Meridian 03 / Day Arc. A 30-second procedural stereo score.

Run with Python 3, numpy, scipy and ffmpeg. All oscillators, textures,
reverb impulses, machinery and cue events are synthesized here.
"""
import os
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal as sp

SR = 48000
LENGTH = 30
N = SR*LENGTH
rng = np.random.default_rng(30474)
TAU = 2*np.pi
dest = Path(__file__).resolve().parent / 'build' / 'score.m4a'
dest.parent.mkdir(exist_ok=True)
dry = np.zeros((N, 2))
send = np.zeros_like(dry)


def time(seconds):
    return np.arange(round(seconds*SR))/SR


def smooth(t, start, end):
    x = np.clip((t-start)/(end-start), 0, 1)
    return x*x*(3 - 2*x)


def env(t, knots):
    return np.interp(t, *zip(*knots))


def frequency(midi):
    return 440 * 2**((midi-69)/12)


def put(start, sig, gain, pan=0, wet=.2):
    left = round(start*SR)
    right = min(N, left+len(sig))
    n = right-left
    if n <= 0:
        return
    amp = gain*sig[:n]
    for j, weight in enumerate((np.sqrt(.5-.5*pan), np.sqrt(.5+.5*pan))):
        channel = amp*weight
        dry[left:right, j] += channel
        send[left:right, j] += channel*wet


def filt(sig, low, high, order=2):
    if not low:
        sos = sp.butter(order, high, 'lowpass', fs=SR, output='sos')
    else:
        sos = sp.butter(order, (low, high), 'bandpass', fs=SR, output='sos')
    return sp.sosfilt(sos, sig)


def hiss(n, low, high):
    x = filt(rng.standard_normal(n), low, high, 3)
    return x / np.sqrt(np.mean(x*x))


def oscillator(hz):
    return np.sin((TAU/SR)*np.cumsum(hz))


def bell(start, midi, gain, pan=0, tail=3):
    # Slightly inharmonic tines, damped attack and two slowly beating modes.
    t = time(tail)
    hz = frequency(midi)
    note = sum(vol*np.sin(TAU*hz*ratio*t)*np.exp(-rate*t/tail)
               for ratio, vol, rate in [(1, .79, 4), (1.002, .34, 3),
                       (2.002, .41, 7), (3.98, .18, 10), (6.11, .06, 19)])
    note += .045*hiss(len(t), 1700, 5900)*np.exp(-130*t)
    put(start, note*smooth(t, 0, .004)*smooth(t, tail, tail-.23), gain, pan, .86)


def section(start, stop, notes, volume, rise, fall):
    # Each desk has a slightly different bow attack and intonation.
    t = time(stop-start)
    bow = smooth(t, 0, rise)*smooth(t, stop-start, stop-start-fall)
    bright = smooth(t, 0, .72*rise)*smooth(t, stop-start, stop-start-.65*fall)
    for k, midi in enumerate(notes):
        base = frequency(midi)
        for j in range(2):
            phase = rng.uniform(0, TAU)
            vibrato = rng.uniform(4.6, 5.35)
            detune = rng.uniform(.0003, .0017)*(1 if j else -1)
            wave = (TAU*base*(1+detune)*t + phase
                    + .0004*base*np.sin(TAU*vibrato*t+phase)
                    + .27*np.sin(TAU*.26*t+phase))
            # Two sine banks and a breathing overtone band.
            x = np.sin(wave)+.44*np.sin(2*wave)+.23*np.sin(3*wave)
            x += bright*(.165*np.sin(4*wave)+.116*np.sin(5*wave)
                         +.083*np.sin(7*wave)+.045*np.sin(9*wave))
            x *= bow*(.945 + .055*np.sin(4*t+phase))
            if base < 120:
                x *= 1.2
            put(start, x, volume*.69, (-1 if j else 1)*(.26+.077*k), .61)


def bass(start, midi, duration, level):
    t = time(duration)
    p = TAU*frequency(midi)*t
    body = np.sin(p)+.45*np.sin(2*p)+.112*np.sin(3*p)
    put(start, level*body*smooth(t,0,.151)*smooth(t,duration,duration-.7), 1, wet=.05)


def slam(start, gain, pan=0):
    t = time(2.36)
    x = np.sin(TAU*(38*t + 2.2*(1-np.exp(-43*t)))) * np.exp(-3.48*t)
    x += .61*hiss(len(t), 45, 146)*np.exp(-6*t)
    x += .23*hiss(len(t), 91, 1911)*np.exp(-11.2*t)
    x += .11*hiss(len(t), 1876, 5233)*np.exp(-72*t)
    put(start, x*smooth(t,0,.003), gain, pan, .51)


def latch(at, amp, pan, size=1):
    t = time(size*.89)
    x = .83*hiss(len(t), 221, 1909)*np.exp(-48*t/size)
    x += .35*hiss(len(t), 1803, 9070)*np.exp(-99*t/size)
    x += sum(np.sin(TAU*f*t/size)*np.exp(-decay*t/size)*v
             for f, v, decay in ((194, 1.18, 28), (438, .34, 17), (973, .18, 12),
                                 (2173, .115, 9), (3387, .064, 12)))
    put(at, x*smooth(t,0,.0019), amp, pan, .42)


# Gate machinery. The three ascending intercom notes return above the earth.
for side in (-1, 1):
    t = time(5.85)
    tone = hiss(len(t), 69, 140) + .42*hiss(len(t), 311, 718)
    tone += np.sin(TAU*(91*t+.066*np.sin(t*8)))
    put(0, tone*smooth(t, 5.8, 4.4), .022, side*.64, .38)
for at, gain, pan, ratio in [(.16,.116,-.52,1.35),(.34,.075,-.45,.82),
        (1.02,.107,.62,1.21),(1.11,.046,.37,.65),(3.21,.128,-.35,1.35),
        (3.33,.083,.56,.8),(4.06,.13,.3,1.4),(4.219,.078,.24,.89)]:
    latch(at, gain, pan, ratio)
for t0, pan in ((.4,-.61), (1.15,.32), (3.35,.62)):
    t = time(1.5)
    a = (hiss(len(t), 760, 5030)+.29*hiss(len(t), 2800, 10248))
    put(t0, a*smooth(t,0,.028)*np.exp(-3.62*t), .042, pan, .48)
for t0,key in [(1.51,74), (1.87,81), (2.36,83)]:
    bell(t0, key, .061, -.25, 1.85)
section(0, 5.31, [38,45,52,57], .029, 1.5, 1.21)
bass(.1, 26, 4.51, .059)

# Throttle advance, turbo-compressor harmonics and cable-guide run-up.
t = time(15.21)
rpm = env(t, [(0,11),(2.25,17),(4.38,38),(4.61,43),
              (6.54,64),(9.45,97),(11.6,127),(14.95,155)])
rpm += .28*np.sin(TAU*.68*t)+.059*np.sin(TAU*9*t)
spin = TAU/SR*np.cumsum(rpm)
level = env(t,[(0,0),(1.16,.018),(3.21,.047),(4.43,.088),(4.55,.052),
               (9,.042),(12,.024),(14.5,.017),(14.97,0)])
motor = np.sin(spin*2)+.54*np.sin(spin*4)+.32*np.sin(spin*6.04)
motor += .116*np.sin(spin*12.22) + .07*np.sin(spin*20.12)
put(0, motor*level, .79, 0, .113)
for i in range(21):
    at = 4.72+2.49*np.log1p(i*.26)
    latch(at, .05*np.exp(-i*.073), (-1)**i*.53, .76/((1+i*.016)))
slam(3.24,.173)
slam(4.51,.446)
slam(9.99,.307)
# Asymmetric engine wash; slow pressure changes modulate faster turbulence.
for side in (-1,1):
    t = time(12.9)
    amp = env(t,[(0,0),(.87,.143),(1.01,1.3),(1.23,1), (2.91,.84),
                 (4.4,1.02),(6.17,.81),(6.51,1.1),(7.6,.68),(8.8,.97),
                 (10.47,.56),(11.15,.31),(11.442,0)])
    rumble = hiss(len(t), 34, 125)
    whoosh = hiss(len(t), 125, 494)
    grit = hiss(len(t), 499, 2213)
    rush = hiss(len(t), 1818, 7691)
    fan = (.84+.132*np.sin(16.11*t+side)+.063*np.sin(57.92*t)+
           .1*hiss(len(t), 7, 13))
    roar = 1.21*rumble + fan*(.55*whoosh+.294*grit+.103*rush)
    put(3.54, roar*amp, .098, side*.67, .113)
for start, width, gain, pan in [(6.56,1.49,.047,-.47),(8.77,1.43,.078,.48),
              (9.91,1.56,.082,-.55),(11.08,2.59,.092,.51),(13.59,1.23,.079,-.33)]:
    t = time(width)
    a = np.sin(np.pi*t/width)**2
    x = hiss(len(t),116,694)+.43*hiss(len(t),1693,5196)
    whistle = oscillator(1108-762*smooth(t,0,width))
    put(start, a*(x+.253*whistle), gain, pan, .224)

# Score rises out of the exhaust as the horizon curves into view.
section(3.99, 8.51, [33,45,50,53,57,64], .032, .76, .981)
section(7.41,10.67, [34,41,50,57,62,69], .041, .91, .83)
section(9.67,14.85, [36,43,48,55,62,64,67], .047, 1.43, 1.04)
for i in range(12):
    at = 4.506+i*.492
    key = (50,57,62,64,65,69,62,57,58,65,69,74)[i]
    bell(at, key, .029+i*.0015, .32*(-1)**i, 1.39)
for i, key in enumerate((60,67,72,74,76,79,81,86)):
    bell(10.014+.509*i,key,.049, .48*np.sin(2*i),1.97)
bass(4.53,33,3.37,.094)
bass(7.51,34,2.94,.093)
bass(10,36,4.73,.094)

# The vacuum cut. A short near-silence, then a wide open D-major ninth.
for start,key,duration,level in [(15.12,26,3.73,.093),(18.16,35,3.41,.067),
        (20.94,31,3.91,.105),(24.17,26,5.14,.091)]:
    bass(start,key,duration,level)
section(14.997,19.04,[38,45,54,57,62,64,69],.046,1.23,1.34)
section(17.61,21.77,[35,42,50,57,61,66],.045,1.38,1.19)
section(20.411,25.79,[43,50,54,59,62,69,71],.052,.932,1.78)
section(23.71,29.82,[38,45,54,57,62,64,69],.047,1.49,3.34)
for at, key, amp in [(15.49,74,.084),(16.33,81,.071),(17.31,83,.087),
                    (18.29,81,.073),(19.41,78,.071),(20.8,74,.089),
                    (21.29,79,.093),(22.37,86,.089),(23.11,85,.057),
                    (23.77,81,.067),(24.74,78,.068),(26.07,74,.075)]:
    bell(at,key,amp,.36*np.cos(5*at),4.52)
for i, pitch in enumerate([74,81,83]):
    bell(26.7+.457*i,pitch,.037,.23,3.5)
slam(21.036,.173)
for side in (-1,1):
    t = time(9)
    wash = hiss(len(t),460,2270)*.33+hiss(len(t),19,147)
    put(17, wash*smooth(t,0,4)*smooth(t,9,4.1), .039, side*.98, .41)

# Decorrelated hall impulses with early reflections and a darkening tail.
mix = dry.copy()
for i in range(2):
    t = time(4.7)
    ir = np.zeros_like(t)
    for band, limit, decay, weight in [(122,947,4.15,.72),
                (942,3290,2.86,.46),(3259,8000,1.87,.159)]:
        part = hiss(len(t),band,limit)*np.exp(-6.91*t/decay)*smooth(t,.028,.122)
        ir += weight*part/np.linalg.norm(part)
    for dt,g in ((.039,.25),(.061,.196),(.109,.117),(.162,.093)):
        ir[round((dt+i*.003)*SR)] += g
    mix[:,i] += sp.oaconvolve(.81*send[:,i]+.19*send[:,1-i],ir)[:N]*.792
    mix[:,i] = filt(mix[:,i],26,17450)
t = time(LENGTH)
mix *= (smooth(t,0,.19)*smooth(t,29.963,27.029))[:,None]
mix = .848*np.tanh(mix*1.83)
print('peak',np.max(abs(mix)), 'rms',np.sqrt(np.mean(mix**2)))
subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',
                '-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0','-threads','1',
                '-c:a','aac','-b:a','224k','-movflags','+faststart',str(dest)],
               input=mix.astype('<f4').tobytes(), check=True)
