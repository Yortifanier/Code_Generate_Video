"""Run full decode, validate both tracks and extract stills from the final encode."""
import json
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
path = root / 'film.mp4'
info = json.loads(subprocess.check_output([
    'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)
]))
streams = {s['codec_type']: s for s in info['streams']}
v, a = streams['video'], streams['audio']
assert (v['width'], v['height'], v['r_frame_rate']) == (1280, 720, '24/1')
assert v['codec_name'] == 'h264' and a['codec_name'] == 'aac'
assert (int(a['sample_rate']), a['channels']) == (48000, 2)
assert all(abs(float(s['duration']) - 32) < 1/24 for s in (v, a))
args = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-i', str(path)]
audio = np.frombuffer(subprocess.check_output(
    args + ['-map', '0:a', '-f', 'f32le', '-']), '<f4').reshape(-1,2)
assert len(audio) >= 32*48000
assert .1 < np.abs(audio).max() < 1
assert np.abs(audio[:,0]-audio[:,1]).mean() > 1.e-3
print('Stereo peak %.2f dBFS' % (20*np.log10(np.abs(audio).max())))
selected = [25,145,266,391,521,549,608,660]
sheet = Image.new('RGB', (1286, 4*294 + 3*6), (17,12,10))
with subprocess.Popen(args + ['-map', '0:v', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                      stdout=subprocess.PIPE) as reader:
    for f in range(768):
        raw = reader.stdout.read(1280*720*3)
        if len(raw) != 1280*720*3:
            raise ValueError(f'Frame {f} missing')
        if f in selected:
            im = Image.frombytes('RGB', (1280,720),raw).crop((0,66,1280,654))
            assert np.asarray(im).std() > 12
            if f == 608:
                im.save(root / 'cover.jpg',quality=95,subsampling=0)
            i = selected.index(f)
            sheet.paste(im.resize((640,294),Image.Resampling.LANCZOS),
                        ((i%2)*646,(i//2)*300))
    assert not reader.stdout.read(1)
    assert reader.wait() == 0
sheet.save(root / 'frames.jpg',quality=94,subsampling=0)
print('768 frames, 1280x720, 24 fps, 32 seconds')
