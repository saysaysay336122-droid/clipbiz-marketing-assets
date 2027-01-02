# 소식 편 만드는 법

클립비즈 인스타(clipbiz2026), 페이스북, 유튜브, 스레드, 틱톡에 매일 세 번 나가는 소식 편이다. 소재, 사실 확인, 글, 예약 규칙은 프로젝트 문서 claude/규칙_점심얘깃거리.md에 있고 그 문서가 먼저다.

- 먼저 learn.md(배운 것)를 읽는다. 올리기 전에는 qa.py(기계 검사)와 REVIEW.md(따로 보는 검수자)를 모두 거친다. 기준 편은 base 폴더의 두 장이다. 그보다 밀리면 내지 않는다.
- 목소리 편: 아침 a 07:40, 낮 b 11:20, 저녁 c 19:40. news.py, data/nYYMMDDa.json. 본보기는 둘이다. 소식 셋(kind "셋")은 data/n270103a.json, 한 이야기(kind "하나")는 data/r001.json.
- 예비 편: data/r001.json처럼 번호가 r로 시작한다. 날짜를 타지 않는 이야기로 만들고 day에는 '2027년 1월'처럼 달만 적는다. until에 쓸 수 있는 마지막 날을 적는다. 늘 하나를 다음 저녁 19:45에 걸어 두고, 새 저녁 편이 예약되면 하루 뒤로 민다. 작업이 멈춘 날에는 이것이 저절로 나간다.
- 표 편: 목소리를 만들지 못한 날 대신 낸다. lunch.py, data/YYMMDD.json(본보기 data/270104.json).
- three.py와 data/t2701*.json은 2027-01-02 저녁에 접은 옛 꼴이다. 쓰지 않는다. news.py가 three.py의 소리 다듬기를 빌려 쓰므로 지우지는 않는다.

## 목소리 편

1. data/번호.json: corner(AI, 유행, 제도, 사업), tag, day, items 셋(head 두 줄, mark, say 두 문장, cap, panel, bg, src), end(say 두 문장. 둘째는 늘 '구독, 팔로우하시면, 매일 새 소식을 보실 수 있습니다.'), ig, fb, fbc, fbtitle, threads, tt(틱톡 글), ttitle(틱톡 제목), yt, alt, sources, facts. facts는 [적은 수나 이름, 근거 한 줄, 주소] 줄이고 화면과 글에 나온 수는 모두 여기에 있어야 한다. 표 줄의 첫 칸을 비우면 순위 번호 없이 나온다.
2. 목소리 n은 voice/ref_n2.wav를 기준으로 읽는다(2027-01-02 밤부터). 대목마다 높이가 반음 세 개 반 넘게 다르면 저절로 버리고 다시 읽는다. python3 news.py check, voice(뒤에서 15분 안팎), still, build 차례. voice가 끝나면 voice/take/번호_n/timing.json이 생긴다. 낱말 하나만 고칠 때는 그 대목의 wav만 지우고 다시 돌린다.
3. 배경은 bg.json 창고에서 고르고 번호로 받는다. bg 폴더는 올리지 않는다. 배경 자리에 [번호, 확대, 가로 중심, 세로 중심]을 쓰면 잘라 낼 수 있다.
4. 필요한 것: pip install qwen-tts faster-whisper praat-parselmouth pyloudnorm soundfile opencv-python-headless scipy pillow --break-system-packages, ffmpeg. 목소리를 만드는 동안 메모리를 6GB까지 쓴다. 다른 무거운 일과 함께 돌리면 느려지거나 죽는다. MALLOC_ARENA_MAX=1 을 붙인다.
5. 모델은 voice.py가 허깅페이스에서 파일을 하나씩 받는다(합쳐 2분 안팎). 429가 나오면 스스로 쉬었다 다시 받는다.
6. 소리: cue_a, cue_b, cue_end(기타 두세 음), stac(짧게 끊은 기타 여덟 음). 모두 실제로 녹음한 기타(FreePats, CC0).
7. build가 끝나면 python3 qa.py data/번호.json 으로 걸러 낸다(크기, 길이, 음량, 받아쓰기, 글자 겹침, 수의 근거, 첫 문장 겹침, 14일 안 되풀이, 기준 편에서 잰 장면 바뀜, 움직임, 밝기, 말 빠르기, 화질, 표 개수). '통과'가 나오고 qa/번호.jpg를 눈으로 본 뒤에 커밋하고, 커밋 번호를 붙여 한 번 더 돌린다. 걸린 채로 예약하지 않는다.
8. 예약 글: python3 post.py 번호 커밋번호 틱톡. 묶음 다섯(인스타, 페이스북, 스레드, 유튜브, 틱톡)이 나온다. 예비 편은 끝에 날짜(YYMMDD)를 붙인다.

## 표 편

1. data/YYMMDD.json 하나를 쓴다(data/270104.json이 본보기). corner는 생활, 회사, AI, 유행, 먹거리, 사업 가운데 하나. 코너마다 바탕색이 정해져 있다.
2. 사진은 Pexels에서 고른다. Apify memo23/pexels-scraper에 영어 검색어 서너 개(mediaType photos, compact true, minWidth 1600, 한 검색어에 8장)를 넣으면 한 번에 0.02달러쯤이다. https://images.pexels.com/photos/번호/pexels-photo-번호.jpeg?auto=compress&cs=tinysrgb&w=1900 을 ph/번호.jpg로 받는다. 로고, 글자, 캐릭터 인형, 유명인이 보이는 사진은 쓰지 않는다.
3. python3 lunch.py still data/번호.json 으로 out.jpg를 눈으로 본다. 그다음 build. 검사를 통과하지 못하면 만들어지지 않는다.
4. 필요한 것: pip install soundfile opencv-python-headless pillow numpy --break-system-packages, ffmpeg.
5. 줄은 4~6개. kind를 quiz로 두면 뜻이 한 줄씩 나타난다(몇 개나 아세요 꼴).
6. 같은 이름으로 영상을 다시 만들면 raw 주소의 main은 몇 분 동안 옛 파일을 줄 수 있다. 그때는 main 자리에 커밋 번호를 넣은 주소로 예약한다.
7. 소재, 사실 확인, 글, 예약 규칙은 프로젝트 문서 claude/규칙_점심얘깃거리.md에 있다.

사진 번호: 270104 6804191, 270105 7680748, 270106 1028444, 270107 8571946, 270108 7474247, 270111 35977195. 글꼴 Pretendard(OFL). 소리는 직접 적은 곡을 실제로 녹음한 기타 음원(FreePats, CC0)으로 낸 것이다(tone.py). 평소에는 tone.flac을 그대로 쓴다.

## 돈 소식(내 돈에 생긴 일)
번호 mYYMMDD(비축은 m001부터), corner '돈', who 'e'(경제 기자 목소리, 빨리 감지 않음. 1초 6자 안팎). 본보기는 data/m001.json(소식)과 data/m003.json(근거 연재). 화면은 won.py가 그린다: 남색으로 누른 촬영 배경, 명조 제목, 종이 표. 표 꼴은 bars, rows, line, big 넷이고 쓰는 법은 won.py 맨 위에 있다. line에 쓸 실제 값은 python3 series.py 이름 으로 FRED에서 받는다. 끝 대목 bg는 [0]으로 두면 계정 대문과 같은 그림이 나온다. 대목에 lum을 주면 배경이 밝아진다. 가운데 있는 사람은 [번호, 1.5, .34, .34]처럼 당겨 표 아래 오른쪽에 오게 한다.
계정 그림은 brand_money/make.py. 메트리쿨 브랜드 9550957. 클립비즈 계정(7638337)에 올리지 않는다. 규칙은 프로젝트 문서 claude/규칙_내돈에생긴일.md.
