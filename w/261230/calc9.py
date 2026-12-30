# 2026-12-30 새 순위와 날짜 표의 계산. 규칙은 w/261224/week.py와 tables6.py를 그대로 쓴다.
import sys, io, contextlib
from pathlib import Path
from datetime import date, timedelta
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "261224"))
with contextlib.redirect_stdout(io.StringIO()):
    import week as K
Z, sc, dayidx, GZ, GAN, BASE = K.Z, K.sc, K.dayidx, K.GZ, K.GAN, K.BASE
EL_G = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]                       # 갑을 나무 병정 불 무기 흙 경신 쇠 임계 물
EL_Z = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]                 # 자 물 축 흙 인묘 나무 진 흙 사오 불 미 흙 신유 쇠 술 흙 해 물
CAI = {e: (e + 2) % 5 for e in range(5)}                    # 재물: 내가 다스리는 기운(나무는 흙, 불은 쇠, 흙은 물, 쇠는 나무, 물은 불)
M27 = "돼지 쥐 말 토끼 양 뱀 호랑이 원숭이 닭 용 개 소".split()  # 2027년 재물운 순위(12-26 편과 같음)
def days(a, n=7): return [a + timedelta(i) for i in range(n)]
def luck(a):
    r = []
    for i, z in enumerate(Z):
        s = [sc(i, dayidx(d) % 12) for d in days(a)]; r.append((-sum(s), -max(s), BASE.index(z), z, [d.day for d, q in zip(days(a), s) if q >= 2]))
    return sorted(r)
def money(a):
    r = []
    for i, z in enumerate(Z):
        c = CAI[EL_Z[i]]; p = 0; hit = []
        for d in days(a):
            k = dayidx(d); g, b = EL_G[k % 10] == c, EL_Z[k % 12] == c; q = sc(i, k % 12); p += 2 * g + 2 * b + (q >= 2) - (q == -3)
            if g or b: hit.append(d.day)
        r.append((-p, M27.index(z), z, hit))
    return sorted(r)
def good(y, m):
    """좋은 날은 짝(육합)이 되는 날, 쉬어 갈 날은 마주 보는(충) 날"""
    d = date(y, m, 1); o = {z: ([], []) for z in Z}
    while d.month == m:
        b = dayidx(d) % 12
        for i, z in enumerate(Z):
            if K.YH[i] == b: o[z][0].append(d.day)
            if (i - b) % 12 == 6: o[z][1].append(d.day)
        d += timedelta(1)
    return o
if __name__ == "__main__":
    j = good(2027, 1); assert j["쥐"] == ([10, 22], [3, 15, 27]) and j["돼지"] == ([11, 23], [2, 14, 26]), j   # 12-29에 올린 1월 표와 맞춤
    assert [r[3] for r in luck(date(2027, 1, 4))] == "쥐 돼지 원숭이 닭 뱀 소 토끼 용 개 말 호랑이 양".split()     # 01-03 편과 맞춤
    for a in (date(2027, 2, 1), date(2027, 2, 8), date(2027, 2, 15), date(2027, 2, 22), date(2027, 3, 1)): print("운", a, a.strftime("%a"), " ".join(f"{k+1}{r[3]}{r[4]}" for k, r in enumerate(luck(a))))
    for a in (date(2027, 1, 8), date(2027, 1, 15), date(2027, 1, 22), date(2027, 1, 29), date(2027, 2, 5)): print("재물", a, a.strftime("%a"), [GAN[dayidx(d)%10]+GZ[dayidx(d)%12] for d in days(a)], " ".join(f"{k+1}{r[2]}({-r[0]}){r[3]}" for k, r in enumerate(money(a))))
    for m in (2, 3): print(m, "월", {k: v for k, v in good(2027, m).items()})
