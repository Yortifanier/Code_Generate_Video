#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [ "${1:-}" != "--mix" ]; then
  blender -b -t 1 --python-exit-code 1 -P dynasty.py
  bash pictures.sh
fi
python3 breath.py
ffmpeg -loglevel error -nostdin -y -i silent.mp4 -i breath.wav -map 0:v -map 1:a -c:v copy -filter:a volume=-2.5dB -c:a aac -b:a 192k -movflags +faststart -metadata title='三日连珠 · Meridian of Ash' film.mp4
