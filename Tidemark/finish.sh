#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ffmpeg -y -v warning -threads 1 -i picture.mp4 -i score.wav -map 0:v -map 1:a -c:v copy -filter_threads 1 -af volume=-5.4dB -c:a aac -b:a 192k -ar 48000 -metadata title='潮痕 · TIDEMARK' -movflags +faststart film.mp4
ffmpeg -v error -y -threads 1 -ss 1.25 -i film.mp4 -filter_threads 1 -frames:v 1 -pix_fmt yuvj444p -q:v 2 -update 1 cover.jpg
ffmpeg -v error -y -threads 1 -i film.mp4 -filter_threads 1 -vf "select='eq(n,75)+eq(n,253)+eq(n,315)+eq(n,361)+eq(n,424)+eq(n,533)',crop=1280:584,scale=800:365,tile=2x3:padding=6:color=black" -frames:v 1 -pix_fmt yuvj444p -q:v 2 -update 1 frames.jpg
python3 verify.py
