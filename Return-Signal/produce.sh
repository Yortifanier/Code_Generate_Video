#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ "${REFRESH:-0}" = 1 ] || [ ! -f cache/craft ]; then
  python3 surfaces.py
  python3 space.py
  python3 -c "from surfaces import *;save('craft',Image.open('ship/ship.png'))"
fi
g++ -std=c++17 -march=native -O3 lens.cpp -o lens
segment(){
 local id="$1"
 ./lens "$2" "$3" | ffmpeg -loglevel error -nostdin -y -f rawvideo -s 1280x720 -pix_fmt rgb24 -r 24 -i - -filter_threads 1 -vf "setpts=PTS+$2/(24*TB),ass=sound/captions.ass,setpts=PTS-STARTPTS,format=yuv420p" -threads 2 -preset veryfast -crf 17 -c:v libx264 -g 96 cache/part"$id".mp4
}
segment 1 0 2496 &
a=$!
segment 2 2496 4752 &
b=$!
segment 3 4752 7488 &
c=$!
wait "$a"; wait "$b"; wait "$c"
printf "file 'part%d.mp4'\n" 1 2 3 >cache/reel.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i cache/reel.txt -i sound/mix.m4a -c copy -movflags +faststart cache/master.mp4
# Keep the single-file distribution below GitHub's regular file limit.
if [ "$(stat -c %s cache/master.mp4)" -gt 100000000 ]; then
 ffmpeg -loglevel error -y -i cache/master.mp4 -vf "setpts=N/(24*TB)" -r 24 -preset fast -c:v libx264 -b:v 2140k -maxrate 2290k -bufsize 4500k -c:a copy -movflags faststart film.mp4
else
 cp cache/master.mp4 film.mp4
fi
