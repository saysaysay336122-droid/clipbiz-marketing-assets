#!/bin/bash
# 틱톡 오른쪽 단추(화면 오른쪽 12%)에 표의 마지막 숫자가 가리지 않게,
# 1080x1920 영상을 950px로 줄여 왼쪽에 붙이고 빈 곳은 같은 영상을 흐리게 깐다.
# 사용: tools/tiktok_narrow.sh 입력.mp4 출력.mp4
set -e
M=$(mktemp -u).png
ffmpeg -v error -y -f lavfi -i "color=black:s=950x1689,format=gray,geq=lum='255*min(1,min(min((W-1-X)/34,X/18),min((H-1-Y)/120,Y/110)))'" -frames:v 1 "$M"
ffmpeg -v error -y -i "$1" -loop 1 -i "$M" -filter_complex "[0:v]split[a][b];[a]scale=270:480,gblur=sigma=11,scale=1080:1920,colorchannelmixer=rr=0.55:gg=0.55:bb=0.55[bg];[b]scale=950:1689[s];[1:v]format=gray[m];[s][m]alphamerge[fg];[bg][fg]overlay=16:70:shortest=1,format=yuv420p[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 18 -preset veryfast -r 30 -c:a copy -movflags +faststart "$2"
rm -f "$M"
