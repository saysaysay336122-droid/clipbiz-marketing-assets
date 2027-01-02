"""'내 돈에 생긴 일' 계정 그림. 프로필 1080, 유튜브 배너 2560x1440, 페이스북 표지 1640x924, 영상 끝 화면 배경 1188x2112.
심볼: 원화 기호의 W를 오르내리는 시세 선으로 그리고, 마지막 값 자리에 금색 점을 찍는다.
대문: 실제 통계 네 가지(금리, 집값, 환율, 주가)를 1991년부터 이어 그려 산줄기처럼 겹친다. 모양을 꾸미지 않는다. 값은 ../series의 FRED 자료.
색: 남색 먹 (14,18,42), 남색 (30,38,86), 종이 (246,242,232), 금색 (242,190,72)"""
import sys, pathlib, datetime as D; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from lunch import F
from series import load
IV, GO, INK, NAVY = (246, 242, 232), (242, 190, 72), (14, 18, 42), (30, 38, 86); SF = lambda z: ImageFont.truetype(str(H.parent / "font" / "NotoSerifKR-Black.ttf"), z); S = 3
def stroke(d, P, w, c):
    """모서리를 뾰족하게 이은 굵은 선"""
    P = [np.array(p, float) * S for p in P]; w = w * S / 2; A, B = [], []; n = lambda a, b: (lambda v: np.array([-v[1], v[0]]) / np.hypot(*v))(b - a)
    for i, p in enumerate(P):
        if i in (0, len(P) - 1): m = n(P[0], P[1]) if i == 0 else n(P[-2], P[-1]); k = 1
        else: a, b = n(P[i - 1], p), n(p, P[i + 1]); m = (a + b) / np.hypot(*(a + b)); k = 1 / max(.3, m @ a)
        A.append(tuple(p + m * w * k)); B.append(tuple(p - m * w * k))
    d.polygon(A + B[::-1], fill=c)
def symbol(size=1080, back=True):
    N = 1080 * S; t = np.linspace(0, 1, N, dtype=np.float32)[:, None, None]; im = Image.fromarray(np.repeat(np.array(NAVY) * (1 - t) + np.array(INK) * t, N, 1).astype(np.uint8)).convert("RGBA") if back else Image.new("RGBA", (N, N), (0, 0, 0, 0))
    P, r, g, w = ((190, 330), (366, 752), (530, 446), (686, 716), (866, 306)), 64, 13, 78; x, y = P[-1]; o = lambda q: [(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S]; m = Image.new("L", (N, N), 0); e = ImageDraw.Draw(m)
    e.rectangle([v * S for v in (146, 520, 934, 558)], fill=255); stroke(e, P, w + g * 2, 0); e.rectangle([v * S for v in (480, 510, 580, 570)], fill=0); stroke(e, P, w, 255); e.ellipse(o(r + g), fill=0); im.paste(IV + (255,), (0, 0, N, N), m); m = Image.new("L", (N, N), 0); ImageDraw.Draw(m).ellipse(o(r), fill=255); im.paste(GO + (255,), (0, 0, N, N), m); return im.resize((size, size), Image.LANCZOS)
def track(name, n, log=False, a="1991-04-01", b="2026-11-30"):
    """같은 기간을 가로 n칸에 펴고 0에서 1 사이로 맞춘다"""
    o = lambda s: D.date.fromisoformat(s).toordinal(); d = [x for x in load(name) if x[0] >= "1991"]; x = np.array([o(q[0]) for q in d], float); y = np.array([q[1] for q in d]); y = np.log(y) if log else y; v = np.interp(np.linspace(o(a), o(b), n), x, y); return (v - v.min()) / (v.max() - v.min())
RID = [("IRSTCI01KRM156N", "금리", 0, (46, 56, 118), .30), ("QKRR628BIS", "집값", 0, (35, 44, 98), .22), ("DEXKOUS", "환율", 0, (25, 32, 74), .24), ("SPASTT01KRM661N", "주가", 0, (13, 17, 40), .36)]
def scene(w, h, base, amp, x0=0, x1=None, lab=0, glow=(.86, .5), shift=(0, 0, 0, 0), dot=True):
    """w x h 안에 네 줄기를 그린다. base는 맨 뒤 줄기의 바닥 높이, amp는 줄기 키"""
    Q = 2; W2, H2 = w * Q, h * Q; x1 = x1 or w; y, x = np.mgrid[0:H2, 0:W2].astype(np.float32); u = np.clip(y / (base * Q), 0, 1)[..., None]; im = np.array((13, 17, 40), np.float32) * (1 - u) + np.array((40, 50, 110), np.float32) * u
    gx, gy, hh = glow[0] * W2, base * Q, H2; f = lambda sx, sy: np.exp(-(((x - gx) / (sx * hh)) ** 2 + ((y - gy) / (sy * hh)) ** 2))[..., None]; im = im + f(.85, .34) * np.array((50, 32, 36), np.float32) + f(.46, .17) * np.array((96, 64, 12), np.float32) + f(.17, .075) * np.array((62, 56, 20), np.float32); T = []
    for k, (n, t, lg, c, a) in enumerate(RID):
        v = track(n, int((x1 - x0) * Q), lg); xs = np.arange(len(v)) + x0 * Q + shift[k] * Q; by = (base + k * amp * .17) * Q; ys = by - v * a * amp * 2.1 * Q; top = np.interp(np.arange(W2), xs, ys, left=ys[0], right=ys[-1]).astype(np.float32); al = np.clip(y - top[None] + .5, 0, 1)[..., None]; dep = np.clip((y - top[None]) / (amp * .9 * Q), 0, 1)[..., None]; col = np.array(c, np.float32) * (1 - .35 * dep) + np.array((11, 14, 34), np.float32) * .35 * dep; im = im * (1 - al) + col * al
        P = np.stack([np.arange(W2), top], 1); ln = np.zeros((H2, W2), np.uint8); cv2.polylines(ln, [np.int32(P[:int(min(W2, xs[-1] + 1))] * 16)], False, 255, max(1, int(round((1.3 if k < 3 else 3.2) * Q * h / 924))), cv2.LINE_AA, 4); ll = (ln.astype(np.float32) / 255 * (.34 if k < 3 else 1.0))[..., None]; im = im * (1 - ll) + np.array(IV, np.float32) * ll; T.append((xs[-1] / Q, ys[-1] / Q, ys, xs))
    rng = np.random.default_rng(3); im += rng.normal(0, 1.6, (H2, W2, 1)).astype(np.float32); im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); return im, T
def dotat(im, x, y, r):
    q = 6; m = Image.new("L", (int(r * 4) * q,) * 2, 0); c = m.width / 2; k = ImageDraw.Draw(m); k.ellipse((c - r * 1.45 * q, c - r * 1.45 * q, c + r * 1.45 * q, c + r * 1.45 * q), fill=255); z = m.resize((m.width // q,) * 2, Image.LANCZOS); im.paste((13, 17, 40), (int(x - z.width / 2), int(y - z.height / 2)), z)
    m = Image.new("L", m.size, 0); ImageDraw.Draw(m).ellipse((c - r * q, c - r * q, c + r * q, c + r * q), fill=255); z = m.resize((m.width // q,) * 2, Image.LANCZOS); im.paste(GO, (int(x - z.width / 2), int(y - z.height / 2)), z)
def words(im, x, y, z, s):
    d = ImageDraw.Draw(im); d.text((x, y), "내 돈에 생긴 일", font=SF(z), fill=IV, anchor="ls"); d.text((x + 4, y + int(s * 1.9)), "하루 1분, 재테크 감각을 키우는 뉴스", font=F("S", s), fill=(206, 210, 230), anchor="ls")
def labels(im, T, x, z, pick):
    d = ImageDraw.Draw(im)
    for (ex, ey, ys, xs), (n, t, *_), k in zip(T, RID, pick):
        if k is None: continue
        yy = float(np.interp(k * 2, xs, ys)) / 2; d.text((k, yy - z * .55), t, font=F("S", z), fill=(200, 205, 228), anchor="ms")
if __name__ == "__main__":
    symbol().convert("RGB").save(H / "profile.jpg", quality=96); symbol(600, False).save(H / "symbol.png")
    im, T = scene(2560, 1440, 776, 300, x0=0, x1=2000, glow=(.765, .47)); words(im, 537, 636, 106, 36); dotat(im, T[3][0], T[3][1], 14); ImageDraw.Draw(im).text((537, 1392), "산줄기 넷은 금리, 집값, 환율, 주가입니다. 1991년 4월부터 2026년 11월까지의 실제 값. 자료 FRED", font=F("S", 26), fill=(104, 112, 150), anchor="ls"); im.save(H / "yt_banner.jpg", quality=96)
    im, T = scene(1640, 924, 650, 265, x0=0, x1=1490, glow=(.895, .48)); words(im, 96, 372, 122, 40); dotat(im, T[3][0], T[3][1], 13); ImageDraw.Draw(im).text((1560, 872), "금리, 집값, 환율, 주가. 1991년부터 2026년까지 실제 값", font=F("S", 20), fill=(104, 112, 150), anchor="rs"); im.save(H / "fb_cover.jpg", quality=96)
    im, T = scene(1188, 2112, 1120, 430, x0=-900, x1=1000, glow=(.82, .50)); im.save(H / "ridge.jpg", quality=95); print([(round(t[0]), round(t[1])) for t in T])
