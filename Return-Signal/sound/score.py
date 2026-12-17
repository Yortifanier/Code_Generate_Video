"""An Answer / 来信 — procedural sound edit. Run where the outputs should go."""
from pathlib import Path
import subprocess
import numpy as np
from scipy import signal
from signals import DISPATCHES
from voice import speak, sr

seconds = 312
size = seconds * sr
rng = np.random.default_rng(29376)
pi = np.pi
circle = 2*pi
mix = np.zeros((2, size), dtype='f')
space = np.zeros_like(mix)
radio = np.zeros_like(mix)
duck = np.ones(size, dtype='f')


def clock(seconds):
    return np.arange(round(seconds*sr), dtype='f') / sr


def play(start, x, gain, pan=0, send=0, bus=mix):
    left = round(start*sr)
    i = max(0, -left)
    j = min(len(x), size-left)
    if j <= i:
        return
    sl = slice(left+i, left+j)
    for chan, p in enumerate((1-pan, 1+pan)):
        src = x[i:j] * (gain*np.sqrt(p))
        bus[chan, sl] += src
        if send:
            space[chan, sl] += src * send


def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-12)


def band(x, lo, hi, order=2):
    filt = signal.butter(order, [lo, hi], fs=sr, btype='bandpass', output='sos')
    return signal.sosfilt(filt, x).astype('f')


def air(t, lo, hi):
    x = band(rng.standard_normal(len(t), dtype='f'), lo, hi)
    return x / rms(x)


def taper(t, attack=.01, release=.08):
    return np.clip(t/attack,0,1) * np.clip((t[-1]-t)/release,0,1)


def frequency(n):
    return 440*2**((n-69)/12)


def ass_time(t):
    m, rest = divmod(round(100*t), 6000)
    return f'0:{m:02}:{rest//100:02}.{rest%100:02}'


def srt_time(t):
    m, rest = divmod(round(1000*t), 60000)
    return f'00:{m:02}:{rest//1000:02},{rest%1000:03}'


def receivers():
    ass = ['''[Script Info]
Title: 来信
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CN,Noto Sans CJK SC,37,&H00FAF8F2,&H00FAF8F2,&H470A0703,&H80000000,0,0,0,0,100,100,1,0,1,1.6,1,2,80,80,43,1
Style: RX,DejaVu Sans,21,&H00CEC3B4,&H00CEC3B4,&H400A0703,&H80000000,0,0,0,0,100,100,0.35,0,1,1,1,2,80,80,18,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text''']
    srt = []
    for seq, (start, port, voice, rate, pitch, pairs) in enumerate(DISPATCHES):
        cursor = start
        pan = .12*np.sin(seq*5)
        for j, (text, cn) in enumerate(pairs):
            x = speak(text, voice, round(.83*rate), pitch)
            length = len(x)/sr
            # Compress before the radio filtering so whispered consonants travel.
            x = band(x, 165, 5200)
            power = signal.sosfilt(signal.butter(1, 9., fs=sr, output='sos'), x*x)
            x = x / (.0002 + np.abs(power))**.28
            x = band(np.tanh(1.85*x), 235, 3650+200*(seq%4), 3)
            t = np.arange(len(x), dtype='f')/sr
            x *= taper(t, .003, .012) * (1+.034*np.cos(50*circle*t))
            x = x / rms(x)
            for dt, vol, p in [(0,.101,pan),(.051,.009,-.75),(.082,.007,.68),(.226,.003,-pan)]:
                play(cursor+dt, x, vol, p, .029, radio)
            a = cursor - .14
            b = cursor + max(1.8, length+.53)
            if j == len(pairs)-1:
                b += .29
            if seq == len(DISPATCHES)-2:
                b = 252.5
            assert b < (DISPATCHES[seq+1][0]-.2 if seq+1<len(DISPATCHES) else seconds)
            for style, words in [('CN',cn),('RX',text)]:
                stamp = ass_time(a)+','+ass_time(b)
                # Relay location appears just once per exchange, as speaker ID.
                if not j and seq not in (0, 12, 13) and style == 'CN':
                    words = r'{\fs25\c&HCFBA96&}〔'+port+r'〕 {\rCN}'+words
                ass.append(f'Dialogue: 0,{stamp},{style},{port},0,0,0,,'+r'{\fad(110,180)}'+words)
            srt.append(f'{len(srt)+1}\n{srt_time(a)} --> {srt_time(b)}\n'+
                       (f'〔{port}〕' if not j and seq not in (0, 12, 13) else '')+cn+'\n')
            cursor += length+1.
        # An imperfect squelch, a little analog intermodulation, no loud static.
        duration = cursor-start-.6
        t = clock(duration+.85)
        play(start-.54, air(t, 600, 5600)*taper(t,.08,.11), .0032, pan, bus=radio)
        for dt in [-.46, duration+.05]:
            t = clock(.23)
            play(start+dt, air(t, 430, 3400)*np.exp(-23*t)*taper(t,.001,.04),
                 .025, pan, bus=radio)
        t = clock(duration+2.5)
        k = round((start-1)*sr)
        duck[k:k+len(t)] *= 1 - .48*taper(t, .88, 1.5)
    Path('captions.ass').write_text('\n'.join(ass)+'\n', encoding='utf8')
    Path('zh.srt').write_text('\n'.join(srt), encoding='utf8')
    print(len(srt), 'messages rendered', flush=True)


def pad(start, duration, note, gain, pan=0., edge=.15):
    t = clock(duration)
    f = frequency(note)
    attack = min(3.5, duration*.32)
    amp = .5-.5*np.cos(pi*taper(t, attack, min(duration*.35, 4.2)))
    # Slowly detuned choruses, open fifth above a low stopped-pipe fundamental.
    phi = circle*rng.random()
    p = circle*f*t + .28*np.sin(phi+1.1*t) + .02*np.sin(27*t) + phi
    x = np.sin(p) + .48*np.sin(p+.33+circle*t*(.07+.0012*f))
    x += edge*(np.sin(2*p)+.64*np.sin(3*p)+.25*np.sin(5*p))*(.74+.26*np.cos(phi+t))
    play(start, x*amp, gain, pan, .52)


def bell(start, note, gain, pan, long=1):
    f = frequency(note)
    t = clock(5.8*long)
    x = t*0.
    for h, level, decay in [(1,1,1.16),(2.005,.33,.53),(2.998,.12,.35),(4.25,.21,.11),(5.32,.05,.074)]:
        if h*f < 9700:
            x += np.sin(circle*f*h*t+.12*np.sin(26*t))*level*np.exp(-t/(decay*long))
    play(start, x*taper(t, .006,.36), gain, pan, .9)


def motif(start, gap, gain, shift=0, long=1):
    for i,n in enumerate([76,81,78]):
        bell(start+i*gap, n+shift, gain*[1,.86,.93][i], (i-1)*.26, long)


def pulse(start, gain, pitch=41., pan=0):
    t = clock(2.3)
    p = circle*(pitch*t+2.73*(1-np.exp(-25*t)))
    play(start,(np.sin(p)+.25*np.sin(2*p))*np.exp(-3*t)*taper(t,.005),gain,pan,.19)


def swell(end, duration, amp, pan):
    t = clock(duration)
    a = (t/duration)**3*taper(t, 1, min(duration*.16,.4))
    play(end-duration, (air(t, 80,520)+.12*air(t, 1900, 5800))*a, amp, pan,.64)


def opening():
    # Radio hiss gives way to a hull resonating at two pitches.
    for i in range(14):
        t = clock(29)
        for side in (-.75,.75):
            x = (air(t, 39, 126) + .22*air(t, 210, 790))*taper(t, 9,10)
            play(i*17, x, .007, side, .03)
    for i in range(96):
        start = rng.uniform(1,86)
        t = clock(.28)
        f = rng.choice([167,245,332,587,657,830,951])
        x = np.sin(circle*t*f+.013*np.sin(circle*3*f*t))+.41*air(t,1700,6900)
        play(start,x*np.exp(-36*t)*taper(t,.002),rng.uniform(.004,.016),rng.uniform(-1,1),.5)
    for i in range(7):
        pad(i*12, 17, [28,28,30,28,35,26,33][i], .042)
        pad(i*12+2, 16, [47,54,54,52,54,57,59][i], .012, (-1)**i*.7)
    for start in [2.8,25.7,42.3,59.9,79.2]:
        pulse(start, .092)
        pulse(start+.42,.035,55,.21)
    motif(17.8, .61, .092)
    motif(39.5, 1.34, .036, -12, 1.5)
    bell(57.8, 76, .048, .3, 2.1)
    swell(60.2, 8,.073,-.39)
    swell(80.1, 4,.052,.5)


def ascent():
    # Rise from machinery to a choral arch. Two bass voices diverge as
    # the mirrored image emerges, then the receiver drops to near silence.
    chords = [
        (80,  [26,45,50,54,61]),
        (94,  [30,49,52,57,61]),
        (109, [35,47,50,54,61]),
        (122, [33,40,52,57,59]),
        (133, [31,43,50,54,59]),
        (145, [26,45,52,54,57]),
        (155, [28,47,54,55,59]),
        (166, [30,42,49,52,57]),
        (177, [26,45,50,54,61]),
        (189, [31,43,50,57,59]),
        (199, [28,47,52,54,59]),
        (209, [35,47,50,54,61]),
        (218, [33,40,52,57,59]),
        (227, [26,45,50,54,64]),
    ]
    for i,(start, notes) in enumerate(chords):
        duration = chords[i+1][0]-start+4.8 if i+1 < len(chords) else 11.2
        vol = .64 + .42*i/len(chords)
        for j, note in enumerate(notes):
            amp = [.069,.028,.024,.022,.017][j]*vol
            pad(start-2+rng.uniform(-.42,.42),duration,note,amp, [0,-.4,.66,-.7,.37][j], .23)
        if i >= 5:
            pad(start, duration-2, notes[4]+12,.009*vol,-.52)
        for j in range(3 + int(i>6)):
            n = notes[1+(i-j)%4]+12
            bell(start+j*1.48,n,.021*vol,np.sin(j+i)*.86,1.34)
    for t in [94,109,133,155,177,189,209,227]:
        swell(t,7, .065, np.sin(t)*.5)
        pulse(t,.113,36.71)
    motif(113,.78,.053,0,1.53)
    motif(151,.84,.057,0,1.72)
    motif(170.1,1.4,.059,-12,1.4)
    motif(192.1,1.47,.06,0,1.62)
    motif(211.6,.84,.054,0,2.1)
    motif(230.8,1.12,.081,0,1.92)
    motif(246.35,.61,.074,0,.72)


def rupture():
    # Eight traversals, ten correlated transient/pressure pairs in each.
    for row in range(8):
        start = 253 + row*5.5
        direction = (-1)**row
        f = [36.71, 34.65, 32.7, 30.87, 36.71, 34.65, 30.87, 29.14][row]
        t = clock(5.1)
        p = circle*(f*2*t + 1.5*t*t)
        tension = np.sin(p+.12*np.sin(p*3))+.27*np.sin(2.066*p)
        play(start,tension*taper(t,.54,.43),.046,.2*direction,.3)
        # Reverse, then break the three-note call into inharmonic fragments.
        for j in range(3):
            bell(start+j*.75, [66,69,64][j]-row*.35, .039, direction*(1-j)*.76,.67)
        swell(start, .86 if row else .29,.122,-.64*direction)
        for col in range(10):
            now = start + col/2
            pan = (col/4.5-1)*.87*direction
            weight = 1 if col%3 == 0 else .66
            if col == 0 or (col == 9 and row == 7):
                weight = 1.36
            t = clock(1.6)
            p = circle*(f*t+2.1*(1-np.exp(-38*t)))
            body = (np.sin(p)+.26*np.sin(2*p))*np.exp(-4.6*t)
            grit = air(t,120, 1500)*np.exp(-9*t)
            rumble = air(t,48,180)*np.exp(-3.85*t)
            x = (.23*body+.063*grit+.072*rumble)*taper(t,.003)
            play(now, x, weight, pan*.48, .32)
            t = clock(.48)
            p = circle*(230*t+18*(1-np.exp(-43*t)))
            fracture = (air(t,1400,7200)+.3*np.sin(p))*np.exp(-22*t)
            play(now, fracture*taper(t,.001),.104*weight,pan,.77)
            play(now+.08, fracture[::-1]*taper(t,.005,.089),.017,-pan,.52)
    pulse(296.11,.27,33)
    t = clock(8.0)
    play(296, np.sin(2*pi*1760*t)*np.exp(-.67*t)*taper(t,.28),.034,-.11,.85)
    play(296, air(t,55,300)*np.exp(-.83*t)*taper(t,.02),.117,0,.2)
    bell(306.93,76,.032,.08,1.3)
    bell(307.54,81,.023,-.09,1.4)
    # Receiver closes before the expected third tone.
    t = clock(.19)
    play(308.15,air(t,1600,3900)*np.exp(-38*t)*taper(t,.001),.027,.15)


def master():
    for i in range(2):
        t = clock(4.6)
        ir = air(t,170,4900)*np.exp(-1.48*t)*taper(t,.07)
        ir[:round(.038*sr)] = 0
        ir /= np.sqrt(ir@ir)
        tail = signal.oaconvolve(space[i], ir)[:size]
        mix[i] = (mix[i]+.39*tail)*duck + radio[i]
        mix[i] = band(mix[i], 24, 9900)
    out = .721*np.tanh(mix*2.32)
    out[:,-sr*3:] *= np.linspace(1,0,sr*3,dtype='f')**2
    print('peak', abs(out).max(), 'rms', rms(out), flush=True)
    subprocess.run([
        'ffmpeg','-loglevel','error','-y','-f','f32le','-ac','2','-ar',str(sr),
        '-i','pipe:0','-c:a','aac','-ar','44100','-b:a','160k','-movflags','+faststart',
        'mix.m4a'], input=out.T.tobytes(),check=True)


if __name__ == '__main__':
    receivers()
    opening()
    ascent()
    rupture()
    master()
