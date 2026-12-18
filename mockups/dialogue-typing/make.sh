#!/bin/bash
# Frames (node shot.js FRAMES) -> one GIF per wobble style, plus an MP4 with the blips for sound.
set -e; D=$(cd "$(dirname "$0")" && pwd); F=${1:-$D/frames}
for m in hop shake both; do
 ffmpeg -y -loglevel error -framerate 30 -i "$F/$m/%04d.png" -vf "fps=30,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none" "$D/typing-$m.gif"
 ffmpeg -y -loglevel error -framerate 30 -i "$F/$m/%04d.png" -i "$D/track.wav" -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -shortest "$D/typing-$m-sound.mp4"
done
