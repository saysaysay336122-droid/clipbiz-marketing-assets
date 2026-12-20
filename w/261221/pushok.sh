for f in small/*.ok; do b=$(basename $f .ok); git add pub/$b pub/${b%.mp4}_cover.jpg; done; git add *.py *.json *.sh 2>/dev/null
git -c user.name=clipbiz -c user.email=clipbiz@naver.com commit -qm "${1:-열두 띠 생활 관찰 편}" ; git push -q origin HEAD:main; git log --oneline | head -1; ls small | sed 's/.mp4.ok//' | tail -n +36 | tr '\n' ' '
