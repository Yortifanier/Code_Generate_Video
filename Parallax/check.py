"""Decode both tracks; extract actual frames from the delivered MP4."""
import json, subprocess
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
def run(*cmd):
    return subprocess.check_output(cmd,cwd=root)
report=json.loads(run('ffprobe','-v','error','-show_streams','-print_format','json','film.mp4'))
v,a=report['streams']
assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==('h264',1280,720,'24/1',1056)
assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
assert all(abs(float(stream['duration'])-44)<.01 for stream in (v,a))
run('ffmpeg','-v','error','-xerror','-i','film.mp4','-f','null','-')
def frame(t):
    pix=run('ffmpeg','-v','error','-ss',str(t),'-i','film.mp4','-frames:v','1','-vf','crop=1280:540','-pix_fmt','rgb24','-f','rawvideo','-')
    im=Image.frombytes('RGB',(1280,540),pix)
    assert im.convert('L').getextrema()[1]>112
    return im
frame(36.25).save(root/'cover.jpg',quality=95,subsampling=0)
sheet=Image.new('RGB',(2*640,5*270))
for n,t in enumerate([1.5,7.8,12.4,18.7,23.8,26.9,30.2,33.2,37.75,40.1]):
    sheet.paste(frame(t).resize((640,270),Image.Resampling.LANCZOS),(640*(n%2),270*(n//2)))
sheet.save(root/'frames.jpg',quality=92)
print('Verified 1056 frames at 24 fps, 44 s stereo AAC. Wrote cover.jpg and frames.jpg.')
