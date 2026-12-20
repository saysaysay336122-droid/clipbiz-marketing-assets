# 사용: bash mkscene.sh 원본이름 시작초 길이 새이름   (플로우 영상 양옆 검은 줄 3px을 잘라 1080x1920으로)
cd "$(dirname "$0")"; ffmpeg -v error -y -ss $2 -t $3 -i src/$1.mp4 -vf "crop=704:1252:8:14,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,fps=30" -an -c:v libx264 -preset veryfast -crf 17 /home/claude/v2/stock/pexels_$4.mp4
