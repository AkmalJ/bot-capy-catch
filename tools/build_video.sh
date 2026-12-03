#!/bin/sh
# Assemble the final CAPY CATCH clip:
#   scenes from render_video.py (52 s) + the official make.fun referral
#   end card (press pack, 16:9 mp4, sha256-checked against the manifest
#   before this runs) with referral code 51szqt4x typed into its field,
#   soundtrack muxed under everything and faded at the tail.
set -eu
cd "$(dirname "$0")/.."
WORK=../work
CARD=../assets/makefun-card-16x9.mp4
MONO=/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf

python3 tools/render_video.py

# The card is 1920x1080; the code field sits at x=432 y=694 in that frame
# (press manifest, 16:9 code box), so at 1280x720 it is x=288 y=462 and
# the 62 px code type scales to 41 px. It types in once the field rests.
ffmpeg -y -v error -i "$CARD" -vf "scale=1280:720,drawtext=fontfile=$MONO:\
text='51szqt4x':fontcolor=0x191419:fontsize=41:x=288:y=470:\
enable='gte(t,1.55)'" -r 30 -c:v libx264 -pix_fmt yuv420p -crf 19 -an \
  "$WORK/card-typed.mp4"

ffmpeg -y -v error -i "$WORK/clip-nocard.mp4" -i "$WORK/card-typed.mp4" \
  -i "$WORK/soundtrack.wav" -filter_complex \
  "[0:v][1:v]concat=n=2:v=1:a=0[v]" -map "[v]" -map 2:a \
  -c:v libx264 -pix_fmt yuv420p -crf 19 -c:a aac -b:a 160k -shortest \
  "$WORK/capy-catch-final.mp4"
echo "final clip: $WORK/capy-catch-final.mp4"
