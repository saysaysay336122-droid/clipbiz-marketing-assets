#!/bin/bash
# 두 토막으로 나눠 그리고 소리를 붙인다
cd "$(dirname "$0")"; N=$(python3 -c "import film;print(int(round(film.E*30)))"); M=$((N*38/100))
python3 film.py run 0 $M tmp/a.mp4 & python3 film.py run $M $N tmp/b.mp4 & wait
python3 music.py; printf "file 'a.mp4'\nfile 'b.mp4'\n" > tmp/l.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i tmp/l.txt -i tmp/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart -map_metadata -1 ${1:-tmp/v1.mp4}
