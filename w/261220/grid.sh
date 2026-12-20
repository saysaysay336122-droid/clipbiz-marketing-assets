#!/bin/bash
# 확인용 화면 모음: grid.sh 영상 초간격 출력
ffmpeg -v error -y -i "$1" -vf "fps=1/$2,scale=216:-1,tile=${4:-10}x${5:-3}" -frames:v 1 "$3"
