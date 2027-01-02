# 점심 얘깃거리 만드는 법

클립비즈 인스타(clipbiz2026)와 페이스북에 평일 11:20, 스레드에 11:50에 나가는 한 장짜리 10초 릴스다. 읽는 사람은 회사에 다니는 30~50대, 쓰임은 '오늘 점심에 꺼낼 얘기 하나'.

1. data/YYMMDD.json 하나를 쓴다(data/270104.json이 본보기). corner는 생활, 회사, AI, 유행, 먹거리, 사업 가운데 하나. 코너마다 바탕색이 정해져 있다.
2. 사진은 Pexels에서 고른다. Apify memo23/pexels-scraper에 영어 검색어 서너 개(mediaType photos, compact true, minWidth 1600, 한 검색어에 8장)를 넣으면 한 번에 0.02달러쯤이다. https://images.pexels.com/photos/번호/pexels-photo-번호.jpeg?auto=compress&cs=tinysrgb&w=1900 을 ph/번호.jpg로 받는다. 로고, 글자, 캐릭터 인형, 유명인이 보이는 사진은 쓰지 않는다.
3. python3 lunch.py still data/번호.json 으로 out.jpg를 눈으로 본다. 그다음 build. 검사를 통과하지 못하면 만들어지지 않는다.
4. 필요한 것: pip install soundfile opencv-python-headless pillow numpy --break-system-packages, ffmpeg.
5. 줄은 4~6개. kind를 quiz로 두면 뜻이 한 줄씩 나타난다(몇 개나 아세요 꼴).
6. 같은 이름으로 영상을 다시 만들면 raw 주소의 main은 몇 분 동안 옛 파일을 줄 수 있다. 그때는 main 자리에 커밋 번호를 넣은 주소로 예약한다.
7. 소재, 사실 확인, 글, 예약 규칙은 프로젝트 문서 claude/규칙_점심얘깃거리.md에 있다.

사진 번호: 270104 6804191, 270105 7680748, 270106 1028444, 270107 8571946, 270108 7474247, 270111 35977195. 글꼴 Pretendard(OFL). 소리는 직접 적은 곡을 실제로 녹음한 기타 음원(FreePats, CC0)으로 낸 것이다(tone.py). 평소에는 tone.flac을 그대로 쓴다.
