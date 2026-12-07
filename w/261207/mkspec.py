"""생년 직언 02 토끼띠, 03 돼지띠 설계서와 드롭샷 명령 만들기."""
import json, copy
base = json.load(open('../261204/jik01_goat_spec.json', encoding='utf-8'))
A = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/4371905afd02445d9409dff7ec1b4cb1/jik01_goat_A_crop.jpg"
B = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/e7dcede9f7fb4acc823c1e88f986576a/jik01_goat_B_crop.jpg"
C = "https://cdn.aistudio.dropshot.io/public/jobs/prod/mcp_e8d97cce5d5d43f2b3e5db59bce311dd/output/output_0.png"
R3 = "https://cdn.aistudio.dropshot.io/public/mcp-uploads/prod/3EJI06MN/9d7e3b4b5b804c239b3f9969f13ee0d1/jik02_rabbit_R3_crop.jpg"
P1 = "https://cdn.aistudio.dropshot.io/public/jobs/prod/mcp_72f8a35272764c6699f4c7fd31044464/output/output_0.png"
LOC = {A: "/home/claude/jik01/stills/A_crop.jpg", B: "/home/claude/jik01/stills/B_crop.jpg", C: "/home/claude/jik01/stills/C.png",
       R3: "/home/claude/jik02/stills/R3_crop.jpg", P1: "/home/claude/jik03/stills/P1.png"}
STILL = {A: "카운터 뒤 정면 가슴 위 클로즈업, 두 손은 화면 아래 밖.", B: "카운터에 오른손을 짚고 몸을 카메라 쪽으로 조금 기울인 허리 위 미디엄 클로즈업.",
         C: "오른손 엄지와 검지로 가운데 네모 구멍이 뚫린 놋쇠 엽전 하나를 얼굴 옆에 든 가슴 위 클로즈업.",
         R3: "오른손에 표지가 무지인 갈색 가죽 메모장을 덮은 채 가슴 높이로 든 가슴 위 샷.",
         P1: "오른손 손가락 사이에 무늬 없는 무광 검정 카드 한 장을 끼워 든 가슴 위 샷."}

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
ep('jik02_rabbit', '홍책사 직언 02 토끼띠(63 75 87년생)', '/home/claude/jik02', '미뤄 둔 일 하나, 입춘에', [
    dict(gen=5, still=A, line="토끼띠분들, 삼재 내년이 마지막이에요.", action="0~0.3초 눈썹을 살짝 올리고 바로 말한다, 말 끝에 확신하듯 고개를 한 번 끄덕인다.",
         camera="고정, 아주 천천히 앞으로.", cap="63, 75, 87년생 토끼띠\n3년 삼재, 2027년이 마지막", head=True, sfx=[[0.0, "pop", 0.8]]),
    dict(gen=4, still=B, line="삼재라고 하고 싶은 거 다 미뤘죠?", action="다 안다는 듯 눈을 가늘게 뜨고 짓궂게 웃으며 말한다.", cap="삼재라고\n다 미뤘죠?", sfx=[[4.0, "tick", 0.6]]),
    dict(gen=4, still=R3, line="메모장엔 계획만 한가득이고요.", action="덮인 메모장을 살짝 흔들어 보이고 어깨를 으쓱하며 웃으며 말한다. 메모장은 끝까지 덮여 있다.", cap="메모장엔\n계획만 한가득", sfx=[[8.0, "tick", 0.6]]),
    dict(gen=5, still=B, line="근데 내년 글자가, 토끼띠 편이에요.", cue=0.5, camera=PUSH, action="0~0.45초 말없이 잠깐 멈췄다가 눈을 반짝이며 또박또박 말한다.",
         cap="2027 정미년 미(未)\n토끼띠와 같은 편", head=True, head_y=120, basis="해묘미 삼합: 돼지띠, 토끼띠, 양띠", sfx=[[12.0, "scratch", 0.9]]),
    dict(gen=5, still=C, line="한 수 드릴게요. 미룬 일 하나, 입춘에 꺼내요.", camera="고정, 아주 천천히 앞으로.", action="엽전을 든 채 말하고, 마지막 말에서 엽전을 카메라 쪽으로 살짝 내민다.",
         cap="2월 4일 입춘\n미뤄 둔 일 하나 꺼내기", low_y=1560, sfx=[[16.0, "chime", 0.7], [20.5, "coin", 0.8]]),
    dict(gen=5, still=A, line="삼재 핑계 대던 토끼띠한테 보내 주세요.", action="부드럽게 웃으며 말하고 마지막에 고개를 한 번 끄덕인다.", cap="삼재 핑계 대던\n토끼띠한테 보내 주세요"),
])
ep('jik03_pig', '홍책사 직언 03 돼지띠(59 71 83년생)', '/home/claude/jik03', '주는 만큼, 부탁도', [
    dict(gen=5, still=P1, line="돼지띠분들, 모임 가면 카드부터 내밀죠?", action="0~0.3초 카드를 든 손을 살짝 흔들며 바로 말한다, 다 안다는 듯 웃는다. 카드는 끝까지 무늬 없는 검정.",
         camera="고정, 아주 천천히 앞으로.", cap="59, 71, 83년생 돼지띠\n모임 가면 카드부터?", head=True, sfx=[[0.0, "pop", 0.8]]),
    dict(gen=4, still=B, line="월말엔 카드값 보고 깜짝 놀라요.", action="놀란 척 눈을 크게 떴다가 바로 웃으며 말한다.", cap="월말엔\n카드값 보고 깜짝", sfx=[[4.0, "tick", 0.6]]),
    dict(gen=4, still=A, line="삼재라 그런가, 하면서요.", action="고개를 갸웃하며 흉내 내듯 말하고 짧게 웃는다.", cap="삼재라 그런가\n하면서", sfx=[[8.0, "tick", 0.6]]),
    dict(gen=5, still=B, line="근데 내년, 삼재 마지막 해에 같은 편이 와요.", cue=0.5, camera=PUSH, action="0~0.45초 말없이 잠깐 멈췄다가 눈을 반짝이며 또박또박 말한다.",
         cap="2027년 날삼재\n삼재 마지막 해에 같은 편", head=True, head_y=120, basis="해묘미 삼합: 2027년 미(未)는 돼지띠와 같은 편", sfx=[[12.0, "scratch", 0.9]]),
    dict(gen=5, still=C, line="한 수 드릴게요. 주는 만큼, 부탁도 해 봐요.", camera="고정, 아주 천천히 앞으로.", action="엽전을 든 채 말하고, 마지막 말에서 엽전을 카메라 쪽으로 살짝 내민다.",
         cap="2월 4일 입춘부터\n주는 만큼 도움 청하기", low_y=1560, sfx=[[17.0, "chime", 0.7], [21.5, "coin", 0.8]]),
    dict(gen=5, still=A, line="늘 먼저 계산하는 돼지띠한테 보내 주세요.", action="부드럽게 웃으며 말하고 마지막에 고개를 한 번 끄덕인다.", cap="늘 먼저 계산하는\n돼지띠한테 보내 주세요"),
])
print('ok')
