"""2월, 3월에 더한 표(2027-01-02). 매주 재물운은 w/261230/calc9.py와 같은 식."""
import sys, io, contextlib, pathlib
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "261230")]
with contextlib.redirect_stdout(io.StringIO()): import calc9 as C
from datetime import date
def add(E, days, Z, TT, yy, RICH):
    mr = lambda a: [r[2] for r in C.money(a)]
    assert mr(date(2027, 1, 15)) == "토끼 호랑이 돼지 말 뱀 쥐 양 용 원숭이 개 소 닭".split()
    why = "이레 동안 내 띠의 재물 글자가 드는 날을 셌어요. 금액 이야기는 아니에요"
    wk = lambda m, d, l1, th, pic, foot, mus="A": dict(kind="rank", th=th, pic=pic, mus=mus, l1=l1, l2="재물운 좋은 띠", rows=mr(date(2027, m, d)), foot=foot, why=why)
    E["C1_money0205"] = wk(2, 5, "2월 5일부터 11일", "wine", "snake", "세뱃돈은 봉투부터 세어 두기")
    E["C2_money0212"] = wk(2, 12, "2월 12일부터 18일", "navy", "rabbit", "연휴에 쓴 돈부터 적어 보기")
    E["C3_money0219"] = wk(2, 19, "2월 19일부터 25일", "green", "horse", "월급날 앞엔 장바구니 비우기")
    E["C4_money0226"] = wk(2, 26, "2월 26일부터 3월 4일", "plum", "pig", "새 학기 준비물은 적어 간 것만")
    E["C5_money0305"] = wk(3, 5, "3월 5일부터 11일", "green", "tiger", "봄옷은 옷장부터 열어 보고")
    E["D1_days0210"] = dict(kind="zp", th="navy", pic="sun", mus="A", l1="2월 10일부터 21일", l2="내 띠가 반가운 날", rows=days(date(2027, 2, 10)), x=372, foot="설에 못 본 사람 만나는 날", why="열이틀 동안 띠마다 하루씩, 내 띠와 짝이 되는 날이에요")
    FEB = "닭 원숭이 돼지 말 개 토끼 용 호랑이".split(); F16 = [y for y in range(1943, 2003) if y % 10 in (8, 9, 0, 1) and Z(y) in FEB]; assert len(F16) == 16, F16
    E["G1_feb16"] = dict(kind="grid", pic="monkey", mus="A", l1="2월 재물운이 좋은", l2="출생연도 열여섯", cols=4, f0=62, f1=46, cells=[(yy(y), Z(y) + "띠", Z(y) in ("닭", "원숭이")) for y in F16], foot="1월 표에 없던 해만 모였어요", why="2월 글자를 재물로 삼는 해예요. 금액 이야기는 아니에요")
    FM = dict(원숭이=3, 닭=3, 토끼=4, 호랑이=4, 돼지=5, 쥐=5, 말=8, 뱀=8, 양=11, 용=11, 개=11, 소=11)
    o = sorted(TT, key=lambda z: (FM[z], RICH.index(z))); E["O1_first"] = dict(kind="zm", th="brown", pic="monkey", mus="A", l1="3월부터 재물운이", l2="먼저 오는 띠는?", rows=[(z, f"{FM[z]}월") for z in o], foot="늦게 오는 띠는 천천히 모으기", why="내 띠의 재물 글자가 처음 드는 달이에요. 금액 이야기는 아니에요")
    P = [y for y in range(1943, 2003) if Z(y) in ("양", "용", "개", "소") or (y % 10 in (8, 9) and Z(y) in ("말", "토끼", "돼지", "뱀"))]; assert len(P) == 24, (len(P), P)
    E["P1_papers24"] = dict(kind="grid", pic="ox", mus="C", l1="2027년 문서운이 좋은", l2="출생연도 스물넷", cols=4, f0=58, f1=42, cells=[(yy(y), Z(y) + "띠", Z(y) in ("양", "용", "개", "소") and y % 10 in (8, 9)) for y in P], foot="도장은 하룻밤 자고 나서", why="2027년 불이 길러 주는 흙 글자를 가진 해예요")
    return E
