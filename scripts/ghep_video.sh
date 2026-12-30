#!/bin/bash
# Ghep khung hinh + tieng thanh MP4. Chay tu thu muc du an: bash scripts/ghep_video.sh
# Giu -ac 2: ffmpeg 9.1 bi treo khi nen tieng 1 kenh o 192k voi file tieng nay.
timeout 60 ffmpeg -nostdin -v error -y -framerate 24 -i test_render/frames/%04d.png -i test_render/tieng_nay.wav \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:v libx264 -crf 16 -preset slow -ac 2 -c:a aac -b:a 192k -movflags +faststart video_thu_nghiem.mp4
