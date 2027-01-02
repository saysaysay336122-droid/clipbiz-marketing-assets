"""홍책사 표 v14(2027-01-02). 두 가지 판: 종이(책력 한 장), 먹(밤 산수). 색은 먹과 주홍, 밤과 금 두 가지씩만 쓴다.
오른쪽 단추와 아래 글에 가리지 않게 글자는 x 70~950, y 130~1560 안에 둔다. 얼굴, 그림 동물, 테두리 글자를 쓰지 않는다.
사용: python3 v14.py still ID... | build ID..."""
import sys, pathlib, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS, TOT, BEAT = 1080, 1920, 30, 7.0, .4375
X0, X1 = 70, 950; FD = H / "font"
NS = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
def F(n, s):
    if n == "T": return ImageFont.truetype(NS, s, index=1)
    if n == "H": f = ImageFont.truetype(str(FD / "Hahmlet.ttf"), s); f.set_variation_by_axes([900]); return f
    return ImageFont.truetype(str(FD / f"Pretendard-{dict(K='Black', E='ExtraBold', B='Bold', S='SemiBold', M='Medium')[n]}.otf"), s)
_D = ImageDraw.Draw(Image.new("L", (8, 8)))
def tw(s, f): return _D.textlength(s, font=f)
def fit(s, n, sz, mw, mn=26):
    while sz > mn and tw(s, F(n, sz)) > mw: sz -= 2
    return F(n, sz)
PAPER = dict(ink=(30, 26, 22), mute=(112, 97, 78), acc=(186, 42, 28), line=(30, 26, 22, 64), on=(255, 250, 240), tint=(186, 42, 28, 20), t2=(186, 42, 28), num=(30, 26, 22), alt=(30, 26, 22))
NIGHT = dict(ink=(246, 240, 226), mute=(176, 172, 160), acc=(232, 190, 104), line=(232, 190, 104, 70), on=(24, 20, 14), tint=(232, 190, 104, 30), t2=(240, 202, 120), num=(246, 240, 226), alt=(240, 202, 120))
rng = np.random.default_rng
# ---------- 배경 ----------
def ridge(w, seed, amp, rough=.55, base=5):
    r = rng(seed); y = np.zeros(w); x = np.arange(w) / w
    for o in range(6):
        n = base * 2 ** o; p = r.uniform(-1, 1, n + 1); p[-1] = p[0]; y += np.interp(x, np.linspace(0, 1, n + 1), p) * amp * rough ** o
    k = 9; return np.convolve(np.r_[y[-k:], y, y[:k]], np.ones(k) / k, "same")[k:-k]
def hills(dark):
    """아래쪽에 겹친 산. (띠 모양, 이동 폭)의 목록"""
    L = []; cfg = [(1620, 100, .30, 11, 5), (1690, 95, .48, 23, 5), (1765, 84, .72, 37, 6), (1840, 62, 1.0, 51, 7)]
    for y0, amp, a, sd, b in cfg:
        w = W + 160; y = y0 + ridge(w, sd, amp, .5, b); yy = np.arange(HH)[:, None]; m = np.clip(yy - y[None], 0, 1.0); dep = np.clip((yy - y[None]) / 330, 0, 1)
        al = m * (1 - .78 * dep) if a < 1 else m * (1 - .35 * dep); L.append((cv2.GaussianBlur((al * a).astype(np.float32), (0, 0), 1.1), y0))
    return L
def paper():
    r = rng(5); im = np.ones((HH, W, 3), np.float32) * np.array((250, 243, 228), np.float32)
    for s, a in ((180, 1.6), (40, 1.1), (6, 1.5), (1.1, 2.0)):
        n = cv2.GaussianBlur(r.standard_normal((HH, W)).astype(np.float32), (0, 0), s); im += (n / n.std() * a)[..., None] * np.array((1, .98, .9), np.float32)
    fb = np.zeros((HH, W), np.float32)
    for _ in range(420):
        x, y = r.uniform(-40, W), r.uniform(0, HH); th = r.uniform(-.5, .5) + (np.pi / 2 if r.random() < .3 else 0); ln = r.uniform(40, 190); c = r.uniform(-.006, .006); p = []
        for q in range(14): p.append((x, y)); x += np.cos(th) * ln / 14; y += np.sin(th) * ln / 14; th += c * ln / 2
        cv2.polylines(fb, [np.int32(np.array(p) * 8)], False, float(r.uniform(.25, 1)), 1, cv2.LINE_AA, 3)
    fb = cv2.GaussianBlur(fb, (0, 0), .8); im += fb[..., None] * np.array((-16, -18, -24), np.float32); yy, xx = np.mgrid[0:HH, 0:W]; v = ((xx - W / 2) / (W * .9)) ** 2 + ((yy - HH / 2) / (HH * .78)) ** 2; im *= (1 - .07 * np.clip(v, 0, 1))[..., None]; return np.clip(im, 0, 255)
def lattice():
    """대나무 잎 그림자(종이 판에서 천천히 흔들린다)"""
    w, h = W + 400, HH + 400; r = rng(21); m = np.zeros((h, w), np.float32)
    def leaf(x, y, a, l, wd):
        u = np.linspace(0, 1, 18); p = wd * np.sin(np.pi * u ** .72) * (1 - .25 * u); c, n = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); bow = 8 * np.sin(np.pi * u); q = np.array((x, y)) + np.outer(u * l, c) + np.outer(bow, n); pts = np.r_[q + p[:, None] * n, (q - p[:, None] * n)[::-1]]; cv2.fillPoly(m, [np.int32(pts * 8)], 1.0, cv2.LINE_AA, 3)
    def stem(x, y, a, l, k):
        for i in range(k):
            x1, y1 = x + np.cos(a) * l / k, y + np.sin(a) * l / k; cv2.line(m, (int(x), int(y)), (int(x1), int(y1)), 1.0, 5, cv2.LINE_AA)
            for o in r.choice((-1, 1)) * np.array((.35, -.55, .95)): leaf(x1, y1, a + o + r.uniform(-.15, .15), r.uniform(120, 210), r.uniform(11, 17))
            x, y = x1, y1; a += r.uniform(-.12, .12)
    for x, y, a, l, k in ((W + 290, 150, 2.60, 560, 5), (W + 300, 330, 2.85, 420, 4), (W + 60, 150, 2.15, 300, 3)): stem(x, y, a, l, k)
    return np.clip(cv2.GaussianBlur(m, (0, 0), 6.5), 0, 1)
SKY = dict(navy=((9, 14, 28), (22, 36, 62)), green=((7, 17, 17), (18, 46, 44)), wine=((20, 9, 13), (62, 24, 32)), plum=((15, 10, 24), (44, 28, 62)), brown=((18, 13, 9), (58, 40, 24)))
def night(th):
    a, b = (np.array(c, np.float32) for c in SKY[th]); t = np.clip((np.arange(HH) / HH - .25) / .62, 0, 1)[:, None] ** 1.5; im = np.repeat((a + (b - a) * t)[:, None], W, 1); r = rng(4)
    for _ in range(150): x, y = r.uniform(0, W), r.uniform(0, 1500) ** 1; cv2.circle(im, (int(x * 8), int(y * 8)), int(r.uniform(5, 12)), tuple(float(v) for v in (np.array((200, 190, 160)) * r.uniform(.12, .5))), -1, cv2.LINE_AA, 3)
    n = cv2.GaussianBlur(r.standard_normal((HH, W)).astype(np.float32), (0, 0), 1.0); im += (n / n.std() * 1.1)[..., None]; return np.clip(im, 0, 255)
_C = {}
def cache(k, f):
    if k not in _C:
        p = H / f"tmp/bg_{k}.npy"
        if not p.exists(): np.save(p, f().astype(np.float32))
        _C[k] = np.load(p)
    return _C[k]
class BG:
    def __init__(s, th):
        s.p = th == "paper"; s.h = [(np.ascontiguousarray(cache(f"hill{i}", lambda i=i: hills(0)[i][0])[1460:]), i) for i in range(4)]
        if s.p: s.b = cache("paper", paper); s.g = cache("lat", lattice)
        else:
            s.b = cache("night_" + th, lambda: night(th)); yy, xx = np.mgrid[0:HH, 0:W]; cx, cy, R = 886, 158, 52; d = np.hypot(xx - cx, yy - cy); disk = np.clip(R - d, 0, 1); glow = np.exp(-np.clip(d - R, 0, None) / 90); n = cv2.GaussianBlur(rng(9).standard_normal((HH, W)).astype(np.float32), (0, 0), 16); n = n / n.std(); mo = np.array((250, 232, 190), np.float32)
            s.b = s.b + (glow * .30 * (1 - disk))[..., None] * mo; s.b = s.b * (1 - disk[..., None]) + disk[..., None] * mo * (.93 + .035 * np.clip(n, -2, 2))[..., None]
            c = np.array(SKY[th][1], np.float32); s.c = [c * 1.35 + 16, c * .95 + 6, c * .55, np.array(SKY[th][0], np.float32) * .55]
    def at(s, t):
        q = 2 * np.pi * t / TOT; im = s.b.copy()
        for al, i in s.h:
            dx = 80 + (6 + 9 * i) * np.sin(q); a = cv2.warpAffine(al, np.float32([[1, 0, -dx], [0, 1, 0]]), (W, HH - 1460), borderMode=cv2.BORDER_REPLICATE)
            if s.p: a = a * (.10 + .10 * i)
            a = cv2.merge((a, a, a)); g = im[1460:]; c = (74, 78, 78) if s.p else s.c[i]; g *= 1 - a; g += a * np.array(c, np.float32)
        if s.p:
            g = cv2.warpAffine(s.g, np.float32([[1, 0, -200 + 26 * np.sin(q)], [0, 1, -200 + 12 * np.cos(q)]]), (W, 760)); im[:760] *= 1 - cv2.merge((g * .115, g * .125, g * .140))
        return im
# ---------- 글자 ----------
def seal(d, x, y, q):
    d.rounded_rectangle((x, y, x + q, y + q), radius=int(q * .14), fill=(190, 44, 32, 255)); d.text((x + q / 2, y + q / 2 - q * .03), "洪", font=ImageFont.truetype(NS, int(q * .70), index=1), fill=(255, 246, 232), anchor="mm")
def layer(e):
    C = PAPER if e["th"] == "paper" else NIGHT; im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = X1 - X0
    q = 46; seal(d, X0, 138, q); d.text((X0 + q + 16, 138 + q / 2), e.get("tag", "홍책사 책력"), font=F("S", 32), fill=C["mute"], anchor="lm")
    fs = min(fit(e["l1"], "T", 124, w + 20).size, 124); f1 = fit(e["l1"], "T", 122, w + 24); f2 = fit(e["l2"], "T", 122, w + 24); y = 212
    for s, f, c in ((e["l1"], f1, C["ink"]), (e["l2"], f2, C["t2"])): d.text((X0 - 4, y + 66), s, font=f, fill=c, anchor="lm"); y += 136
    top = 504; bot = 1478; d.rectangle((X0, top - 4, X1, top), fill=C["ink"] + (255,)); bx = []; k = e["kind"]
    Y = lambda cy, s, x, n, sz, c, a="lm", mw=900: d.text((x, cy), s, font=fit(s, n, sz, mw), fill=c, anchor=a)
    def line(y): d.rectangle((X0, y - 1, X1, y), fill=C["line"])
    def badge(x, cy, n, r=27):
        d.rounded_rectangle((x - r, cy - r, x + r, cy + r), radius=8, fill=C["acc"] + (255,)); d.text((x, cy), str(n), font=F("K", 38), fill=C["on"], anchor="mm")
    if k in ("grid", "coin"):
        c, n = e["cols"], len(e["cells"]); m = (n + c - 1) // c; rh = (bot - top) // m; cw = w / c
        for i, z in enumerate(e["cells"]):
            r, j = divmod(i, c); a, b = X0 + cw * j, top + rh * r; hi = z[2]; cx, cy = a + cw / 2, b + rh / 2
            gd = e.get("gold"); on = (30, 24, 16) if gd else C["on"]
            if hi: d.rectangle((a + 1, b + 1, a + cw - 2, b + rh - 2), fill=(236, 184, 66, 255) if gd else C["acc"] + (255,))
            o = on if hi else C["ink"]; u = on if hi else C["mute"]; f0 = fit(z[0], e.get("n0", "K"), e["f0"], cw - 18); f1 = fit(z[1], e.get("n1", "B"), e["f1"], cw - 18); g = e.get("gap", 10); tot = f0.size + f1.size * .9 + g; d.text((cx, cy - tot / 2 + f0.size * .5), z[0], font=f0, fill=o if e["f0"] > e["f1"] else u, anchor="mm"); d.text((cx, cy + tot / 2 - f1.size * .45), z[1], font=f1, fill=u if e["f0"] > e["f1"] else o, anchor="mm")
        for r in range(1, m): line(top + rh * r)
        for j in range(1, c): d.rectangle((X0 + cw * j - 1, top, X0 + cw * j, top + rh * m), fill=C["line"])
        bx = [(top + rh * r, rh) for r in range(m)] if n > 24 else [(top + rh * (i // c), rh, X0 + cw * (i % c), X0 + cw * (i % c + 1)) for i in range(n)]
    else:
        rows = e.get("rows") or e["a"]; n = len(rows)
        if e.get("head") or k in ("two", "half"):
            hh = 78
            if k in ("two", "half"):
                mid = (X0 + X1) // 2; d.rectangle((X0, top, mid - 8, top + hh - 6), fill=C["acc"] + (255,)); d.rectangle((mid + 8, top, X1, top + hh - 6), fill=(C["ink"] if e["th"] == "paper" else (78, 96, 122)) + (255,))
                for s, cx, co in ((e["ha"], (X0 + mid - 8) / 2, C["on"]), (e["hb"], (mid + 8 + X1) / 2, (255, 250, 240))): d.text((cx, top + hh / 2 - 3), s, font=fit(s, "K", 50, 400), fill=co, anchor="mm")
            else:
                hh = 56
                for s, x, a in e["head"]: d.text((x, top + hh / 2 + 2), s, font=F("B", 34), fill=C["mute"], anchor=a)
                line(top + hh)
            top += hh
        rh = (bot - top) // n
        for i, r in enumerate(rows):
            y = top + i * rh; cy = y + rh / 2; bx.append((y, rh)); hot = k in ("rank", "rankp", "pairs") and i < 3
            if hot: d.rectangle((X0, y, X1, y + rh), fill=C["tint"])
            if i: line(y)
            if k in ("rank", "rankp", "pairs"):
                badge(X0 + 34, cy, i + 1) if hot else Y(cy, str(i + 1), X0 + 34, "B", 40, C["mute"], "mm")
            if k == "rank":
                Y(cy, r[0], X0 + 84, "T", 58, C["ink"], mw=240)
                for j, z in enumerate(r[1]): Y(cy, z, 486 + 138 * j, "K", 66, C["acc"] if hot else C["num"], "mm")
            elif k == "rankp": Y(cy, r[0], X0 + 84, "T", 56, C["ink"], mw=232); Y(cy, r[1], e.get("x", 412), "B", e.get("s1", 47), C["ink"], mw=X1 - 412)
            elif k == "pairs": Y(cy, r[0], X0 + 84, "T", 50, C["ink"], mw=260); Y(cy, r[1], 430, "B", 44, C["ink"], mw=X1 - 430)
            elif k == "kv":
                x = e.get("x", 380); Y(cy, r[0], X0 + 8, e.get("n0", "T"), e.get("s0", 58), C["t2"] if (r[0][-2:] in ("일 토", "일 일") or r[0][-4:] in ("토요일", " 토요일", " 일요일") or r[0][-3:] == "토요일" or r[0].startswith("5월 5일")) else C["ink"], mw=x - X0 - 24)
                if len(r) > 2 and r[2]: a, b = e.get("s1", 64), e.get("s2", 36); g = min(rh * .25, a * .62); d.text((x, cy - g * .72), r[1], font=fit(r[1], "K", a, X1 - x), fill=C["ink"], anchor="lm"); d.text((x, cy + g * 1.18), r[2], font=fit(r[2], "S", b, X1 - x), fill=C["mute"], anchor="lm")
                else: Y(cy, r[1], x, "K", e.get("s1", 68), C["t2"] if (e.get("red") or ("요일" in r[1] and r[1][-3] in "토일")) else C["ink"], mw=X1 - x)
            elif k == "st":
                v = list(r[1:]); a, b = e.get("s0", 72), e.get("s1", 58); g = rh * .5; f0 = fit(r[0], e.get("n0", "T"), a, w - 20); f1 = fit(v[0], "K", b, w - 20); h3 = e.get("s2", 40) if len(v) > 1 else 0; gp = 20 if rh > 190 else 12; tot = f0.size + gp + f1.size + (gp + h3 if h3 else 0); y0 = cy - tot / 2
                d.text((X0 + 8, y0 + f0.size / 2), r[0], font=f0, fill=C["t2"], anchor="lm"); d.text((X0 + 8, y0 + f0.size + gp + f1.size / 2), v[0], font=f1, fill=C["ink"], anchor="lm")
                if h3: d.text((X0 + 8, y0 + f0.size + 2 * gp + f1.size + h3 / 2), v[1], font=fit(v[1], "S", h3, w - 20), fill=C["mute"], anchor="lm")
            elif k == "kyv": Y(cy, r[0], X0 + 8, "T", 56, C["ink"], mw=240); Y(cy, "  ".join(r[1]), 340, "B", 46, C["mute"], mw=400); Y(cy, r[2], X1 - 8, "K", 66, C["t2"], "rm")
            elif k == "dig":
                Y(cy, r[0], X0 + 40, "K", 70, C["t2"], "mm")
                if len(r) == 2: Y(cy, r[1], X0 + 120, e.get("n1", "T"), e.get("s1", 68), C["ink"], mw=X1 - X0 - 130)
                else: Y(cy, r[1], X0 + 120, "K", 68, C["ink"], mw=220); Y(cy, r[2], 400, "B", 42, C["mute"], mw=X1 - 400)
            elif k == "sw":
                Y(cy, r[0], X0 + 6, "K", 92, C["ink"], mw=190); cx = 352; R = 62; sw(im, cx, cy, R, r[3]); d = ImageDraw.Draw(im); d.text((456, cy - 34), r[1], font=F("T", 78), fill=C["ink"], anchor="lm"); d.text((456, cy + 46), r[2], font=fit(r[2], "B", 40, X1 - 456), fill=C["mute"], anchor="lm")
            elif k == "color": Y(cy, r[0], X0 + 8, "T", 56, C["ink"], mw=250); sw(im, 396, cy, 27, r[2]); d = ImageDraw.Draw(im); Y(cy, r[1], 452, "K", 56, C["ink"], mw=(300 if len(r) > 3 else X1 - 452)); len(r) > 3 and Y(cy, r[3], X1 - 8, "K", 60, C["t2"], "rm")
            elif k == "days":
                Y(cy, r[0], X0 + 8, "T", 54, C["ink"], mw=230)
                if e.get("big"): Y(cy, "  ".join(r[1].split()), 322, "K", 54, C["t2"], mw=350); Y(cy, "  ".join(r[2].split()), 694, "B", 40, C["mute"], mw=X1 - 694)
                elif e.get("small"): Y(cy, "  ".join(r[1].split()), 322, "K", 44, C["t2"], mw=300); Y(cy, "  ".join(r[2].split()), 640, "B", 40, C["mute"], mw=X1 - 640)
                else:
                    for s, x, wd, c, nn in ((r[1], 354, 102, C["t2"], "K"), (r[2], 686, 98, C["mute"], "B")): [Y(cy, z, x + wd * j, nn, 56 if nn == "K" else 48, c, "mm") for j, z in enumerate(s.split())]
            elif k == "md":
                Y(cy, r[0], X0 + 8, "T", 58, C["ink"], mw=240); a, b = r[1].split(); Y(cy, a, 490, "K", 66, C["t2"], "rm"); Y(cy, b, 658, "K", 66, C["t2"], "rm"); Y(cy, r[2], X1 - 8, "B", 54, C["mute"], "rm")
            elif k == "sj":
                e27 = "끝" in r[2]; Y(cy, r[0], X0 + 8, "T", 56, C["ink"], mw=240); Y(cy, "  ".join(r[1]), 322, "B", 42, C["mute"], mw=270); Y(cy, r[2], X1 - 8, "K", 56, C["acc"] if e27 else C["ink"], "rm", mw=330)
            elif k == "two":
                mid = (X0 + X1) // 2
                for x0, x1, z in ((X0 + 8, mid - 20, e["a"][i]), (mid + 22, X1 - 8, e["b"][i])): Y(cy, z[0], x0, "K", 56, C["ink"], mw=250); Y(cy, z[1], x1, "S", 38, C["mute"], "rm", mw=180)
            elif k == "half":
                mid = (X0 + X1) // 2
                for cx, z in (((X0 + mid - 8) / 2, e["a"][i]), ((mid + 8 + X1) / 2, e["b"][i])): d.text((cx, cy - 34), z[0], font=F("T", 62), fill=C["ink"], anchor="mm"); d.text((cx, cy + 36), "  ".join(z[1]), font=F("B", 48), fill=C["mute"], anchor="mm")
            elif k == "age":
                Y(cy, r[0], X0 + 8, "T", 54, C["ink"], mw=230)
                for j, (a, b) in enumerate(r[1]): x = 322 + 160 * j; d.text((x, cy + 5), a, font=F("S", 36), fill=C["mute"], anchor="lm"); d.text((x + 54, cy), str(b), font=F("K", 54), fill=C["t2"], anchor="lm")
            elif k == "gold":
                Y(cy, r[0], X0 + 8, "T", 56, C["ink"], mw=250)
                for j, z in enumerate(r[1]):
                    x = 400 + 122 * j
                    if z == r[2]: d.rounded_rectangle((x - 54, cy - 33, x + 54, cy + 33), radius=10, fill=C["acc"] + (255,))
                    Y(cy, z, x, "K", 58, C["on"] if z == r[2] else C["mute"], "mm")
        if k in ("two",): d.rectangle(((X0 + X1) // 2 - 1, top + 6, (X0 + X1) // 2, top + rh * n), fill=C["line"])
    yb = bx[-1][0] + bx[-1][1]; d.rectangle((X0, yb, X1, yb + 3), fill=C["ink"] + (255,))
    d.text((X0, yb + 50), e["foot"], font=fit(e["foot"], "T", 50, w), fill=C["ink"], anchor="lm"); d.text((X0, yb + 102), e["why"], font=fit(e["why"], "S", 32, w, 22), fill=C["mute"], anchor="lm")
    if e.get("url"): d.text((X0, yb + 146), "내 생일로 무료로 보기  hongchaksa.kr/2027", font=fit("내 생일로 무료로 보기  hongchaksa.kr/2027", "B", 34, w), fill=C["t2"], anchor="lm")
    d.text((X0, yb + (188 if e.get("url") else 144)), "홍책사, 재미와 자기 성찰을 위한 풀이예요", font=F("M", 26), fill=C["mute"], anchor="lm"); return im, bx, yb
def sw(im, cx, cy, R, c):
    s = 4; n = int(R * 2 * s); t = np.zeros((n, n, 4), np.float32); yy, xx = np.mgrid[0:n, 0:n]; a = np.clip(R * s - np.hypot(xx - n / 2, yy - n / 2), 0, 1); wv = 1 + .035 * np.sin(yy * np.pi / (2.2 * s)) + .03 * np.sin(xx * np.pi / (2.2 * s)); sh = 1.06 - .16 * (xx + yy) / (2 * n); t[..., :3] = np.clip(np.array(c, np.float32) * (wv * sh)[..., None], 0, 255); t[..., 3] = a * 255; o = Image.fromarray(t.astype(np.uint8)).resize((n // s, n // s), Image.LANCZOS); im.alpha_composite(o, (int(cx - R), int(cy - R)))
    if min(c) > 215: ImageDraw.Draw(im).ellipse((cx - R, cy - R, cx + R, cy + R), outline=(150, 136, 112, 255), width=2)
def subl(e, yb):
    """끝 3초 동안 제목 자리에 나오는 안내. 아래쪽은 제목과 소개글이 덮어서 쓰지 않는다"""
    m = e.get("nx") or ("내 생일로 보면 또 달라요, 무료" if e.get("site") else {1: "다음 주 순위는 일요일 저녁에", 2: "다음 주 재물운은 수요일 저녁에"}[int(e["sub"])]); m2 = "hongchaksa.kr/2027" if e.get("site") else "구독, 팔로우 해 두세요"
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((X0 - 18, 208, X1 + 30, 486), radius=18, fill=(186, 42, 28, 255))
    d.text(((X0 + X1) / 2 + 6, 288), m, font=fit(m, "T", 66, 800), fill=(255, 248, 236), anchor="mm"); d.text(((X0 + X1) / 2 + 6, 398), m2, font=fit(m2, "K", 88, 800), fill=(255, 224, 150), anchor="mm"); return im
def pre(im): a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, np.repeat(1 - al, 3, 2)
class Scene:
    def __init__(s, e):
        s.e = e; im, s.bx, s.yb = layer(e); s.l = pre(im); s.bg = BG(e["th"]); s.sub = pre(subl(e, s.yb)) if (e.get("sub") or e.get("nx") or e.get("site")) else None; n = len(s.bx); o = list(range(n)); o = o[::-1] if e["kind"] in ("rank", "rankp", "pairs") else o; d = (TOT - .35) / n; d = min(d, .9); s.seq = [(.2 + i * d, .2 + (i + 1) * d, r) for i, r in enumerate(o)]
        if e["th"] != "paper":
            a = np.asarray(im)[204:484, :, 3].astype(np.float32) / 255; s.ta = a
    def frame(s, t, hl=True):
        fr = s.bg.at(t)
        if hl:
            for a, b, r in s.seq:
                if a <= t < b:
                    u = np.clip((t - a) / .16, 0, 1); u = 1 - (1 - u) ** 3; al = min(1, (b - t) / .10); z = s.bx[r]; y, rh = z[:2]; xa, xb = (z[2] + 4, z[3] - 4) if len(z) > 2 else (X0 - 10, X1 + 10); x1 = int(xa + (xb - xa) * u); g = fr[y + 5:y + rh - 5, int(xa):x1]
                    if s.e["th"] == "paper": g[:] = g * (1 - al * np.array((.0, .10, .50), np.float32))
                    else: g[:] = g * (1 - .24 * al) + np.array((232, 190, 104), np.float32) * .24 * al
        p, q = s.l; fr *= q; fr += p
        if s.e["th"] != "paper":  # 제목 글자에만 지나가는 빛
            c = -500 + 2200 * ((t / TOT * 2) % 1); yy, xx = np.mgrid[204:484, 0:W]; w = np.exp(-((xx + (yy - 344) * .5 - c) / 90) ** 2); fr[204:484] += (w * s.ta * 46)[..., None]
        if s.sub is not None:
            a = np.clip((t - 3.9) / .25, 0, 1) * np.clip((6.95 - t) / .15, 0, 1)
            if a > 0: p, q = s.sub; fr = fr * (1 - a * (1 - q)) + p * a
        return np.clip(fr, 0, 255).astype(np.uint8)
def sound(mus, out):
    import soundfile as sf, pyloudnorm as pl; m, sr = sf.read(H.parent / f"270102/tmp/loop_{mus}.wav"); x = np.asarray(m); x = x * 10 ** ((-14.2 - pl.Meter(sr).integrated_loudness(np.tile(x, (2, 1)))) / 20); pk = np.abs(x).max(); sf.write(out, x * min(1, 10 ** (-1.8 / 20) / pk), sr, subtype="PCM_24"); return out
def build(k, e):
    s = Scene(e); a = sound(e.get("mus", "A"), H / f"tmp/{k}.wav"); out = H / f"pub/{k}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for f in range(int(TOT * FPS)): p.stdin.write(s.frame(f / FPS).tobytes())
    p.stdin.close(); p.wait(); Image.fromarray(s.frame(0, False)).save(H / f"pub/{k}_cover.jpg", quality=93); print("OK", k, flush=True)

if __name__ == "__main__":
    from data14 import T, U
    T = {**T, **U}
    ids = [k for k in T if not sys.argv[2:] or any(k.startswith(a) for a in sys.argv[2:])]
    if sys.argv[1] == "still":
        im = [Image.fromarray(Scene(T[k]).frame(1.0, False)).resize((405, 720), Image.LANCZOS) for k in ids]; c = 9
        for s in range(0, len(im), 27):
            q = im[s:s + 27]; o = Image.new("RGB", (c * 411, (len(q) + c - 1) // c * 726), "white"); [o.paste(x, (i % c * 411, i // c * 726)) for i, x in enumerate(q)]; o.save(f"/home/claude/wk3/all_{s // 27}.jpg", quality=90)
    else:
        for k in ids:
            if (H / f"pub/{k}_cover.jpg").exists() and "-f" not in sys.argv: continue
            build(k, T[k])
