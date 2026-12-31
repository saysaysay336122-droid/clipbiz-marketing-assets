# 클립마켓: 멈춘 기계 인터뷰(2026-12-31). 실제 공장 사진만 쓴다. 이용료는 말하지 않는다. 사용: python3 cm10.py [check]
import sys, glob
import folk10 as K
from folk10 import np, W, HH, SB, SA, WH, SM, full, dusk, kb, pen, text, yy, u8, pad
BL = next(iter(glob.glob("/usr/share/fonts/**/NotoSansCJK-Black.ttc", recursive=True)), SB); OR = (255, 150, 66)
def endcard(): g = np.zeros((HH, W, 3), np.float32) + np.array((14, 30, 50), np.float32); return u8(g * (1.12 - .25 * np.clip(yy / HH, 0, 1))[..., None])
def endtext(a, b): return [(a, 640, 92, WH, BL, .2), (b, 770, 92, OR, BL, .2), ("기업끼리 사고파는 중고설비", 960, 54, WH, SB, .8), ("클립마켓  clipmarket.kr", 1060, 64, OR, SB, .8), ("대금은 구매기업이 판매기업에 직접 지급합니다", 1230, 38, SM, SA, 1.3), ("지어낸 이야기입니다", 1296, 38, SM, SA, 1.3)]
def still():
    a = full("27530471", .0, .10, 1.0); a = a[:HH] if a.shape[0] >= HH else pad(a, HH - a.shape[0], (12, 14, 18), 260); a1 = u8(a.astype(np.float32) * 1.25 * np.clip((yy - 200) / 700, .25, 1)[..., None])
    b = full("30335251", .20, .0, .76); b = pad(b, max(0, HH - b.shape[0]), (18, 24, 26), 300) if b.shape[0] < HH else b[-HH:]; b1 = dusk(b, (.86, .92, .96), 1.15, .75, .12, (150, 900))
    c = full("27348514", .0, .06, 1.0); c = c[:HH] if c.shape[0] >= HH else pad(c, HH - c.shape[0], (20, 14, 8), 300); c1 = dusk(c, (.92, .84, .74), 1.1, .9, .14, (150, 1000))
    d = full("30335373", .28, .0, .90); d = pad(d, max(0, HH - d.shape[0]), (20, 18, 16), 300) if d.shape[0] < HH else d[-HH:]; d1 = dusk(d, (.92, .90, .88), 1.15, .85, .12, (150, 950))
    N, Q = (30, 42, 66), (196, 74, 14); q = [3.6, 3.8, 4.0, 4.2, 5.2]; B = np.cumsum([0] + q)
    return dict(name="still0122", music=("office", "G"), end=("멈춘 설비가 있으면", "사진부터 올려 두세요"), cover=(0, 2.4), sc=[
        (q[0], kb(a1, q[0], 1.0, 1.07, 640, 1100), [("이 기계, 3년째", 300, 112, WH, BL, -1), ("출근만 합니다", 438, 124, OR, BL, -1)], 0),
        (q[1], kb(b1, q[1], 1.0, 1.06, 480, 1200), [("맡은 일은", 300, 92, WH, BL, .2), ("자리 지키기", 424, 120, OR, BL, .2), ("월세는 회사가 냅니다", 556, 64, WH, SB, 1.4)], 0),
        (q[2], kb(c1, q[2], 1.0, 1.06, 700, 1200), [("대표님은 늘 말합니다", 300, 80, WH, BL, .2), ("'언젠가 쓸 거야'", 424, 112, OR, BL, .8), ("그 언젠가가 3년째입니다", 556, 64, WH, SB, 2.0)], 0),
        (q[3], kb(d1, q[3], 1.0, 1.06, 560, 1200), [("그런데 옆 동네 공장은", 300, 80, WH, BL, .2), ("이 기계를 찾고", 424, 108, OR, BL, .9), ("있을지도 모릅니다", 552, 108, OR, BL, .9)], 0),
        (q[4], pen([("월요일 점심 전에", None, 500, 124, N, .2, .5, None), ("명판 사진 한 장", None, 710, 140, N, .9, .7, None), ("전체 사진 한 장", None, 900, 140, N, 1.8, .7, None), ("돌아가는 영상 10초", None, 1090, 140, Q, 2.7, .9, None)], q[4], 7), [], 0)],
        sfx=[(.2, "thunk", .30), (B[1] + .2, "pop", .22), (B[1] + 1.4, "coin", .20), (B[2] + .8, "pop", .22), (B[3] + .9, "chime", .24)] + [(B[4] + z, "scratch", .28) for z in (.2, .9, 1.8, 2.7)])
if __name__ == "__main__": K.TAG = []; K.endcard, K.endtext = endcard, endtext; K.run(still(), "check" in sys.argv)
