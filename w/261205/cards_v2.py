"""카드 2판: 첫 장 자극 문구, 둘째 장에 바로 답, 브랜드 고유 디자인 키.
python3 cards_v2.py 를 돌리면 cards_v2_spec.json 을 쓴다(render_info2.py 입력).
1판 문안(cards.py)을 불러와 표지를 바꾸고 장 순서를 고친다.
"""
import copy
import json
from pathlib import Path

from cards import CARDS as V1, P, E

H = Path(__file__).parent / "hero"
S = copy.deepcopy(V1)

BRAND = {"HC": "홍책사", "AC": "안심클립", "IC": "하이클립", "MC": "클립마켓"}
MARK = {"HC01": "干", "HC02": "節", "HC03": "時", "HC04": "陽", "HC05": "未", "HC06": "冬",
        "HC07": "合", "HC08": "問", "HC09": "日", "HC10": "時"}

COVER = {
    "HC01": dict(chip="사주 상식", stat="10초", hook="친구 띠와 간지,\n생년 숫자로 맞혀요",
                 sub="끝자리와 12로 나눈 나머지만 있으면 돼요"),
    "HC02": dict(chip="사주 상식", hook="3월 3일생,\n사주로는 **2월생**과\n같은 달이에요",
                 sub="사주의 달은 1일이 아니라 절기에 바뀌어요"),
    "HC03": dict(chip="태어난 시", hero=H / "hc03.jpg", pos="55%", hook="88올림픽 때문에\n**한 시간** 당겨진\n태어난 시",
                 sub="87, 88년 여름생이라면 사주 시를 다시 보세요"),
    "HC04": dict(chip="태어난 시", hero=H / "hc04.jpg", pos="50%", hook="밤 11시생,\n태양으로 보면\n**아직 해시**예요",
                 sub="한국 시계는 태양보다 30분쯤 빨라요"),
    "HC05": dict(chip="2027 정미년", hero=H / "hc05.jpg", pos="60%", dim=0.6, hook="79년생은 노란 양,\n91년생은 흰 양,\n2027년은 **붉은 양**",
                 sub="양띠 다섯 색, 끝자리 숫자로 찾아요"),
    "HC06": dict(chip="12월 22일 동지", hero=H / "hc06.jpg", pos="45%", hook="올해 동지,\n팥죽 먹어도\n**되는 해**일까",
                 sub="애동지면 팥죽 대신 팥떡이라는데, 올해는"),
    "HC07": dict(chip="띠 궁합", hook="**4살 차이** 커플,\n띠로 보면\n한 묶음이에요",
                 sub="8살 차이도 같은 묶음, 6살 차이는 마주 보는 띠"),
    "HC08": dict(chip="타로", hook="타로에\n**이 질문** 하면\n답이 흐려져요",
                 sub="같은 고민, 다르게 묻는 법 세 가지"),
    "HC09": dict(chip="사주 상식", hook="같은 띠인데\n성격이 **딴판**인\n이유",
                 sub="태어난 날 한 글자, 일간 열 가지"),
    "HC10": dict(chip="태어난 시", hook="부모님도 가물가물한\n내 태어난 시,\n**찾을 곳**이 있어요",
                 sub="시를 몰라도 여덟 글자 가운데 여섯은 그대로예요"),
    "AC01": dict(chip="2027년 1월 1일부터", variant="navy", stat="3.3%", hook="장애인 의무고용률이\n오릅니다",
                 sub="직원 400명 회사라면 의무 인원이 12명에서 13명으로"),
    "AC02": dict(chip="1월 부담금 신고", variant="orange", stat="300만 원", hook="부담금 1억 원,\n1월에 한 번에 내면\n덜 내는 돈",
                 sub="기한 안 일시 납부 3% 공제. 신고 전에 볼 다섯 가지"),
    "AC03": dict(chip="재무팀 체크", variant="paper", stat="0원", hook="부담금 1억 원을 내도\n줄어드는 **법인세**",
                 sub="2025년분부터 비용 처리가 안 됩니다"),
    "AC04": dict(chip="인사담당자 체크", variant="navy", stat="2배", hook="중증장애인 1명은\n**2명**으로 셉니다",
                 sub="부담금 계산에서 놓치기 쉬운 규칙 다섯 가지"),
    "AC05": dict(chip="연계고용 감면", variant="orange", stat="2천만 원", hook="부담금 1억 원에 도급 4천만 원,\n감면 한도는 여기까지",
                 sub="부담금의 90%와 도급액의 50% 가운데 작은 금액"),
    "AC06": dict(chip="연계고용 감면", variant="paper", hook="장애인 대표 회사에\n맡겨도 부담금 감면은\n**안 될 수** 있습니다",
                 sub="감면되는 곳은 두 종류뿐입니다"),
    "IC01": dict(chip="고용장려금", variant="navy", stat="20명", hook="직원 20명 회사도\n**고용장려금**을\n받을 수 있습니다",
                 sub="부담금 대상이 아니어도 장려금은 따로입니다"),
    "IC02": dict(chip="채용 담당자 체크", variant="paper", hook="'운전면허 필수'\n이 한 줄이 지원자를\n**막고 있을 수** 있습니다",
                 sub="장애인 채용 공고에 꼭 적어 둘 다섯 가지"),
    "MC01": dict(chip="연말 설비 정리", variant="navy", hero=H / "mc01.jpg", pos="50%", stat="0원",
                 hook="유휴설비, 12월에 팔면\n**클립마켓 이용료**", sub="12월 31일 체결분까지. 2027년 1월 1일부터는 매각 1%(거래당 100만 원 한도)"),
    "MC02": dict(chip="중고 설비 구매", variant="navy", hero=H / "mc02.jpg", pos="45%",
                 hook="안전인증 없는 중고 프레스,\n팔아도 써도\n**법 위반**입니다", sub="산업안전보건법 제87조. 사기 전에 볼 것"),
}

# 둘째 장에 표지 질문의 답이 오도록 장 순서를 바꾼다(번호는 1판 장 번호, 1부터)
ORDER = {
    "HC02": [1, 4, 2, 3, 5, 6, 7],
    "HC05": [1, 5, 2, 3, 4, 6, 7],
    "HC06": [1, 3, 2, 4, 5, 6, 7],
    "HC07": [1, 3, 2, 4, 5, 6, 7],
    "HC09": [1, 5, 2, 3, 4, 6, 7],
    "HC10": [1, 4, 5, 2, 3, 6, 7],
    "AC01": [1, 3, 2, 4, 5, 6, 7],
    "AC02": [1, 3, 2, 4, 5, 6, 7],
    "AC05": [1, 3, 4, 5, 2, 6, 7],
    "IC02": [1, 5, 2, 3, 4, 6, 7],
}

for cid, card in S.items():
    card["brand"] = BRAND[cid[:2]]
    if cid in MARK:
        card["mark"] = MARK[cid]
    cov = {"type": "cover", **{k: (str(v) if isinstance(v, Path) else v) for k, v in COVER[cid].items()}}
    card["slides"][0] = cov
    if cid in ORDER:
        card["slides"] = [card["slides"][i - 1] for i in ORDER[cid]]

# 장 이름표를 새 순서에 맞춘다
s = S["AC02"]["slides"]
for sl, k in zip(s[1:6], ["3% 공제", "신고 기한", "나눠 내면", "카드 납부", "수정신고"]):
    sl["kicker"] = k
s[3]["body"] += " 나눠 내면 3% 공제는 받지 않습니다."
s = S["IC02"]["slides"]
for sl, k in zip(s[1:6], ["하나. 자격", "둘. 하는 일", "셋. 시간", "넷. 출근길", "다섯. 재택과 장비"]):
    sl["kicker"] = k
S["IC02"]["slides"][1]["title"] = "'운전면허 필수',\n이 자리에 **정말** 필요한가요"
S["IC02"]["slides"][1]["body"] = ("지난 공고에서 따라온 '운전면허', '컴퓨터 능숙' 같은 조건이 지원을 망설이게 할 수 있습니다. "
                                   "이 자리에 정말 필요한 자격만 한 줄씩 남겨 보세요.")
s = S["HC10"]["slides"]
s[1]["kicker"] = "찾아볼 곳"
s[1]["title"] = "생시는 여기서 찾아요"

# HC02: 표지의 3월 3일을 둘째 장에서 받는다
S["HC02"]["slides"][1]["body"] = ("2027년 경칩은 3월 6일 새벽 4시 40분이에요. 3월 3일생, 5일생은 2월 4일 입춘 뒤에 태어난 사람과 같은 인월, "
                                  "6일 새벽 이후생은 묘월이에요.")

# HC07: 표지 부제의 '마주 보는 띠'를 본문에서 받는다
S["HC07"]["slides"][5] = P("6살 차이는", "여섯 칸 떨어진 띠는\n**마주 보는** 띠예요",
                           "쥐와 말, 소와 양처럼 여섯 칸 떨어진 띠를 충이라고 불러요. 서로 다른 점이 뚜렷하다는 뜻일 뿐이에요. "
                           "띠는 여덟 글자 가운데 한 글자라 실제 궁합은 두 사람의 일간부터 봐요.")

# MC01: 표지의 이용료 답을 둘째 장에 둔다
S["MC01"]["slides"].insert(1, P("이용료", "**12월 31일** 체결분까지\n이용료 0원",
                                "2027년 1월 1일 체결분부터는 매각 금액의 1%(거래당 100만 원 한도)입니다. "
                                "구매기업 이용료는 없고, 거래대금은 구매기업이 판매기업에 직접 지급합니다."))
S["MC01"]["slides"][-1]["body"] = "사진과 명판, 반출 조건을 올리면 구매기업이 매물을 보고 바로 문의합니다."

# MC02: 표지 답을 둘째 장에(안전인증 대상 장이 이미 둘째)
S["MC02"]["slides"][1]["note"] = "인증 대상인데 인증이 없으면 제조, 양도, 대여, 사용이 금지됩니다(산업안전보건법 제87조, 시행령 제74조)"

if __name__ == "__main__":
    out = Path(__file__).with_name("cards_v2_spec.json")
    out.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(S), sum(len(c["slides"]) for c in S.values()))
