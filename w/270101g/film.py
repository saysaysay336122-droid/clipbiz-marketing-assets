"""2027년이 보낸 선물(홍책사). 양모 펠트 아기 양이 상자에서 터져 나와 집집마다 선물을 놓고, 마지막 하나를 보는 사람에게 건넨다.
사진은 구글 플로우, 움직임과 카메라는 이 코드가 만든다."""
import sys, subprocess, pathlib, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS = 1080, 1920, 30
# 때
BT = .44; POP, TILT, SKY, SHO = 1.72, 1.72 + 5.25 * BT, 1.72 + 6 * BT, 1.72 + 12 * BT; OLD = SHO + 7 * BT; TWO, END = OLD + 1.45, OLD + 3.45; GIVE = END + 1.10; WHO = GIVE + 1.80; E = WHO + 2.50
SH = (SHO + BT, SHO + 3 * BT, SHO + 5 * BT)
def L(n): return cv2.imread(str(H / f"src/{n}.jpg"))[:, :, ::-1].copy()
P = {k: L(k) for k in ("s0", "s1", "p2", "p3", "s4c", "p4", "s5", "p5", "s5b", "s6", "p6", "s6b", "s6c", "s6d")}
def pyr(im):
    im = im.astype(np.float32); im[..., :3] *= im[..., 3:] / 255; out = [im]
    while min(out[-1].shape[:2]) > 60: out.append(cv2.pyrDown(out[-1]))
    return out
SP = {p.stem: pyr(np.asarray(Image.open(p))) for p in (H / "spr").glob("*.png") if p.stem[:2] in ("fa", "fb", "ba", "li") or p.stem in ("d0", "d1", "d2", "po")}
def put(fr, name, cx, cy, s, rot=0., flip=False, sx=1., sy=1., al=1., ay=.5, blur=0.):
    """그림 가운데(세로는 ay 지점)를 cx, cy에 놓는다"""
    P_ = SP[name]; k = 0
    while s * 2 ** k < .5 and k + 1 < len(P_): k += 1
    im = P_[k]; h, w = im.shape[:2]; q = s * P_[0].shape[1] / w
    if blur > .6: im = cv2.GaussianBlur(cv2.copyMakeBorder(im, 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), blur / q); ay = (ay * h + 40) / (h + 80); h, w = im.shape[:2]
    c, n = np.cos(rot), np.sin(rot); A = np.array([[c, -n], [n, c]]) @ np.diag([q * sx * (-1 if flip else 1), q * sy]); o = A @ np.array([w / 2, h * ay]); M = np.hstack([A, [[cx - o[0]], [cy - o[1]]]])
    C = (A @ np.array([[0, w, w, 0], [0, 0, h, h]], float)).T + M[:, 2]; x0, y0 = np.floor(C.min(0)).astype(int); x1, y1 = np.ceil(C.max(0)).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(HH, y1)
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] -= (x0, y0); g = cv2.warpAffine(im, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR) * al; r = fr[y0:y1, x0:x1]; r *= 1 - g[..., 3:] / 255; r += g[..., :3]
def plate(im, z=1., cx=.5, cy=.5, dy=0.):
    """z배로 당긴다. cx, cy는 남는 여백을 나누는 비율(1이면 오른쪽 아래를 지킨다)"""
    h, w = im.shape[:2]; k = W / w * z; k = max(k, HH / h * z); M = np.array([[k, 0, -(w * k - W) * cx], [0, k, -(h * k - HH) * cy + dy]], np.float32); return cv2.warpAffine(im, M, (W, HH), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), M
out = lambda u, p=3: 1 - (1 - np.clip(u, 0, 1)) ** p
io = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
def back(u, k=1.9): u = np.clip(u, 0, 1) - 1; return 1 + (k + 1) * u ** 3 + k * u ** 2
rg = np.random.default_rng(27)
# ---------- 양 떼: 상자에서 나와 하늘까지 이어진다 ----------
MX, MY = 546, 1275
def flock():
    A = [dict(x=545, y=1020, s=.86, k=4, flip=False, t=.10, sky=True, sx=610, sy=820)]
    def far(x, y, r): return all((x - a["x"]) ** 2 + ((y - a["y"]) * .9) ** 2 > (r + a["s"] * 300) ** 2 for a in A)
    for n, lo, hi in ((5, .40, .50), (9, .25, .32), (13, .13, .19)):
        c = 0
        for _ in range(9000):
            s = rg.uniform(lo, hi); x, y = rg.uniform(60, 1020), rg.uniform(120, 1330)
            if 200 < y < 480 and 120 < x < 960 and s > .2: continue
            if far(x, y, s * 300):
                A.append(dict(x=x, y=y, s=s, k=int(rg.integers(6)), flip=bool(rg.integers(2)), t=float(rg.uniform(0, .5)), sky=bool(rg.random() < .62 or s > .39))); c += 1
                if c == n: break
    for a in A: a.update(ph=float(rg.uniform(0, 6.28)), w=float(rg.uniform(1.5, 2.6)), r=float(rg.uniform(-.25, .25)), op=float(rg.uniform(.05, .55)), sx=a.get("sx", a["x"]), sy=a.get("sy", a["y"]))
    A[0]["r"] = .02; A[0]["op"] = .12; return sorted(A, key=lambda a: a["s"])
FL = flock(); ST = max(FL, key=lambda a: a["s"]); BAL = {0: 0, 1: 1, 2: 2, 3: 3, 4: 0, 5: 1}
HERO = [dict(k=3, flip=True, t=.0, x=-420, y=700, s=2.1, r=-.5), dict(k=5, flip=False, t=.05, x=1500, y=560, s=2.0, r=.5), dict(k=2, flip=False, t=.13, x=1420, y=1750, s=2.3, r=.35), dict(k=1, flip=True, t=.2, x=-380, y=1700, s=2.2, r=-.35)]
pose = lambda t, ph, f=7.: "fa" if np.sin(2 * np.pi * f / 2 * t + ph) > -.1 else "fb"
STAR = [(rg.uniform(-1, 1), rg.uniform(.35, 1.25), rg.uniform(0, .5), rg.uniform(5, 17), rg.uniform(0, 6.3), rg.uniform(3, 9), rg.choice(3)) for _ in range(95)]
def star(fr, x, y, r, a, c, al=1.):
    p = np.array([[x + np.cos(a + i * np.pi / 5) * r * (1 if i % 2 == 0 else .46), y + np.sin(a + i * np.pi / 5) * r * (1 if i % 2 == 0 else .46)] for i in range(10)]); cv2.fillPoly(fr, [np.round(p * 16).astype(np.int32)], c, cv2.LINE_AA, 4)
GOLD = [(244, 190, 74), (255, 216, 120), (214, 150, 46)]
GL = {}
def glow(fr, x, y, r, c, a):
    r = int(max(2, r))
    if r not in GL: g = np.mgrid[-r:r + 1, -r:r + 1]; GL[r] = np.clip(1 - np.sqrt((g ** 2).sum(0)) / r, 0, 1)[..., None] ** 2.2
    x, y = int(x), int(y); x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + r + 1), min(HH, y + r + 1)
    if x1 <= x0 or y1 <= y0: return
    g = GL[r][y0 - y + r:y1 - y + r, x0 - x + r:x1 - x + r] * a; q = fr[y0:y1, x0:x1]; q += (np.array(c, np.float32) - q) * g
def burst(t):
    d = t - POP; z = 1 + .42 * (1 - out(d / .55, 3)); off = HH * io((t - TILT) / (SKY - TILT)) if t > TILT else 0
    fr, M = plate(P["p2"], z, .64 + .2 * (z < 1.01), .80, off)
    if off: sk, _ = plate(P["p3"], 1.0, .5, 1., off - HH); q = int(round(off)); fr[:q] = sk[:q]
    mx, my = M @ np.array([MX / W * P["p2"].shape[1], MY / W * P["p2"].shape[1], 1]); b = M[0, 0] * P["p2"].shape[1] / W
    if d < .5: glow(fr, mx, my - 40, 900, (255, 246, 214), .95 * np.exp(-d * 9)); 
    glow(fr, mx, my, 420 * b, (255, 236, 170), .55 * np.exp(-d * 1.1))
    def lamb(a, young):
        g = d - a["t"]
        if g <= 0 or (g < .11) != young: return
        u = out(g / .62, 3); ov = back(g / .6, 1.3); x = mx + (a["x"] - mx) * u; y = my + (a["y"] - my) * ov; s = (.10 + (a["s"] - .10) * u) * b; w = np.sin(a["w"] * t + a["ph"]); hop = (d - a["t"] - .6) * 16 if g > .6 else 0
        if off and not a["sky"]: y += off * (.55 + .5 * a["s"])
        elif off: y += 70 * np.sin(np.pi * io((t - TILT) / (SKY - TILT)))
        v = io((d - 1.10) / .62) if a is ST else 0; y -= 150 * np.sin(np.pi * v) if a is ST else 0; put(fr, f"{pose(t, a['ph'])}{a['k']}", x + w * 9 * u, y - hop + np.cos(a["w"] * 1.3 * t + a["ph"]) * 10 * u, s, a["r"] * u + 6.2832 * v + (1 - u) * 2.4 * np.sign(a["r"] + .01) + w * .07, a["flip"], sy=1 + .25 * (1 - u))
    for a in FL: lamb(a, True)
    h0, h1, w0, w1 = 1327, 1562, 322, 779; k = P["p2"].shape[1] / W; A, B = (M @ np.array([[w0 * k, w1 * k], [h0 * k, h1 * k], [1, 1]])).T; x0, y0, x1, y1 = [int(v) for v in (*A, *B)]  # 상자 앞면이 양을 가린다
    if off == 0 and y1 > y0: pl, _ = plate(P["p2"], z, .64 + .2 * (z < 1.01), .80, off); fr[max(0, y0):min(HH, y1), max(0, x0):min(W, x1)] = pl[max(0, y0):min(HH, y1), max(0, x0):min(W, x1)]
    if d < 1.0:  # 뚜껑이 돌며 날아간다
        u = d / .62; put(fr, "lid", mx + 330 * u + 120 * u * u, my - 240 * b - 1500 * u + 640 * u * u, (.60 + .9 * u) * b, -.55 + 3.4 * u, blur=3 * u)
    for a in FL: lamb(a, False)
    for a in HERO:
        g = d - a["t"]
        if 0 < g < .8: u = (g / .55) ** 1.25; put(fr, f"{pose(t, a['k'])}{a['k']}", mx + (a["x"] - mx) * u, my + (a["y"] - my) * u - 260 * np.sin(np.pi * min(u, 1)), .10 + a["s"] * u ** 1.5, a["r"] * u * 1.6, a["flip"], blur=5 * u)
    for vx, vy, dl, r, ph, w, c in STAR:
        g = d - dl * .6
        if 0 < g < 2.4:
            x = mx + vx * 760 * out(g / 1.1, 2); y = my - vy * 1350 * out(g / .9, 2.4) + 250 * g * g + off; al = np.clip((2.3 - g) / .6, 0, 1)
            if r > 9: star(fr, x, y, r * (.5 + .5 * abs(np.cos(w * g + ph))) * al + 1, ph + w * g * .4, GOLD[c])
            else: glow(fr, x, y, r * 2.6, (255, 240, 190), .9 * al * (.6 + .4 * np.sin(w * 3 * g + ph)))
    return fr
def sky(t):
    d = t - SKY; u = d / (SHO - SKY); z = 1 + .16 * io(u); fr, _ = plate(P["p3"], z, .72, .96)
    for i, a in enumerate([f for f in FL if f["sky"]]):
        o = d - a["op"]; w = np.sin(a["w"] * .9 * t + a["ph"]); y0 = a["y"] - (TILT - POP - a["t"] - .6) * 16 - (min(t, SKY + a["op"]) - TILT) * 16; x, y, s = a["x"], y0, a["s"]
        if o <= 0: put(fr, f"{pose(t, a['ph'])}{a['k']}", x + np.sin(a["w"] * t + a["ph"]) * 9, y + np.cos(a["w"] * 1.3 * t + a["ph"]) * 10, s, a["r"] + np.sin(a["w"] * t + a["ph"]) * .07, a["flip"]); continue
        e = back(o / .32, 3.2); fall = -34 * np.sin(np.pi * np.clip(o / .5, 0, 1)) * (1 + s) + np.maximum(0, o - .35) ** 1.25 * (120 + 430 * s); q = s * (1 + (.10 * u if s > .3 else -.10 * u)); x += (x - 600) * .12 * u * (1 if s > .3 else -.4) + w * 26 * s * min(1, o)
        n = f"ba{BAL[a['k']]}"; put(fr, n, x, y + fall, q, w * .10 * min(1, o * 2), a["flip"], sx=.55 + .45 * e, sy=.72 + .28 * e, ay=.77)
        if o < .35: [glow(fr, x + np.cos(j * 1.05 + i) * 260 * s * out(o / .35), y + fall - 420 * s + np.sin(j * 1.05 + i) * 200 * s * out(o / .35), 60 * s + 8, (255, 255, 255), .8 * (1 - o / .35)) for j in range(6)]
    return fr
TG = ((223, 1290, 2, -1), (600, 1150, 1, 1), (845, 1196, 3, 1))
def shoes(t):
    d = t - SHO; im = P["p4"].copy(); R = ((0, 1640, 545, 2150), (545, 1440, 1020, 1800), (1020, 1500, 1420, 1880)); B = ((0, 1690, 520, 2130), (560, 1480, 1000, 1790), (1060, 1540, 1380, 1850)); pop = []
    for i, (q, b) in enumerate(zip(SH, B)):
        g = t - q
        if g >= .24: x0, y0, x1, y1 = R[i]; im[y0:y1, x0:x1] = P["s4c"][y0:y1, x0:x1]
        elif g > 0: pop.append((i, g, b))
    z = 1.015 + .11 * io(d / (OLD - SHO)) + sum(.014 * np.exp(-(t - q) * 12) for q in SH if t >= q); fr, M = plate(im, z, .55, .93); k = M[0, 0]; zz = k * P["p4"].shape[1] / W
    for i, g, b in pop: e = back(g / .24, 2.6); x, y = M @ np.array([(b[0] + b[2]) / 2, b[1] + (b[3] - b[1]) * .93, 1]); put(fr, f"d{i}", x, y, k, 0, False, sx=.5 + .5 * e, sy=max(.05, e), ay=.93)
    for i, (q, b, (tx, ty, bk, dr)) in enumerate(zip(SH, B, TG)):
        g = t - q; x, y = M @ np.array([tx * P["p4"].shape[1] / W, ty * P["p4"].shape[1] / W, 1]); s0 = .36 * zz
        if -.62 < g <= 0: u = -g / .62; put(fr, f"ba{bk}", x + dr * 120 * u * u + np.sin(u * 7 + i) * 16 * u, y - (y + 420) * u ** 1.05, s0, np.sin(u * 7 + i) * .09, ay=.77)
        if 0 < g < 1.1: put(fr, "po", x + np.sin(g * 4 + i) * 34 * g, y - 650 * s0 - 1150 * g ** 1.35, s0, np.sin(g * 5 + i) * .12)
        if 0 < g < .7: [star(fr, x + np.cos(j * .9 + i) * (90 + 190 * out(g / .5)), y - 30 + np.sin(j * .9 + i) * (70 + 170 * out(g / .5)) + 160 * g * g, 15 * (1 - g / .7) + 1, j + g * 5, GOLD[j % 3]) for j in range(8)]
    return dust(fr, t, .5)
DU = [(rg.uniform(0, W), rg.uniform(0, HH), rg.uniform(5, 15), rg.uniform(10, 34), rg.uniform(0, 6.28)) for _ in range(34)]
def dust(fr, t, a, c=(255, 244, 214), snow=False):
    for x, y, r, v, ph in DU: yy = (y + (v * 3.2 if snow else -v) * t) % (HH + 40) - 20; glow(fr, (x + np.sin(t * .8 + ph) * 30) % W, yy, r * (1.25 if snow else 1), c, a * (.75 if snow else .35 + .35 * np.sin(t * 1.7 + ph)))
    return fr
def hopin(t, t0, dur, n):
    u = np.clip((t - t0) / dur, 0, 1); j = u * n; return u, abs(np.sin(np.pi * j)) * (1 - .35 * u), (1 - .10 * np.exp(-((j % 1) * 9) ** 2)) if 0 < u < 1 else 1
WIPE = [(TWO + .95, "s5b"), (TWO + 1.20, "s5"), (TWO + 1.42, "s5b")]
def old(t):
    d = t - OLD; z = 1.02 + .13 * io(d / (END - OLD)); land = TWO; n = "p5"
    if t >= land: n = "s5"
    for a, k_ in WIPE:
        if t >= a: n = k_
    z += .010 * np.exp(-(t - land) * 10) if t >= land else 0; fr, M = plate(P[n], z, .5, .90); q = P["p5"].shape[1] / W; zz = M[0, 0] * q
    for nm, fx_, fy, s, x0, dl, ph in ((0, 281, 1508, .50, -330, 0., 0.), (1, 875, 1508, .50, 1410, .10, 1.5)):
        g = t - (land - .72 + dl)
        if 0 < g and t < land:
            u, h, sq = hopin(t, land - .72 + dl, .72 - dl, 3); x, y = M @ np.array([(x0 + (fx_ - x0) * u) * q, fy * q, 1]); put(fr, f"{'fa' if int(u * 6) % 2 == 0 else 'fb'}{nm}", x, y - h * 120, s * zz, (.10 if nm == 0 else -.10) * np.cos(u * 9), sx=2 - sq, sy=sq, ay=.97)
    if 0 < t - land < .6: g = t - land; [star(fr, 578 + np.cos(j * .8 + .4) * (150 + 300 * out(g / .5)), 1215 + np.sin(j * .8 + .4) * (90 + 210 * out(g / .5)) + 130 * g * g, 15 * (1 - g / .6) + 1, j + g * 4, GOLD[j % 3]) for j in range(9)]
    glow(fr, 560, 1260, 780, (255, 212, 146), .08 + .20 * io((t - land) / .7)); return dust(fr, t, .55)
LAND = GIVE - .28
def give(t):
    d = t - END; z = 1.0 + .06 * io(d / 6); g6 = t - GIVE; gw = t - WHO; n = "p6" if t < LAND else "s6" if g6 < 0 else "s6b" if gw < 0 else "s6c" if gw < .42 or .95 < gw < 1.12 or 1.75 < gw < 1.90 else "s6d"
    for a, v in ((LAND, .012), (GIVE, .040), (WHO, .020), (WHO + .42, .010)): z += v * np.exp(-(t - a) * 8) * np.cos((t - a) * 20) if t >= a else 0
    fr, M = plate(P[n], z, .56, .86); q = P["p6"].shape[1] / W; zz = M[0, 0] * q
    if t < LAND:
        for nm, x0, x1, y1, s1, dl in ((1, 860, 782, 1482, .70, .10), (0, 660, 508, 1562, .93, .0)):
            u, h, sq = hopin(t, END + dl * .6, LAND - END - dl * .6, 4); e = u ** 1.5; s = .10 + (s1 - .10) * e; x, y = M @ np.array([(x0 + (x1 - x0) * u) * q, (1190 + (y1 - 1190) * e) * q, 1]); put(fr, f"{'fa' if int(u * 8) % 2 == 0 else 'fb'}{nm}", x, y - h * 230 * s, s * zz, (.09 if nm == 0 else -.09) * np.cos(u * 12.5), sx=2 - sq, sy=sq, ay=.97)
            c = (u * 4) % 1
            if .0 < u < 1 and c < .5 and u > .2: [glow(fr, x + np.cos(j * 1.1) * 240 * s * (c + .3), y - abs(np.sin(j * 1.9)) * 130 * s * (c + .2), 70 * s + 6, (255, 255, 255), .8 * (1 - c * 2)) for j in range(7)]
    if 0 < t - LAND < .5: g = t - LAND; [glow(fr, 590 + np.cos(j * .6) * (230 + 330 * out(g / .5)), 1560 - abs(np.sin(j * 1.7)) * 210 * out(g / .4) + 330 * g * g, 34, (255, 255, 255), .85 * (1 - g / .5)) for j in range(16)]
    if 0 < g6 < 1.3: [star(fr, 505 + np.cos(j * .7) * (230 + 240 * out(g6 / .8)), 1230 + np.sin(j * .7) * (230 + 270 * out(g6 / .8)) + 90 * g6 * g6, 18 * (1 - g6 / 1.3) + 1, j + g6 * 3, GOLD[j % 3]) for j in range(9)]
    if 0 < gw - .42 < 1.2: g = gw - .42; [star(fr, 790 + np.cos(j * .8 + .3) * (150 + 170 * out(g / .8)), 1260 + np.sin(j * .8 + .3) * (160 + 180 * out(g / .8)) + 90 * g * g, 15 * (1 - g / 1.2) + 1, j + g * 3, GOLD[j % 3]) for j in range(8)]
    return dust(fr, t, .8, (255, 255, 255), True)
BOX = None
def box(t):
    """상자가 덜컹거리고 뚜껑이 들썩인다"""
    k = .0; on = [(.42, .55), (.78, .95), (1.10, 1.52)]; im = P["s1"] if any(a <= t < b for a, b in on) else P["s0"]; im = im.astype(np.float32); h, w = im.shape[:2]
    am = 26 * max(0, np.sin(np.pi * np.clip((t - .08) / .30, 0, 1))) + sum(22 * np.exp(-(t - a) * 9) for a, _ in on if t >= a); dy = sum(34 * np.exp(-(t - a) * 10) * abs(np.cos((t - a) * 24)) for a, _ in on if t >= a); sq = .075 * np.sin(np.pi * np.clip((t - 1.50) / .22, 0, 1) ** .8) if t > 1.5 else 0
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); up = np.clip((2175 - Y) / 1050, 0, 1); wn = np.clip((np.minimum(X - 150, 1420 - X)) / 170, 0, 1) * np.clip((Y - 760) / 260, 0, 1) * (Y < 2175); wn = wn * wn * (3 - 2 * wn)
    mx = X - wn * up * am * np.sin(t * 46); my = Y + wn * (up * dy - up * 1050 * sq / (1 - sq) if sq else up * dy); im = cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return plate(im, 1.0 + .09 * io(t / POP), .55, .84)[0]
# ---------- 글자 ----------
JUA = str(H / "Jua-Regular.ttf"); RED, BRN, WHT, CRM, YEL = (186, 34, 44), (92, 52, 28), (255, 255, 255), (255, 248, 232), (255, 222, 110)
def word(t, size, fill, line):
    f = ImageFont.truetype(JUA, size); s = int(size * .10); b = f.getbbox(t, stroke_width=s); p = 30; im = Image.new("RGBA", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); o = (p - b[0], p - b[1]); ImageDraw.Draw(im).text((o[0], o[1] + size * .05), t, font=f, fill=line + (120,), stroke_width=s, stroke_fill=line + (120,)); im = im.filter(ImageFilter.GaussianBlur(size * .05)); ImageDraw.Draw(im).text(o, t, font=f, fill=fill + (255,), stroke_width=s, stroke_fill=line + (255,)); return im
# 시작, 끝, 글, 크기, 가로, 세로, 글자색, 테두리
TX = [(0, POP - .03, "2027년이 보낸", 112, 540, 262, WHT, RED), (0, POP - .03, "선물이 왔어요", 136, 540, 410, YEL, RED),
      (POP + .10, TILT + .05, "새해 복", 168, 540, 250, WHT, RED), (POP + .28, TILT + .05, "터졌어요", 168, 540, 430, YEL, RED),
      (SKY + .22, SHO, "집집마다", 132, 540, 262, WHT, RED), (SKY + .22, SHO, "배달 갑니다", 148, 540, 418, WHT, RED),
      (SH[0], OLD, "엄마 거", 118, 222, 1075, WHT, BRN), (SH[1], OLD, "막내 거", 118, 585, 862, WHT, BRN), (SH[2], OLD, "할머니 거", 118, 815, 992, WHT, BRN),
      (OLD + .15, TWO - .02, "제일 늦게 온", 118, 540, 262, WHT, BRN), (OLD + .15, TWO - .02, "신발에는", 118, 540, 400, WHT, BRN), (TWO + .05, END, "선물이 두 개", 146, 540, 330, YEL, BRN),
      (GIVE + .02, WHO - .05, "이건", 128, 540, 262, WHT, RED), (GIVE + .02, WHO - .05, "당신 거예요", 148, 540, 418, YEL, RED), (WHO, E, "하나 더 있는데", 124, 540, 262, WHT, RED), (WHO + .42, E, "누구 드릴까요?", 138, 540, 414, YEL, RED)]
IM = [word(t, s, c, l) for _, _, t, s, _, _, c, l in TX]
def text(fr, t):
    im = None
    for (a, b, _, _, x, y, *_), g in zip(TX, IM):
        if a <= t + 1e-6 < b:
            if im is None: im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).convert("RGBA")
            d = t - a; k = 1 if a == 0 else 1 - .5 * np.exp(-d * 15) * np.cos(d * 17); q = g if abs(k - 1) < .004 else g.resize((max(2, int(g.width * k)), max(2, int(g.height * k))), Image.LANCZOS); im.alpha_composite(q, (int(np.clip(x - q.width / 2, 0, W - q.width)), int(y - q.height / 2)))
    return fr if im is None else np.asarray(im.convert("RGB")).astype(np.float32)
def scene(t): return box(t) if t < POP else burst(t) if t < SKY else sky(t) if t < SHO else shoes(t) if t < OLD else old(t) if t < END else give(t)
def frame(t):
    n = 12 if POP <= t < POP + .34 or TILT - .03 < t < SKY else 9 if POP <= t < POP + .95 else 4 if POP + 1.1 < t < POP + 1.72 else 2 if t < POP or SKY < t < SKY + .6 else 1; lim = [b for b in (POP, SKY, SHO, OLD, END, E) if b > t + 1e-6][0]
    sh = .28 if n == 4 else .7; fr = sum(scene(min(t + i / n / FPS * sh, lim - 1e-4)) for i in range(n)) / n; return np.clip(text(fr, t), 0, 255).astype(np.uint8)
if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2].split(",")]; c = min(8, len(ts)); g = Image.new("RGB", (c * 270, ((len(ts) + c - 1) // c) * 480))
        for i, t in enumerate(ts): g.paste(Image.fromarray(frame(t)).resize((268, 477), Image.LANCZOS), ((i % c) * 270, i // c * 480))
        g.save(H / "tmp/fs.jpg", quality=90)
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
