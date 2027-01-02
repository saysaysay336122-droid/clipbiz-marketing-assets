"""v13 표의 내용과 근거(2027-01-02). 얼굴과 읽어 주는 목소리가 없는 표. 띠 순위는 기존 표와 같게 쓴다."""
import sys, pathlib
from datetime import date, timedelta
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "270101")]
from data12 import TT, Y5, di, YH, wd, COL, IN, BASE, sc
Z = lambda y: TT[(y - 4) % 12]; GAN = lambda y: (y - 4) % 10  # 0 갑 ... 9 계
EL = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]; BEL = dict(쥐=4, 소=2, 호랑이=0, 토끼=0, 용=2, 뱀=1, 말=1, 양=2, 원숭이=3, 닭=3, 개=2, 돼지=4)  # 목화토금수
def days(a, n=12):
    o = {}
    for k in range(n):
        d = a + timedelta(k); s = [z for i, z in enumerate(TT) if YH[i] == di(d) % 12]; assert len(s) == 1; o[s[0]] = d
    return [(z, f"{o[z].month}월 {o[z].day}일 {wd(o[z])}요일") for z in TT]
JANW = "뱀 호랑이 토끼 말 쥐 닭 소 돼지".split()  # 12-31에 올린 1월 재물운 순위의 앞 여덟
JAN16 = [y for y in range(1943, 2003) if y % 10 in (4, 5, 6, 7) and Z(y) in JANW]
MONEY = [y for y in range(1943, 2003) if BEL[Z(y)] == (EL[GAN(y)] + 2) % 5]; PEOPLE = [y for y in range(1943, 2003) if BEL[Z(y)] == EL[GAN(y)]]
REG = [y for y in range(1943, 2003) if y % 10 in (2, 4)]; POP = [y for y in range(1943, 2003) if y % 10 in (3, 5)]
RICH = "돼지 쥐 말 토끼 양 뱀 호랑이 원숭이 닭 용 개 소".split(); coins = lambda y: 3 - RICH.index(Z(y)) // 4 + (2 if y % 10 in (2, 3, 4, 5) else 0)
HC = dict(zip(range(12), (3, 2, 1, 0, 11, 10, 9, 8, 7, 6, 5, 4)))  # 홍란: 태어난 해 지지 -> 홍란이 드는 해
hl = [TT[i] for i in range(12) if HC[i] == 7]; ch = [TT[i] for i in range(12) if (HC[i] + 6) % 12 == 7]; assert hl == ["원숭이"] and ch == ["호랑이"], (hl, ch)
yy = lambda y: f"{y % 100:02d}년생"; two = lambda a: [(yy(y), Z(y) + "띠") for y in a]
MON = dict(zip("쥐 소 호랑이 토끼 용 뱀 말 양 원숭이 닭 개 돼지".split(), (1, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2)))
for z, m in MON.items(): assert YH[TT.index(z)] == (m % 12 if m != 1 else 1), (z, m)  # 1월 소의 달, 2월 호랑이의 달 ... 12월 쥐의 달
SLOW = {0: 6, 1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 2, 7: 3, 8: 4, 9: 5}
for k, m in SLOW.items():  # 2027년 그 달의 하늘 글자가 끝자리 글자를 누르는(편관) 달인지 확인. 2월이 임인월
    g = (k - 4) % 10; mg = (8 + (m - 2)) % 10; assert (EL[g] - EL[mg]) % 5 == 2 and g % 2 == mg % 2, (k, m)
EV = lambda k: " ".join(f"{y:02d}" for y in range(40, 90) if y % 10 == k and y >= 48) + "년생"
GW = ["소띠, 양띠", "말띠, 호랑이띠", "토끼띠, 뱀띠", "토끼띠, 뱀띠", "소띠, 양띠", "쥐띠, 원숭이띠", "닭띠, 돼지띠", "닭띠, 돼지띠", "소띠, 양띠", "쥐띠, 원숭이띠"]
assert len(JAN16) == 16 and len(MONEY) == len(PEOPLE) == len(REG) == len(POP) == 12 and len({Z(y) for y in MONEY}) == len({Z(y) for y in PEOPLE}) == 12
NEW = "날마다 새 표가 올라와요"
W_ = (246, 246, 240); R_ = (214, 40, 40); K_ = (22, 22, 26); G_ = (30, 140, 80); Y_ = (246, 196, 40); B_ = (40, 110, 200)
E = {
 "A01_days1": dict(kind="zp", th="navy", pic="sun", mus="A", l1="1월 5일부터 16일", l2="내 띠가 반가운 날", rows=days(date(2027, 1, 5)), x=372, foot="그날은 미룬 전화 한 통", why="열이틀 동안 띠마다 하루씩, 내 띠와 짝이 되는 날이에요"),
 "A02_jan16": dict(kind="grid", pic="ox", mus="A", l1="1월 재물운이 좋은", l2="출생연도 열여섯", cols=4, f0=62, f1=46, cells=[(yy(y), Z(y) + "띠", Z(y) in ("뱀", "호랑이")) for y in JAN16], foot="표에 없으면 2월에 만나요", why="1월 글자를 재물로 삼는 해예요. 금액 이야기는 아니에요"),
 "A03_helper": dict(kind="d10", th="plum", pic="ox", mus="A", l1="나를 도와주는 귀인 띠", l2="태어난 해 끝자리로", rows=[(str(k), GW[k]) for k in range(10)], foot="옆에 있으면 밥 한번 사기", why="사주에서 천을귀인이라고 부르는 오래된 표예요"),
 "A04_color": dict(kind="sw", th="green", pic="horse", mus="C", l1="나는 무슨 색 띠?", l2="태어난 해 끝자리로", rows=[("0, 1", "하얀 띠", "50 51 60 61 70 71 80 81년생", W_), ("2, 3", "검은 띠", "52 53 62 63 72 73 82 83년생", K_), ("4, 5", "푸른 띠", "54 55 64 65 74 75 84 85년생", B_), ("6, 7", "붉은 띠", "56 57 66 67 76 77 86 87년생", R_), ("8, 9", "황금 띠", "48 49 58 59 68 69 78 79년생", Y_)], foot="59년은 황금 돼지, 64년은 푸른 용", why="끝자리 하늘 글자의 색이에요. 2027년은 붉은 양의 해"),
 "A05_two": dict(kind="two", th="brown", pic="tiger", mus="A", l1="평생 따르는 복", l2="돈일까, 사람일까?", ha="돈이 따라요", hb="사람이 따라요", a=two(MONEY), b=two(PEOPLE), foot="표에 없으면 둘 다 조금씩", why="태어난 해 위 글자와 아래 글자의 사이로 나눴어요"),
 "A06_joy": dict(kind="rank", th="wine", pic="monkey", mus="C", l1="2027년 집안에", l2="경사 드는 띠 순위", rows="원숭이 호랑이 뱀 돼지 쥐 용 말 개 토끼 닭 양 소".split(), foot="경사는 나눌수록 커져요", why="경사의 별 홍란과 천희가 드는 띠부터예요"),
 "A07_cash": dict(kind="two", th="green", pic="rat", mus="A", l1="2027년 내 돈은", l2="꼬박꼬박? 불쑥?", ha="꼬박꼬박", hb="불쑥불쑥", a=two(REG), b=two(POP), foot="어느 쪽이든 반은 남겨 두기", why="정재면 꼬박꼬박, 편재면 불쑥으로 풀어요. 금액 이야기는 아니에요"),
 "A08_month1": dict(kind="zm", th="navy", pic="dragon", mus="A", l1="2027년 내 띠가", l2="1위인 달은 몇 월?", rows=[(z, f"{MON[z]}월") for z in TT], foot="열두 띠 모두 한 번씩 1위", why="그 달의 글자와 짝이 되는 띠가 그 달 1위예요"),
 "A09_coin": dict(kind="coin", pic="rabbit", mus="A", l1="2027년 내 재물운은", l2="엽전 몇 닢일까?", cols=6, cells=[(f"{y % 100}년생", coins(y)) for y in range(1948, 1990)], foot="한 닢이면 밥은 얻어먹기", why="띠 순위와 끝자리로 매긴 재미 점수예요. 금액이 아니에요"),
 "A10_slow": dict(kind="d10", th="plum", pic="snake", mus="C", l1="2027년 딱 한 달", l2="천천히 갈 달은?", rows=[(str(k), f"{SLOW[k]}월", EV(k)) for k in range(10)], foot="나머지 열한 달은 편하게", why="끝자리 글자와 부딪히는 달이에요. 큰 결정만 하루 미루기"),
 "A13_days2": dict(kind="zp", th="green", pic="sun", mus="A", l1="1월 17일부터 28일", l2="내 띠가 반가운 날", rows=days(date(2027, 1, 17)), x=372, foot="보고 싶은 사람과 밥 한번", why="열이틀 동안 띠마다 하루씩, 내 띠와 짝이 되는 날이에요"),
 "B02_wear": dict(kind="color3", th="wine", pic="sheep", mus="C", l1="설날 아침에", l2="입으면 좋은 색", rows=[(z, c, COL[IN[z]][1]) for z, c in zip(TT, "흰 셔츠|빨간 양말|검은 바지|남색 코트|빨간 니트|초록 스웨터|초록 목도리|와인색 조끼|베이지 니트|노란 손수건|빨간 장갑|흰 양말".split("|"))], foot="양말 한 켤레면 충분해요", why="내 띠를 길러 주는 기운의 색이에요"),
 "B03_food": dict(kind="color3", th="brown", pic="store", mus="C", l1="설날 상에서 내 띠가", l2="먼저 집을 음식", rows=[(z, c, COL[IN[z]][1]) for z, c in zip(TT, "떡국|대추|김|고사리나물|곶감|시금치나물|녹두전|홍동백서의 대추|밤|약과|수정과|배".split("|"))], foot="먼저 집고, 옆 사람도 하나", why="내 띠를 길러 주는 기운의 색을 음식으로 옮겼어요"),
 "U0104_start": dict(kind="rank", th="green", pic="rabbit", mus="A", l1="2027년 새로", l2="시작하기 좋은 띠", rows="토끼 호랑이 말 돼지 양 뱀 원숭이 닭 용 쥐 개 소".split(), foot="시작은 작게, 대신 이번 주에", why="나무 띠가 2027년 불을 피워요. 재주가 밖으로 나오는 자리예요"),
 "U0105_child": dict(kind="rank", th="wine", pic="rabbit", mus="C", l1="2027년 자식 덕", l2="보는 띠 순위", rows="토끼 말 돼지 호랑이 양 뱀 용 원숭이 닭 쥐 개 소".split(), foot="덕은 먼저 전화하는 쪽이 봐요", why="2027년과 짝이거나 같은 편, 나무 띠에겐 불이 자식 글자예요"),
 "U0107_half": dict(kind="half", th="plum", pic="horse", mus="A", l1="2027년 풀리는 때", l2="나는 어느 쪽?", ha="상반기", hb="하반기", a=[(z, Y5[z][:4]) for z in "말 양 돼지 개 원숭이 닭".split()], b=[(z, Y5[z][:4]) for z in "토끼 호랑이 뱀 용 쥐 소".split()], foot="먼저냐 나중이냐, 차이는 그뿐", why="내 띠와 짝이거나 같은 편인 달이 어디에 많은지 셌어요"),
 "U0110_week": dict(kind="rank", th="green", pic="horse", mus="A", l1="1월 11일부터 17일", l2="운이 좋은 띠 순위", rows="말 양 뱀 용 개 토끼 돼지 원숭이 닭 호랑이 쥐 소".split(), foot="좋은 날엔 미룬 전화 한 통", why="이레 동안 내 띠와 짝이거나 같은 편인 날을 셌어요", sub=1),
 "U0117_week": dict(kind="rank", th="navy", pic="pig", mus="A", l1="1월 18일부터 24일", l2="운이 좋은 띠 순위", rows="돼지 개 소 호랑이 쥐 토끼 용 말 양 뱀 원숭이 닭".split(), foot="추운 주엔 따뜻한 밥이 먼저", why="이레 동안 내 띠와 짝이거나 같은 편인 날을 셌어요", sub=1),
}
E["B03_food"]["rows"][7] = ("양", "산적", COL[IN["양"]][1])
import more; more.add(E, days, Z, TT, yy, RICH)
for k, e in E.items():
    if e["kind"] == "rank": assert sorted(e["rows"]) == sorted(TT), k
if __name__ == "__main__":
    for k in ("A01_days1", "A13_days2"): print(k, E[k]["rows"])
    print("1월 재물", [(y, Z(y)) for y in JAN16]); print("돈", MONEY); print("사람", PEOPLE); print("꼬박", REG, "불쑥", POP); print("엽전", {y: coins(y) for y in range(1948, 1990)})
