"""Decode the master, verify shot timings, and take new stills for the gallery."""
from pathlib import Path
import json
import subprocess as sp
from PIL import Image
from hashlib import sha256
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json','film.mp4']))
v,a=info['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],v['codec_name'])==(1280,720,'24/1','h264')
assert (a['sample_rate'],a['channels'],a['codec_name'])==('48000',2,'aac')
assert abs(float(info['format']['duration'])-32)<.02
assert abs(float(a['duration'])-32)<.02
want=[32,166,232,330,379,502,555,660]
gallery=Image.new('RGB',(1280,292*4))
seals=set()
decoder=sp.Popen(['ffmpeg','-v','error','-xerror','-threads','1','-i','film.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
for n in range(768):
    raw=decoder.stdout.read(1280*720*3)
    assert len(raw)==1280*720*3,n
    seals.add(sha256(raw).digest())
    if n in want:
        im=Image.frombytes('RGB',(1280,720),raw)
        assert im.convert('L').getextrema()[1]>105,n
        if n==232: im.save('cover.jpg',quality=96,subsampling=0)
        # A persistent rainbow in the last reel means bloom feedback in overscan.
        if n==660:
            arr=list(im.crop((0,100,230,550)).resize((80,80)).getdata())
            assert sum(max(px)-min(px)>140 for px in arr)<100
        i=want.index(n)
        gallery.paste(im.crop((0,68,1280,652)).resize((640,292),Image.Resampling.LANCZOS),(i%2*640,i//2*292))
assert not decoder.stdout.read() and decoder.wait()==0
assert len(seals)>755,len(seals)
gallery.save('frames.jpg',quality=93,subsampling=0)
print(f'{len(seals)} unique frames, 768 frames decoded, 32 s, 48 kHz stereo')
