#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -std=c++17 -march=native -O3 -ffast-math ash.cpp -o ash
./ash | ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 1280x720 -framerate 24 -i - -vf 'scale=out_color_matrix=bt709,format=yuv420p' -color_primaries bt709 -color_trc bt709 -colorspace bt709 -threads 1 -c:v libx264 -crf 16 -maxrate 12M -bufsize 12M -preset veryfast -movflags +faststart silent.mp4
