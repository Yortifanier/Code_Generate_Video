"""Video, sound, timeline and shot-level checks for the generated print."""
import json,subprocess as sp
from pathlib import Path
from PIL import Image
import numpy as np
p=Path(__file__).resolve().parent
def run(*args):
    return sp.check_output(args,cwd=p)
v,a=json.loads(run('ffprobe','-v','error','-show_streams','-of','json','film.mp4'))['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1280,720,'24/1',720)
assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
assert all(abs(float(l['duration'])-30)<.01 for l in (v,a))
small=np.frombuffer(run('ffmpeg','-v','error','-xerror','-i','film.mp4','-vf','scale=160:90','-f','rawvideo','-pix_fmt','gray','-'),np.uint8).reshape((720,90,160)).astype('f')
for lo,hi in [(18,108),(108,240),(240,360),(360,504),(504,680)]:
    shot=small[lo:hi]
    assert shot.std((1,2)).mean()>18
    assert abs(shot[12:]-shot[:-12]).mean()>2
audio=np.frombuffer(run('ffmpeg','-v','error','-xerror','-i','film.mp4','-vn','-f','f32le','-'),'<f4')
assert np.std(audio)>.01 and np.max(abs(audio))<1
sheet=Image.new('RGB',(1280,4*360))
for index,n in enumerate([32,125,184,229,328,416,538,673]):
    pixels=run('ffmpeg','-v','error','-ss',str(n/24),'-i','film.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-')
    im=Image.frombytes('RGB',(1280,720),pixels)
    if n==184:im.save(p/'cover.jpg',quality=96,subsampling=0)
    sheet.paste(im.resize((640,360),Image.Resampling.LANCZOS),(640*(index%2),360*(index//2)))
sheet.save(p/'frames.jpg',quality=94,subsampling=0)
print('720 frames, 30 seconds, 5 moving shots, peak',np.max(abs(audio)))
