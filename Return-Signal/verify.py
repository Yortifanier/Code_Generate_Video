"""Validate the release timeline and re-export the contact sheet."""
import json,subprocess as sp
from pathlib import Path
from PIL import Image
r=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json','film.mp4']))
v,a=r['streams']
assert (v['width'],v['height'],v['codec_name'],v['r_frame_rate'],int(v['nb_frames']))==(1280,720,'h264','24/1',7488)
assert a['codec_name']=='aac' and a['channels']==2
assert all(abs(float(s['duration'])-312)<.01 for s in [v,a])
assert Path('sound/zh.srt').read_text().count('-->')==39
sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i','film.mp4','-f','null','-'],check=True)
def frame(t):
    data=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i','film.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    im=Image.frombytes('RGB',(1280,720),data)
    assert im.crop((0,72,1280,648)).convert('L').getextrema()[1]>92
    return im
frame(191.5).crop((0,72,1280,648)).save('cover.jpg',quality=95)
sheet=Image.new('RGB',(1440,1080))
for i,t in enumerate([10,32,61,85,120,141,160,182,210,236,264,274]):
    im=frame(t)
    if t in (10,32,160,182):assert im.crop((0,650,1280,715)).convert('L').getextrema()[1]>135
    sheet.paste(im.resize((480,270),Image.Resampling.LANCZOS),(480*(i%3),270*(i//3)))
sheet.save('frames.jpg',quality=95)
print('7488 frames · 312 seconds · 39 subtitle cues')
