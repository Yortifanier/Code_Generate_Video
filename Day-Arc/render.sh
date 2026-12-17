#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
export XDG_CACHE_HOME="$PWD/build"
if [[ "${1:-}" != --reuse ]]; then
  blender -b -t 2 --python-exit-code 1 -P meridian.py
  python3 atmosphere.py
  python3 score.py
fi
python3 view.py | ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -i build/score.m4a -map 0:v -map 1:a -filter_threads 1 -vf 'vflip,scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -threads 2 -preset fast -crf 15 -maxrate 14000k -bufsize 23000k -c:a copy -movflags faststart -metadata title='子午线 03 · DAY ARC' film.mp4
