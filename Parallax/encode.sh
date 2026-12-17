#!/usr/bin/env bash
# Usage: bash encode.sh <start> <end> <mp4>
set -euo pipefail
cache/render "$1" "$2" | ffmpeg -hide_banner -loglevel error -f rawvideo -video_size 1280x540 -pixel_format rgb24 -framerate 24 -i - \
  -filter_threads 1 -vf 'pad=1280:720:0:90:black,scale=out_color_matrix=bt709,format=yuv420p' -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -an -c:v libx264 -threads 1 -preset veryfast -crf 18 -maxrate 9900k -bufsize 8400k -movflags +faststart -y "$3"
