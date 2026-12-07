"""생년 직언 04 말띠, 05 소띠, 06 원숭이띠 설계서와 드롭샷 명령 만들기(다섯 컷)."""
import json, copy
base = json.load(open('../261204/jik01_goat_spec.json', encoding='utf-8'))
A = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/4371905afd02445d9409dff7ec1b4cb1/jik01_goat_A_crop.jpg"
B = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/e7dcede9f7fb4acc823c1e88f986576a/jik01_goat_B_crop.jpg"
C = "https://cdn.aistudio.dropshot.io/public/jobs/prod/mcp_e8d97cce5d5d43f2b3e5db59bce311dd/output/output_0.png"
R3 = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/9d7e3b4b5b804c239b3f9969f13ee0d1/jik02_rabbit_R3_crop.jpg"
H2 = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/bda2315acf734c4bb480b2f272631c9d/jik04_horse_H2_crop.jpg"
M2 = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/d3b2d06c92a04c8db8d9c5a503faeb36/jik06_monkey_M2.jpg"
P1 = "https://cdn.aistudio.dropshot.io/public/jobs/prod/mcp_72f8a35272764c6699f4c7fd31044464/output/output_0.png"
LOC = {A: "/home/claude/jik01/stills/A_crop.jpg", B: "/home/claude/jik01/stills/B_crop.jpg", C: "/home/claude/jik01/stills/C.png",
       R3: "/home/claude/jik02/stills/R3_crop.jpg", P1: "/home/claude/jik03/stills/P1.png", H2: "/home/claude/jik04/stills/jik04_horse_H2_crop.jpg", M2: "/home/claude/jik06/stills/jik06_monkey_M2.jpg"}
STILL = {A: "카운터 뒤 정면 가슴 위 클로즈업, 두 손은 화면 아래 밖.", B: "카운터에 오른손을 짚고 몸을 카메라 쪽으로 조금 기울인 허리 위 미디엄 클로즈업.",
         C: "오른손 엄지와 검지로 가운데 네모 구멍이 뚫린 놋쇠 엽전 하나를 얼굴 옆에 든 가슴 위 클로즈업.",
         R3: "오른손에 표지가 무지인 갈색 가죽 메모장을 덮은 채 가슴 높이로 든 가슴 위 샷.",
         P1: "오른손 손가락 사이에 무늬 없는 무광 검정 카드 한 장을 끼워 든 가슴 위 샷.",
         H2: "두 손으로 흰 머그잔과 종이컵이 위태롭게 높이 쌓인 나무 쟁반을 가슴 높이로 든 허리 위 미디엄 샷.",
         M2: "오른손으로 무늬 없는 빈 흰 머그잔을 거꾸로 들어 얼굴 옆에 보이는 가슴 위 클로즈업."}

def ep(code, title, work, end_line, shots):
    sp = {k: copy.deepcopy(base[k]) for k in ('characters', 'sets', 'style')}
    sp.update(title=title, reserve_ratio=0.25, work=work, end={"line": end_line, "sub": "내 생일로 보는 2027, 요약은 무료예요"})
    t = 0.0
    out = []
    for i, s in enumerate(shots, 1):
        sid = f"S{i}"
        g = s['gen']
        d = dict(id=sid, t=[round(t, 2), round(t + g, 2)], kind="video", gen_sec=g, use=[0.0, g], set="cafe", chars=["hong"],
                 speaker="hong", line=s['line'], cue=s.get('cue', 0.3), audio=True, framing=STILL[s['still']],
                 camera=s.get('camera', '고정.'), still=STILL[s['still']], action=s['action'], caption=s['cap'],
                 sfx=[[round(t + (e[0] - s['sfx'][0][0]), 2), e[1], e[2]] for e in s.get('sfx', [])] if s.get('sfx') else [], src_still=LOC[s['still']], still_url=s['still'])
        for k in ('head', 'basis', 'head_y', 'low_y'):
            if k in s:
                d[k] = s[k]
        out.append(d)
        t += g
    out.append(dict(id=f"S{len(shots)+1}", t=[round(t, 2), round(t + 3, 2)], kind="comp", caption="hongchaksa.kr/2027",
                    sfx=[[round(t, 2), "logo", 0.9]], bg=LOC[C]))
    sp['shots'] = out
    sp['target_sec'] = round(t + 3, 2)
    json.dump(sp, open(f'{code}_spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cmds = {}
    for d in out:
        if d['kind'] != 'video':
            continue
        pr = (f"시작 사진에서 이어지는 한 컷, 장면 전환 없음. 카메라: {d['camera']} 동작: {d['action']} "
              f"대사: 홍책사만 30대 후반 남성의 낮고 차분한 바리톤, 느리고 여유 있는 목소리로 {d['cue']}초쯤 한 번 말한다. "
              f"\"{d['line']}\" 다른 인물은 말하지 않는다. 말 뒤에는 숨소리와 작은 현장음만. "
              f"시작 사진과 같은 얼굴, 머리, 옷, 소품, 빛을 끝까지 유지. {sp['style']['video']} 넣지 말 것: {sp['style']['negative']}.")
        cmds[d['id']] = dict(model="bytedance/seedance-2.0", options=dict(prompt=pr, start_frame=d['still_url'], duration=d['gen_sec'],
                             resolution="720p", aspect_ratio="9:16", generate_audio=True))
    json.dump(cmds, open(f'{code}_cmds.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return sp


PUSH = "0.5초부터 얼굴 쪽으로 천천히 다가간다."
SLOW = "고정, 아주 천천히 앞으로."
ep('jik04_horse', '홍책사 직언 04 말띠(66 78 90년생)', '/home/claude/jik04', '짐 하나는 나눠 들기', [
    dict(gen=5, still=A, line="말띠분들, 올해 유독 기운 빠졌죠?", action="0~0.3초 걱정스럽게 눈썹을 살짝 모으고 바로 말한다, 말 끝에 안다는 듯 고개를 천천히 끄덕인다.",
         camera=SLOW, cap="66, 78, 90년생 말띠\n2026년, 유독 지쳤죠?", head=True, sfx=[[0.0, "pop", 0.8]]),
    dict(gen=5, still=H2, line="책임에, 일복에, 혼자 다 짊어졌죠.", action="쌓인 잔이 흔들려 쟁반을 조심조심 바로잡으며 난감하게 웃으며 말한다. 잔은 떨어지지 않는다.", cap="책임에, 일복에\n혼자 다 짊어졌죠", sfx=[[5.0, "tick", 0.6]]),
    dict(gen=5, still=B, line="근데 내년엔 말띠랑 손잡는 글자가 와요.", cue=0.5, camera=PUSH, action="0~0.45초 말없이 잠깐 멈췄다가 눈을 반짝이며 또박또박 말한다.",
         cap="2027 정미년 미(未)\n말띠 오(午)와 손잡는 오미합", head=True, head_y=120, sfx=[[10.0, "scratch", 0.9]]),
    dict(gen=5, still=C, line="한 수 드릴게요. 입춘부터 짐 하나는 나눠요.", camera=SLOW, action="엽전을 든 채 말하고, 마지막 말에서 엽전을 카메라 쪽으로 살짝 내민다.",
         cap="2월 4일 입춘부터\n짐 하나는 나눠 들기", low_y=1560, sfx=[[15.0, "chime", 0.7], [19.5, "coin", 0.8]]),
    dict(gen=5, still=A, line="올해 제일 애쓴 말띠한테 보내 주세요.", action="따뜻하게 웃으며 말하고, 말 끝에 고개를 살짝 숙여 인사하듯 끄덕인다.", cap="올해 제일 애쓴\n말띠한테 보내 주세요"),
])
ep('jik05_ox', '홍책사 직언 05 소띠(61 73 85년생)', '/home/claude/jik05', '바꿀 것 딱 하나', [
    dict(gen=5, still=A, line="소띠분들, 내년은 버티는 해가 아니에요.", action="0~0.3초 눈을 마주치고 바로 단호하지만 부드럽게 말한다, 말 끝에 고개를 한 번 가로젓는다.",
         camera=SLOW, cap="61, 73, 85년생 소띠\n2027년은 버티는 해가 아니에요", head=True, sfx=[[0.0, "pop", 0.8]]),
    dict(gen=5, still=B, line="옮기자니 겁나고, 있자니 답답하죠?", action="작게 한숨을 쉬며 고개를 천천히 젓고, 공감하듯 쓴웃음을 지으며 말한다.", cap="옮기자니 겁나고\n있자니 답답하고", sfx=[[5.0, "tick", 0.6]]),
    dict(gen=5, still=B, line="근데 내년엔 판을 바꾸는 글자가 와요.", cue=0.5, camera=PUSH, action="0~0.45초 말없이 잠깐 멈췄다가 눈을 반짝이며 또박또박 말한다.",
         cap="2027 정미년 미(未)\n소띠 축(丑)과 축미충, 판갈이 해", head=True, head_y=120, sfx=[[10.0, "scratch", 0.9]]),
    dict(gen=5, still=C, line="한 수 드릴게요. 바꿀 건 딱 하나만 정해요.", camera=SLOW, action="엽전을 든 채 말하고, '하나만'에서 엽전을 카메라 쪽으로 살짝 내민다.",
         cap="2월 4일 입춘 전에\n바꿀 것 딱 하나 정하기", low_y=1560, sfx=[[15.0, "chime", 0.7], [19.5, "coin", 0.8]]),
    dict(gen=5, still=A, line="몇 년째 묵묵히 버틴 소띠한테 보내 주세요.", action="따뜻하게 웃으며 말하고, 말 끝에 고개를 천천히 끄덕인다.", cap="몇 년째 묵묵히 버틴\n소띠한테 보내 주세요"),
])
ep('jik06_monkey', '홍책사 직언 06 원숭이띠(68 80 92년생)', '/home/claude/jik06', '내 몫 먼저 챙기기', [
    dict(gen=5, still=A, line="원숭이띠분들, 그동안 남 좋은 일만 했죠?", action="0~0.3초 장난스럽게 눈을 가늘게 뜨고 바로 말한다, 말 끝에 입꼬리를 올린다.",
         camera=SLOW, cap="68, 80, 92년생 원숭이띠\n남 좋은 일만 했죠?", head=True, sfx=[[0.0, "pop", 0.8]]),
    dict(gen=5, still=M2, line="다 챙겨 주고, 내 몫은 빈손이고요.", action="거꾸로 든 빈 잔을 가볍게 한 번 흔들어 보이고 어깨를 으쓱하며 쓴웃음으로 말한다.", cap="다 챙겨 주고\n내 몫은 빈손", sfx=[[5.0, "tick", 0.6]]),
    dict(gen=5, still=B, line="근데 내년 글자가 원숭이띠를 다듬어 줘요.", cue=0.5, camera=PUSH, action="0~0.45초 말없이 잠깐 멈췄다가 눈을 반짝이며 또박또박 말한다.",
         cap="2027 정미년 미(未)는 흙\n원숭이띠 쇠를 다듬는 토생금", head=True, head_y=120, sfx=[[10.0, "scratch", 0.9]]),
    dict(gen=5, still=C, line="한 수 드릴게요. 내 몫은 내년엔 챙겨요.", camera=SLOW, action="엽전을 든 채 말하고, 마지막 말에서 엽전을 자기 가슴 쪽으로 살짝 당긴다.",
         cap="2월 4일 입춘부터\n내 몫 먼저 챙기기", low_y=1560, sfx=[[15.0, "chime", 0.7], [19.5, "coin", 0.8]]),
    dict(gen=5, still=A, line="늘 남부터 챙긴 원숭이띠한테 보내 주세요.", action="따뜻하게 웃으며 말하고, 말 끝에 고개를 천천히 끄덕인다.", cap="늘 남부터 챙긴\n원숭이띠한테 보내 주세요"),
])
