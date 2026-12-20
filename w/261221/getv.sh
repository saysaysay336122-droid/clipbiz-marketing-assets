U=https://cdn.aistudio.dropshot.io/public/jobs/prod
while read n j; do [ -s voice/$n.mp3 ] && continue; for k in 1 2 3 4 5 6; do curl -s -o voice/$n.mp3 $U/$j/output/output_0.mp3; file voice/$n.mp3 | grep -q "Audio\|MPEG" && break; rm -f voice/$n.mp3; sleep 5; done; done < ${1:-jobs_hcs.txt}
