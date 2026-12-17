"""Check the two tracks and require distinct, illuminated frames in all four takes."""
import json
from subprocess import check_output
import numpy as np
probe = json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json','film.mp4']))
tracks = {s['codec_type']:s for s in probe['streams']}
v,a = tracks['video'], tracks['audio']
assert (v['width'],v['height'],v['avg_frame_rate'],v['codec_name'])==(1280,720,'24/1','h264')
assert v['nb_frames']=='576' and abs(float(v['duration'])-24)<0.01
assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-24)<0.01
video=check_output(['ffmpeg','-xerror','-v','error','-threads','1','-i','film.mp4','-filter_threads','1','-vf','fps=2,scale=128:72','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(video,np.uint8).reshape((48,72,128))[:,9:-9].astype(np.float32)
for lo,hi in [(1,14),(14,25),(25,42),(42,47)]:
    shot=frames[lo:hi]
    assert np.min(shot.std(axis=(1,2)))>9, (lo,hi)
    assert abs(shot[1:]-shot[:-1]).mean()>1, (lo,hi)
audio=check_output(['ffmpeg','-xerror','-v','error','-threads','1','-i','film.mp4','-vn','-f','f32le','-'])
samples=np.frombuffer(audio,np.float32)[:24*48000*2].reshape((24,48000,2))
assert (np.std(samples,axis=1)>.003).all() and np.max(abs(samples))<1
print('Passed full decode: 576 frames, 4 moving shots, 24 s stereo. Peak',np.max(abs(samples)))
