# 홍책사 옛말 풀이: sill(문지방), nail(손톱). 실사 사진만 쓴다(2026-12-30). 사용: python3 folk9.py [check] sill nail
import sys
from pathlib import Path
H9 = Path(__file__).resolve().parent; sys.path.insert(0, str(H9.parent / "261228"))
import folk as A, light1 as Z
from folk import np, cv2, S, W, HH, SE, SA, SB, WH, GO, SM, crop, night, u8, yy, xx, G, kb, lamp, pen, below, rd
A.H, A.T = H9, H9 / "tmp"
def full(f, x0, y0, x1, y1=None):
    im = rd(S / f"L/n{f}.jpg"); h, w = im.shape[:2]; a, c = int(x0 * w), int(x1 * w); b = int(y0 * h); e = b + int((c - a) * HH / W); e = min(e, h); r = cv2.resize(im[b:e, a:c], (W, int((e - b) * W / (c - a))), interpolation=cv2.INTER_AREA); return r
def dusk(c, mul, g=1.2, sat=.6, top=.30, y=(0, 900)): return u8(night(c, mul, g, sat) * np.clip((yy - y[0]) / (y[1] - y[0]) * (1 - top) + top, top, 1)[..., None])
def pad(c, top, sky, fe=200):
    f, a, s = below(c, top, sky, fe); return u8(f * a + s * (1 - a))
def sill():
    g = full("37330960", .0, .02, 1.0); g = pad(g, HH - g.shape[0], (20, 18, 24)) if g.shape[0] < HH else g[:HH]; g1 = dusk(g, (.92, .84, .80), 1.25, .7, .22, (0, 900))
    d0 = full("33148957", .0, .0, .84); d = np.zeros((HH, W, 3), np.uint8); q = d0[70:]; d[:q.shape[0]] = q[:HH]; d1 = dusk(d, (.95, .88, .80), 1.2, .7, .16, (0, 940)).astype(np.float32); d1 += np.power(d.astype(np.float32) / 255, 1.1) * G(520, q.shape[0] - 210, 560, 150) * np.array((255, 190, 110), np.float32) * .75; d1 = u8(d1 * np.clip((q.shape[0] - yy) / 150, 0, 1)[..., None] + np.array((12, 11, 12), np.float32) * np.clip((yy - q.shape[0] + 150) / 150, 0, 1)[..., None])
    hk = Z.hanok(508, 1183, 868, "a"); hb = Z.hanok(770, 1240, 800, "b")
    return dict(name="sill2027", music=("theme", "G"), end=("hall", "들어온 김에 소원 하나"), sc=[
        (3.8, kb(g1, 3.8, 1.0, 1.05, 540, 1250), [("문지방 밟지 말라던 말", 262, 92, WH, SE, -1), ("왜 그랬을까요?", 392, 116, GO, SE, -1)], 0),
        (4.0, kb(g1, 4.0, 1.12, 1.30, 540, 1330), [("옛집 대문은", 300, 92, WH, SE, .28), ("사람 얼굴로 봤대요", 420, 108, GO, SE, .28)], 0),
        (4.2, kb(d1, 4.2, 1.0, 1.10, 480, 1430), [("그럼 맨 아래 문지방은", 290, 88, WH, SE, .28), ("얼굴의 턱이죠", 410, 116, GO, SE, .28), ("그래서 이름이 문턱이래요", 548, 60, WH, SE, 1.5)], 0),
        (4.4, lamp(hk[0], hk[1][1], 4.4, .2, .9, .25, cy=1200), [("거기를 밟는 건", 300, 88, WH, SE, .28), ("부모님 머리를 밟는 것과", 414, 88, WH, SE, .28), ("같다고 여겼대요", 532, 104, GO, SE, .9), ("한국민속대백과사전 '문지방'", 652, 42, SM, SA, 1.4)], 1),
        (4.4, lamp(hb[0], hb[1][1], 4.4, .1, .5, .6, cy=1240), [("오늘 집에 들어갈 땐", 300, 88, WH, SE, .28), ("반 발짝만 더 크게", 420, 108, GO, SE, .28), ("부모님께 전화도 한 통", 548, 80, WH, SE, 1.5)], 1)],
        sfx=[(.4, "thunk", .26), (3.8 + .3, "whoosh", .28), (3.8 + 4.0 + 1.5, "pop", .26), (3.8 + 4.0 + 4.2 + .9, "chime", .26), (3.8 + 4.0 + 4.2 + 4.4 + 1.5, "chime", .28)], cover=(0, 2.0))
def nail():
    r = full("15106525", .10, .0, 1.0); r = pad(r, HH - r.shape[0], (6, 6, 10), 220) if r.shape[0] < HH else r[:HH]; r1 = dusk(r, (.80, .72, .66), 1.35, .35, .10, (150, 1050)); r1 = u8(r1.astype(np.float32) * (.35 + .75 * G(620, 1150, 560, 620)))
    m = full("6034318", .02, .10, 1.0); m = pad(m, HH - m.shape[0], (10, 8, 6), 260) if m.shape[0] < HH else m[-HH:]; m1 = dusk(m, (.86, .70, .52), 1.35, .55, .10, (100, 1050))
    c = full("14526083", .02, .10, .98); c = pad(c, HH - c.shape[0], (3, 3, 4), 200) if c.shape[0] < HH else c[-HH:]; c1 = u8(c.astype(np.float32) * 1.25)
    hk = Z.hanok(508, 1183, 868, "a"); hb = Z.hanok(770, 1240, 800, "b"); K = (38, 34, 44); R = (150, 34, 30); d6 = 4.6
    return dict(name="nail2027", lim=.42, music=("comedy", "G"), end=("hall", "내 자리 지킬 소원 하나"), sc=[
        (3.8, kb(r1, 3.8, 1.0, 1.08, 620, 1150), [("손톱 아무 데나", 262, 96, WH, SE, -1), ("버리지 말라던 말", 384, 96, WH, SE, -1), ("이 녀석 때문이래요", 518, 108, GO, SE, -1)], 0),
        (3.6, kb(m1, 3.6, 1.0, 1.06, 540, 1200), [("집주인이 버린 손톱을", 300, 88, WH, SE, .28), ("오래 주워 먹은 쥐가", 420, 100, GO, SE, .28)], 0),
        (3.8, lamp(hk[0], hk[1][1], 3.8, .8, 1.3, .15, cy=1200), [("주인이랑 똑같은", 300, 92, WH, SE, .28), ("사람으로 변했대요", 420, 108, GO, SE, .8)], 1),
        (3.6, lamp(hb[0], hb[1][1], 3.6, .1, .5, .5, cy=1240), [("식구들도 못 알아봐서", 300, 88, WH, SE, .28), ("진짜가 쫓겨났고요", 420, 104, GO, SE, .28)], 1),
        (4.2, lambda t: Z.zoom(cv2.convertScaleAbs(c1, alpha=float(min(1, max(.12, (t - .1) / .9)))), 1.0 + .10 * t / 4.2, 600, 1000), [("그러다 고양이 앞에서", 300, 88, WH, SE, .28), ("들통이 났대요", 420, 112, GO, SE, .9), ("한국민족문화대백과 '쥐둔갑 설화'", 548, 42, SM, SA, 1.4)], 0),
        (d6, pen([("깎은 손톱은", None, 620, 150, K, .3, .7, None), ("휴지에 싸서 버리기", None, 830, 150, K, 1.1, .9, None), ("내 자리는 내 거예요", None, 1090, 150, R, 2.4, .9, None)], d6, 11), [], 0)],
        sfx=[(.25, "pop", .3), (3.8 + .3, "tick", .28), (3.8 + .6, "tick", .28), (3.8 + .9, "tick", .28), (3.8 + 3.6 + .8, "whoosh", .34), (3.8 + 3.6 + 3.8 + .3, "pop", .24), (3.8 + 3.6 + 3.8 + 3.6 + .9, "chime", .3)] + [(3.8 + 3.6 + 3.8 + 3.6 + 4.2 + a, "scratch", .30) for a in (.3, 1.1, 2.4)], cover=(0, 2.4))
if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if v != "check"]
    for v in a or ["sill", "nail"]: A.run(globals()[v](), "check" in sys.argv)
