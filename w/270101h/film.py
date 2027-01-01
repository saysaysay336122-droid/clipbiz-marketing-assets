"""양의 해라더니 진짜 양이 왔어요(홍책사, 2027). 빨간 털의 아기 양 한 마리가 복주머니를 들고 와서 안 간다.
사진은 구글 플로우(같은 장면의 두 동작), 움직임과 카메라는 이 코드."""
import sys, subprocess, pathlib, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS = 1080, 1920, 30; B = .45
A2, DOOR = 1.0, 2.1; SOFA = DOOR + 4 * B; SOFA2 = SOFA + 2.5 * B; FR = SOFA + 5 * B; FR2 = FR + 2 * B; BATH = FR + 4 * B; BATH2 = BATH + 3 * B; BED = BATH + 5 * B; ASK = BED + 4 * B; WAKE = ASK + 3 * B; E = WAKE + 2.95
CUTS = [0, DOOR, SOFA, FR, BATH, BED, E]
def L(n): return cv2.resize(cv2.imread(str(H / f"src/{n}.jpg"))[:, :, ::-1], (1188, 2112), interpolation=cv2.INTER_AREA)
P = {n: L(n) for n in ("a1", "a2", "b1", "c1", "c2", "d1", "d2", "e1", "e2", "f1", "f2")}
# 두 동작 사이를 네 칸으로 잇는다
def tween(a, b, n=4):
    s = 3; g = [cv2.cvtColor(cv2.resize(P[k], None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for k in (a, b)]; d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f, r = d.calc(g[0], g[1], None), d.calc(g[1], g[0], None); h, w = P[a].shape[:2]; f, r = [cv2.GaussianBlur(cv2.resize(x, (w, h)), (0, 0), 7) * s for x in (f, r)]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); o = []
    for i in range(1, n + 1):
        u = i / (n + 1); u = u * u * (3 - 2 * u); p = cv2.remap(P[a], X - f[..., 0] * u, Y - f[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = cv2.remap(P[b], X - r[..., 0] * (1 - u), Y - r[..., 1] * (1 - u), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); o.append(cv2.addWeighted(p, 1 - u, q, u, 0))
    return o
TW = {k: tween(*k) for k in (("a1", "a2"), ("c1", "c2"), ("d1", "d2"), ("e1", "e2"))}; TW[("f1", "f2")] = tween("f1", "f2", 2)
def pose(t, a, b, at):
    i = int(round((t - at) * FPS)); T = TW[(a, b)]; return P[a] if i < 0 else T[i] if i < len(T) else P[b]
XX, YY = np.meshgrid(np.arange(1188, dtype=np.float32), np.arange(2112, dtype=np.float32))
def warp(im, cx, cy, rx, ry, dx, dy):
    """둥근 자리만 살짝 민다(숨, 엉덩이, 오리)"""
    w = np.clip(1 - ((XX - cx) / rx) ** 2 - ((YY - cy) / ry) ** 2, 0, 1); w = w * w * (3 - 2 * w); return cv2.remap(im, (XX - w * dx).astype(np.float32), (YY - w * dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def cam(im, z, cx=.5, cy=.9, dx=0, dy=0):
    k = W / 1188 * z; M = np.array([[k, 0, -(1188 * k - W) * cx + dx], [0, k, -(2112 * k - HH) * cy + dy]], np.float32); return cv2.warpAffine(im, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), M
io = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
punch = lambda d, a=.05: a * (1 - np.exp(-d * 16)) if d > 0 else 0
def glow(fr, x, y, r, c, a):
    r = int(r); x, y = int(x), int(y); x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + r + 1), min(HH, y + r + 1)
    if x1 <= x0 or y1 <= y0: return
    g = np.mgrid[y0 - y:y1 - y, x0 - x:x1 - x]; g = (np.clip(1 - np.sqrt((g ** 2).sum(0)) / r, 0, 1) ** 2)[..., None] * a; q = fr[y0:y1, x0:x1]; q += (np.array(c, np.float32) - q) * g
def coin(R, ph):
    S = 3; r = R * S; im = Image.new("RGBA", (2 * r + 8, 2 * r + 8)); d = ImageDraw.Draw(im); o = r + 4; d.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=(104, 74, 30, 255)); d.ellipse((4 + r * .06, 4 + r * .02, 2 * r + 2, 2 * r + 1), fill=(190, 150, 78, 255)); d.ellipse((4 + r * .2, 4 + r * .2, 4 + 1.8 * r, 4 + 1.8 * r), fill=(146, 108, 48, 255)); d.ellipse((4 + r * .24, 4 + r * .26, 4 + 1.8 * r, 4 + 1.8 * r), fill=(172, 132, 64, 255)); q = r * .27; d.rectangle((o - q - 3, o - q - 3, o + q + 3, o + q + 3), fill=(110, 76, 24, 255)); d.rectangle((o - q, o - q, o + q, o + q), fill=(0, 0, 0, 0)); w = max(3, int((2 * R + 3) * abs(np.cos(ph)))); return im.resize((w, 2 * R + 3), Image.LANCZOS).rotate(np.degrees(ph) * .6, expand=True, resample=Image.BICUBIC)
DROP = [(DOOR + .34, -8, 560, 1712), (DOOR + .60, 14, 600, 1742), (DOOR + .82, -22, 486, 1735), (DOOR + 1.02, 6, 640, 1716), (DOOR + 1.18, -4, 520, 1768), (DOOR + 1.32, 20, 575, 1780)]
def paste(fr, im, cx, cy):
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    if x < 0 or y < 0 or x + w > W or y + h > HH: return
    r = fr[y:y + h, x:x + w]; k = a[..., 3:] / 255; r += (a[..., :3] - r) * k
def scene(t):
    if t < DOOR:
        im = pose(t, "a1", "a2", A2); d = t; s = np.exp(-d * 5) * 10; fr, _ = cam(im, 1.02 + .05 * io(d / DOOR) + punch(t - A2, .03), .6, .8, np.sin(t * 2.1) * 3 + np.sin(t * 50) * s * .5, np.cos(t * 1.7) * 3 + np.cos(t * 43) * s); return fr
    if t < SOFA:
        d = t - DOOR; fr, M = cam(P["b1"], 1.0 + .06 * io(d / 1.8) + .10 * np.exp(-d * 9), .55, .92); k = M[0, 0] / (W / 1188)
        for i, (q, vx, x1, y1) in enumerate(DROP):
            g = t - q
            if g > 0:
                x0, y0 = 500, 1420; T_ = .26; u = min(g / T_, 1); hop = 0
                if g > T_: v = (g - T_) / .22; hop = 46 * max(0, 4 * v * (1 - v)) if v < 1 else 0
                x = x0 + (x1 - x0) * min(1, g / (T_ + .22)); y = y0 + (y1 - y0) * u * u - hop; ph = g * 17 + i if g < T_ + .22 else 1.15; px, py = (x - W * .55) * k + W * .55, (y - HH * .92) * k + HH * .92; paste(fr, coin(21, ph), px, py)
        return fr
    if t < FR:
        im = pose(t, "c1", "c2", SOFA2); d = t - SOFA; g = t - SOFA2
        if g < 0: im = warp(im, 300, 1190, 120, 110, 0, 9 * max(0, np.sin(d * 15)))  # 리모컨 누르는 발
        fr, _ = cam(im, 1.0 + .03 * io(d / 1.2) + punch(g, .19), .38, .80); f = (.5 + .5 * np.sin(t * 13) * np.sin(t * 7.3)) * (1 if g < 0 else .5); x = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]; fr *= 1 - .10 * x * (1 - f); fr += np.array([6, 14, 30], np.float32) * x * f; return fr
    if t < BATH:
        im = pose(t, "d1", "d2", FR2); d = t - FR; g = t - FR2
        if g < 0: im = warp(im, 790, 1500, 210, 300, 17 * np.sin(d * 19) * min(1, d * 6), 0)  # 씰룩씰룩
        else: im = warp(im, 520, 1120, 90, 70, 0, 5 * np.sin(g * 24))                        # 상추 오물오물
        fr, _ = cam(im, 1.0 + .03 * io(d / 1) + punch(g, .24), .50, .66); return fr
    if t < BED:
        im = pose(t, "e1", "e2", BATH2); d = t - BATH; g = t - BATH2; im = warp(im, 760, 1560, 130, 130, 5 * np.sin(t * 3.2), 9 * np.sin(t * 4.4)); fr, _ = cam(im, 1.0 + .03 * io(d / 1.2) + punch(g, .17), .30, .82)
        for i in range(9): u = (t * .22 + i * .111) % 1; glow(fr, 150 + i * 105 + np.sin(t * .9 + i * 2) * 50, 1500 - 1250 * u, 190 + 120 * u, (255, 252, 246), .30 * np.sin(np.pi * u))
        return fr
    im = P["f1"] if t < WAKE else pose(t, "f1", "f2", WAKE); d = t - BED; g = t - WAKE; br = np.sin((t - BED) * 2 * np.pi / 1.8)
    im = warp(im, 590, 1290, 420, 300, 0, -(7 if g < 0 else 3) * br); fr, _ = cam(im, 1.0 + .05 * io(d / 3.2) + (punch(g, .09) + .08 * io(g / 2.8) if g > 0 else 0), .48, .74); fr *= 1 - (.16 * io((t - ASK) / .5) if g < 0 else .16 * np.exp(-g * 9)); return fr
JUA = str(H / "Jua-Regular.ttf"); WHT, YEL, DK = (255, 255, 255), (255, 222, 110), (58, 32, 20)
def word(t, size, fill, line=DK):
    f = ImageFont.truetype(JUA, size); s = int(size * .10); b = f.getbbox(t, stroke_width=s); p = 30; im = Image.new("RGBA", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); o = (p - b[0], p - b[1]); ImageDraw.Draw(im).text((o[0], o[1] + size * .05), t, font=f, fill=line + (120,), stroke_width=s, stroke_fill=line + (120,)); im = im.filter(ImageFilter.GaussianBlur(size * .05)); ImageDraw.Draw(im).text(o, t, font=f, fill=fill + (255,), stroke_width=s, stroke_fill=line + (255,)); return im
TX = [(0, DOOR, "양의 해라더니", 134, 232, WHT), (A2, DOOR, "진짜 양이 왔어요", 140, 400, YEL), (DOOR + .12, SOFA, "빈손은 아니래요", 142, 250, WHT), (SOFA + .10, FR, "근데 안 가요", 168, 300, WHT), (FR + .06, BATH, "밥도 먹고", 168, 250, WHT), (BATH + .06, BED, "양머리도 하고", 156, 300, WHT), (BED + .10, ASK, "잠도 자고", 168, 300, WHT), (ASK + .10, WAKE - .03, "언제 가냐니까", 150, 300, WHT), (WAKE + .30, E, "12월 31일이래요", 148, 300, YEL)]
IM = [word(t, s, c) for _, _, t, s, _, c in TX]
def frame(t):
    fr = np.clip(scene(t), 0, 255).astype(np.uint8); im = Image.fromarray(fr).convert("RGBA")
    for (a, b, _, _, y, _), g in zip(TX, IM):
        if a <= t + 1e-6 < b: d = t - a; k = 1 if a == 0 else 1 - .5 * np.exp(-d * 15) * np.cos(d * 17); q = g if abs(k - 1) < .004 else g.resize((max(2, int(g.width * k)), max(2, int(g.height * k))), Image.LANCZOS); im.alpha_composite(q, (int(540 - q.width / 2), int(y - q.height / 2)))
    return np.asarray(im.convert("RGB"))
if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2].split(",")]; c = min(10, len(ts)); g = Image.new("RGB", (c * 216, ((len(ts) + c - 1) // c) * 384))
        for i, t in enumerate(ts): g.paste(Image.fromarray(frame(t)).resize((214, 380), Image.LANCZOS), ((i % c) * 216, i // c * 384))
        g.save(H / "tmp/fs.jpg", quality=92)
    else:
        a, b, o = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); p.wait()
