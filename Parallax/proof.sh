#!/usr/bin/env bash
set -euo pipefail
g++ -std=c++17 -O3 -ffast-math -march=native parallax.cpp -o cache/render
time cache/render "$1" "$2" "$3" | ffmpeg -hide_banner -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1280x540 -framerate 24 -i - -filter_threads 1 -vf "scale=480:-2,tile=$4" -frames:v 1 -q:v 2 -y cache/sheet.jpg
