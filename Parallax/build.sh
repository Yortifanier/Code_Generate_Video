#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p cache
if [[ "${1:-}" != '--remix' ]]; then
    blender -b -t 1 --python-exit-code 1 -P forge.py
    python3 atlas.py
    g++ -std=c++17 -O3 -ffast-math -march=native parallax.cpp -o cache/render
    bash encode.sh 0 1056 cache/negative.mp4
fi
python3 music.py
ffmpeg -v error -y -i cache/negative.mp4 -i cache/parallax.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -movflags +faststart film.mp4
python3 check.py
