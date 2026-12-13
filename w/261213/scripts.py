# 0원 내레이션 쇼츠 대본(2026-12-13). tts는 읽는 글(숫자는 한글로), sub는 화면 자막.
# 근거: 띠 한 줄과 좋은 달은 w/261127/cards/spec.py TTI 값과 같다(정미년 월지, 육합과 삼합, 충과 형).
HONG_A = "hong_A_turtleneck.jpg"
HONG_SMILE = "jik01_goat_A_crop_196cf0.jpg"
HONG_NOTE = "jik02_rabbit_R3_crop_f4ba33.jpg"
HONG_COIN = "mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg"
V = {"virtual": (70, 1000)}

END_HCS = dict(tts="홍책사 한 수면, 됐지?", title="홍책사 한 수면, 됐지?", body="내 생일로 2027 흐름 보기",
               url="hongchaksa.kr/2027", small="재미와 자기 성찰을 위한 풀이예요.")

SPECS = {}


def add(sp):
    SPECS[sp["id"]] = sp


add(dict(
    id="B07_tiger", brand="hcs", music=("theme", "F"),
    hook=["74, 86, 98년생", "호랑이띠"],
    lines=[
        dict(tts="칠사, 팔육, 구팔년생 호랑이띠분들, 요즘 열심히 하는데 티가 안 나죠?",
             sub="요즘 열심히 하는데\n티가 안 나죠?", shots=[("img", HONG_A, dict(fy=0.3, **V))]),
        dict(tts="남들은 확 뜨는데, 나만 제자리 같고요.",
             sub="남들은 확 뜨는데\n나만 제자리 같고요",
             shots=[("vid", "8048478", dict(ss=3)), ("vid", "7252264", dict(ss=1))]),
        dict(tts="다행히 이천이십칠년 정미년은, 호랑이띠 흐름을 방해하지 않는 해예요.",
             sub="다행히 2027년 정미년은\n호랑이띠 흐름을 방해하지 않아요", shots=[("img", HONG_NOTE, dict(fy=0.35, **V))]),
        dict(tts="반짝 튀는 사람보다, 묵묵히 쌓아 온 사람이 빛을 보기 쉬워요.",
             sub="반짝 튀는 사람보다\n묵묵히 쌓아 온 사람이 빛을 보기 쉬워요",
             shots=[("vid", "8547568", dict(ss=4)), ("vid", "7252264", dict(ss=5))]),
        dict(tts="한 수 드릴게요. 매일 하던 거, 딱 하나만 끝까지 가요.", label="홍책사 한 수",
             sub="매일 하던 거\n딱 하나만 끝까지 가요", shots=[("img", HONG_COIN, dict(fy=0.4, **V))]),
        dict(tts="묵묵히 버티는 호랑이띠한테, 보내 주세요.",
             sub="묵묵히 버티는 호랑이띠한테\n보내 주세요", shots=[("img", HONG_SMILE, dict(z="out", fy=0.35, **V))]),
    ],
    end=END_HCS,
))

add(dict(
    id="A11_dog_parents", brand="hcs", music=("romance", "F"),
    hook=["58, 70년생", "개띠 부모님"], label="개띠 부모님께",
    lines=[
        dict(tts="오팔년생, 칠공년생 개띠 부모님이 계신가요? 이 영상, 그대로 보여 드리세요.",
             sub="이 영상 그대로\n보여 드리세요", shots=[("vid", "6129228", dict(ss=1))]),
        dict(tts="올해도 가족 생각에, 걱정 많으셨죠.",
             sub="올해도 가족 생각에\n걱정 많으셨죠", shots=[("vid", "10474548", dict(ss=2))]),
        dict(tts="내년은 바른말이, 조금 날카롭게 들리기 쉬운 해예요.",
             sub="내년은 바른말이\n조금 날카롭게 들리기 쉬운 해예요", shots=[("img", HONG_NOTE, dict(fy=0.35, **V))]),
        dict(tts="그러니 맞는 말도, 반만 하셔도 돼요. 반만 해도, 다 알아들어요.",
             sub="맞는 말도 반만 하셔도 돼요\n반만 해도 다 알아들어요",
             shots=[("vid", "7361603", dict(ss=3, cx=0.6)), ("vid", "8297909", dict(ss=2))]),
        dict(tts="좋은 달은 삼월과 유월쯤이에요. 그때 자식들 불러서, 밥 한 끼 하세요.",
             sub="좋은 달은 3월과 6월쯤\n그때 자식들 불러 밥 한 끼 하세요",
             shots=[("vid", "5907145", dict(ss=2)), ("vid", "5689670", dict(ss=3))]),
        dict(tts="개띠 부모님께, 지금 보내 드리세요.", nolabel=True,
             sub="개띠 부모님께\n지금 보내 드리세요", shots=[("img", HONG_COIN, dict(fy=0.4, **V))]),
    ],
    end=dict(END_HCS, body="부모님 생일로 2027 흐름 보기"),
))

add(dict(
    id="K01_clipmarket_1231", brand="clip", music=("office", "C"),
    hook=["멈춰 선 설비", "12월 31일 전에"],
    lines=[
        dict(tts="공장 구석에 멈춰 선 설비, 올해 안에 정리해 보세요.",
             sub="공장 구석에 멈춰 선 설비\n올해 안에 정리해 보세요", shots=[("vid", "35772615", dict(ss=3))]),
        dict(tts="클립마켓은 십이월 삼십일일 체결분까지, 이용료가 없어요.",
             sub="클립마켓은 12월 31일 체결분까지\n이용료가 없어요", shots=[("vid", "37651089", dict(ss=2))]),
        dict(tts="이천이십칠년 일월 일일부터는 매각 금액의 일 퍼센트, 거래당 백만 원이 한도예요.",
             sub="2027년 1월 1일부터 매각 1%\n거래당 100만 원 한도", shots=[("vid", "41466990", dict(ss=1))]),
        dict(tts="사는 회사는 이용료가 없고요.",
             sub="구매기업은 이용료가 없어요", shots=[("vid", "15170997", dict(ss=3))]),
        dict(tts="설비 사진 몇 장 찍어 두고, 클립마켓에 매물로 올려 보세요.",
             sub="설비 사진 찍어 두고\n클립마켓에 매물 등록", shots=[("vid", "29837690", dict(ss=5))]),
    ],
    end=dict(tts="자세한 내용은 클립마켓 이용료 안내에서 확인하세요.", title="클립마켓",
             body="12월 31일 체결분까지 이용료 없음\n기업 중고설비, 유휴자재 거래", url="clipmarket.kr",
             small="문의 070-8098-9342\n카카오톡 채널 클립비즈"),
))
