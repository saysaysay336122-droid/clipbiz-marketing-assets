# 표 영상은 화면이 거의 멈춰 있어 용량을 줄여 저장소에 올린다(화질 crf 20)
for f in pub/N*.mp4 pub/W*_ig.mp4; do b=$(basename $f); [ -f small/$b.ok ] && continue; i=${b%.mp4}; i=${i%_ig}; grep -q "OK $i" tmp/h?.log tmp/wf.log tmp/hcs.log 2>/dev/null || continue
ffmpeg -v error -y -i $f -map_metadata -1 -c:v libx264 -preset fast -crf 20 -maxrate 7M -bufsize 12M -pix_fmt yuv420p -c:a copy -movflags +faststart small/$b && mv small/$b $f && touch small/$b.ok; done
