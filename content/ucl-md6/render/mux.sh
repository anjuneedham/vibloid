#!/usr/bin/env bash
# Join voiceover blocks 01..10 (any of wav/mp3/m4a) and mux onto the render.
# Usage: ./mux.sh vo_dir video.mp4 out.mp4
set -euo pipefail
dir=$1; vid=$2; out=$3
list=$(mktemp); for f in "$dir"/[0-9][0-9].*; do echo "file '$(realpath "$f")'" >> "$list"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$list" -c:a pcm_s16le vo_full.wav
ffmpeg -y -loglevel error -i "$vid" -i vo_full.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$out"
echo "wrote $out"
