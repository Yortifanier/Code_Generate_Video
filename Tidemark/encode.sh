#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -ffast-math -march=native grade.cpp -o render
./render | ffmpeg -y -v warning -threads 1 -f rawvideo -s:v 1280x720 -pixel_format rgb24 -framerate 24 -i - -filter_threads 1 -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -c:v libx264 -threads 1 -preset fast -crf 16 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags faststart -an picture.mp4
