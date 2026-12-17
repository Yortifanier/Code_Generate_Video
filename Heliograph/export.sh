#!/bin/bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p build
if [ "${1:-}" != --reuse ]; then
  python3 maps.py
  blender -b -t 1 --python-exit-code 1 -P scene.py
fi
g++ -std=c++17 -O3 -march=native prism.cpp -o build/prism
build/prism | ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -video_size 1280x720 -framerate 24 -i - -an -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 1 -preset veryfast -crf 15 -maxrate 11900k -bufsize 12M -movflags +faststart build/vision.mp4
python3 score.py
ffmpeg -loglevel error -y -i build/vision.mp4 -i build/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -movflags +faststart -metadata title="折日 ｜ Heliograph" film.mp4
