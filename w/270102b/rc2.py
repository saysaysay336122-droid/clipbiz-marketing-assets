"""영수증 편 v2(2027-01-02). 글과 길이는 w/270102/rc/rc.py와 같고 화면만 새로 그린다: 프린터 상자를 빼고, 위에서 아래로 풀려 내려오는 감열지로 바꿈.
사용: python3 rc2.py still|build ID..."""
import sys, pathlib, numpy as np, cv2
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "270102/rc"), str(H)]
import rc
from rc import W, HH, R
from PIL import Image, ImageDraw, ImageFont
from v14 import F, fit, tw
PW, TOP, INK = 872, 150, (40, 38, 42)
AT = dict(R1_mom="2027-01-09 (토) 05:40", R2_friend="2027-01-10 (일) 02:13", R3_monday="2027-01-11 (월) 09:00", R4_dad="2027-01-16 (토) 23:50", R5_seol="2027-02-07 (일) 08:20")
def paper(e, k):
    im = Image.new("L", (PW, 2200), 255); d = ImageDraw.Draw(im); L = []; M = 48; y = 58; K = 38
    d.text((PW // 2, y), e["shop"], font=F("B", 52), fill=K, anchor="mt"); y += 74; d.text((PW // 2, y), e["sub"], font=F("M", 36), fill=70, anchor="mt"); y += 64; d.text((M, y), AT[k], font=F("M", 34), fill=70, anchor="lt"); d.text((PW - M, y), "No. 0" + k[1], font=F("M", 34), fill=70, anchor="rt"); y += 52
    dash = lambda yy: [d.rectangle((M + 17 * i, yy, M + 17 * i + 9, yy + 2), fill=60) for i in range((PW - 2 * M) // 17 + 1)]
    dash(y); y += 30; d.text((PW // 2, y), e["t"], font=fit(e["t"], "K", 96, PW - 2 * M), fill=K, anchor="mt"); y += 118; dash(y); y += 26; L.append(y)
    for a, b in e["rows"]:
        d.text((M, y + 44), a, font=fit(a, "B", 58, 480), fill=K, anchor="lm"); d.text((PW - M, y + 44), b, font=F("B", 58), fill=K, anchor="rm"); y += 90; L.append(y)
    y += 8; dash(y); y += 26; d.text((M, y + 54), "합계", font=F("K", 66), fill=K, anchor="lm"); d.text((PW - M, y + 54), e["tot"], font=fit(e["tot"], "K", 102, 590), fill=K, anchor="rm"); y += 118; dash(y); dash(y + 9); y += 24; L.append(y)
    yp = y; y += 150; L.append(y); r = np.random.default_rng(7); x = M + 130
    while x < PW - M - 130: w = int(r.choice((3, 3, 5, 8))); d.rectangle((x, y + 4, x + w - 1, y + 58), fill=K); x += w + int(r.choice((3, 4, 7)))
    d.text((PW // 2, y + 72), "홍책사, 웃자고 적은 이야기예요", font=F("M", 30), fill=90, anchor="mt"); y += 138; L.append(y)
    g = np.asarray(im.crop((0, 0, PW, y))).astype(np.float32) / 255; rg = np.random.default_rng(5); n = cv2.GaussianBlur(rg.random(g.shape).astype(np.float32), (0, 0), 2.2); n = (n - n.mean()) / n.std(); ln = cv2.GaussianBlur(rg.random((y, 1)).astype(np.float32), (1, 5), 0); ln = (ln - ln.mean()) / ln.std()
    ink = np.clip((1 - g) * (.93 + .035 * n + .03 * ln), 0, 1); base = np.array((250, 247, 240), np.float32) + (cv2.GaussianBlur(rg.standard_normal(g.shape).astype(np.float32), (0, 0), 1.2) * 2.2)[..., None]
    a = base * (1 - ink[..., None]) + np.array(INK, np.float32) * ink[..., None]; u = np.linspace(-1, 1, PW); a *= (1.0 - .085 * np.abs(u) ** 2.6 + .018 * np.exp(-((u + .35) / .16) ** 2))[None, :, None]
    yy = np.arange(y); a *= (1 + .012 * np.sin(yy / 173.0) + .010 * np.sin(yy / 71.0 + 1))[:, None, None]; return np.clip(a, 0, 255).astype(np.uint8), L, yp
def penlayer(e, h, yp):
    im = Image.new("RGBA", (PW, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = 138; f = rc.F(rc.PEN, s)
    while d.textlength(e["pen"], font=f) > 790: s -= 4; f = rc.F(rc.PEN, s)
    d.text((PW // 2, yp + 70), e["pen"], font=f, fill=(196, 32, 30, 255), anchor="mm", stroke_width=1, stroke_fill=(196, 32, 30, 255)); im = im.rotate(1.6, center=(PW // 2, yp + 70), resample=Image.BICUBIC); return np.asarray(im).astype(np.float32), im.getbbox()
class Scene(rc.Scene):
    def __init__(s, k):
        s.e = e = R[k]; s.p, s.L, s.yp = paper(e, k); s.T, s.pen0, s.pend, s.end = rc.times(e); s.pen, s.pb = penlayer(e, s.p.shape[0], s.yp); b = cv2.cvtColor(cv2.imread(str(H.parent / f"270102/rc/bg/{e['bg']}.jpg")), cv2.COLOR_BGR2RGB); q = max((W + 60) / b.shape[1], (HH + 100) / b.shape[0]); b = cv2.resize(b, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), 3.2).astype(np.float32) * .74 * np.array(e["tint"], np.float32)
        yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]]; v = 1 - .5 * (((xx / b.shape[1] - .5) ** 2 + (yy / b.shape[0] - .5) ** 2) * 2); n = np.random.default_rng(2).standard_normal(b.shape[:2]).astype(np.float32) * 3; s.b = np.clip(b * v[:, :, None] + n[..., None], 0, 255).astype(np.uint8); s.x0 = (W - PW) // 2; s.hk = s.hook(); s.tf = next((i / 60 for i in range(600) if s.height(i / 60) > s.L[0] + 175), 3) - .15
    def hook(s):
        im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0 = TOP + s.L[0] + 470
        for i, h in enumerate(s.e["h"]): d.text((s.x0 + 4, y0 + 160 * i), h, font=fit(h, "T", 128, 880), fill=(255, 252, 244, 255) if i == 0 else (255, 208, 110, 255), anchor="lm")
        a = np.asarray(im).astype(np.float32); sh = np.zeros((HH, W), np.float32); sh[y0 - 130:y0 + 290] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 70); s.hs = sh[..., None]; return a
    def frame(s, t):
        z = 1 + .035 * t / s.end; M = np.float32([[z, 0, W / 2 - z * s.b.shape[1] / 2], [0, z, HH / 2 - z * s.b.shape[0] / 2]]); fr = cv2.warpAffine(s.b, M, (W, HH)).astype(np.float32); h = int(round(s.height(t))); p = s.p[:h].astype(np.float32).copy()
        if t >= s.pen0:
            u = min(1, (t - s.pen0) / s.pend); x = int(s.pb[0] + (s.pb[2] - s.pb[0] + 30) * u); l = s.pen[:h]; a = (l[:, :, 3:] / 255.0).copy(); a[:, x:] = 0; p = p * (1 - a * .94) + l[:, :, :3] * a * .94
        u = float(np.clip(1 - (t - s.tf) / .3, 0, 1))
        if u > 0: fr *= 1 - .45 * u * s.hs; a = s.hk[:, :, 3:] / 255 * u; fr = fr * (1 - a) + s.hk[:, :, :3] * a
        done = np.clip((t - (s.T[-1][0] + s.T[-1][1])) / .35, 0, 1); cur = 1 - done; x0, x1, y1 = s.x0, s.x0 + PW, TOP + h
        sh = np.zeros((HH, W), np.float32); cv2.rectangle(sh, (x0 + 14, TOP + 16), (x1 + 20, y1 + 20), 1.0, -1); sh = cv2.GaussianBlur(sh, (0, 0), 24); fr *= (1 - .58 * sh)[:, :, None]
        m = np.ones((h, PW), np.float32); zz = np.abs((np.arange(PW) % 26) - 13) / 13 * 11; m[:13][np.arange(13)[:, None] < zz[None, :]] = 0
        if done >= 1: m[-13:][np.arange(13)[::-1][:, None] < zz[None, :]] = 0
        rad = 62
        if cur > 0:  # 아직 말려 있는 아랫단
            g = np.ones(h, np.float32); k = np.arange(h) - (h - rad * 2); q = k > 0; g[q] = 1 - .20 * cur * (k[q] / (rad * 2)) ** 1.5; p *= g[:, None, None]
        fr[TOP:y1, x0:x1] = fr[TOP:y1, x0:x1] * (1 - m[:, :, None]) + p * m[:, :, None]
        if cur > .02:
            r2 = int(rad * (.55 + .45 * min(1, (s.L[-1] - h) / 500)) * (.35 + .65 * cur)); v = np.linspace(-1, 1, 2 * r2); c = np.sqrt(np.clip(1 - v ** 2, 0, 1)); shade = .50 + .50 * np.clip(.35 + .75 * np.cos(np.arcsin(v) + .55), 0, 1); band = np.array((244, 240, 231), np.float32)[None] * shade[:, None]; ex = 5; ya = y1 - 8; yb = ya + 2 * r2; al = np.clip(c * 6, 0, 1)[:, None, None]
            s2 = np.zeros((HH, W), np.float32); cv2.rectangle(s2, (x0 + 4, yb - 8), (x1 + 10, yb + 26), 1.0, -1); s2 = cv2.GaussianBlur(s2, (0, 0), 14); fr *= (1 - .5 * s2)[:, :, None]; fr[ya:yb, x0 - ex:x1 + ex] = fr[ya:yb, x0 - ex:x1 + ex] * (1 - al) + band[:, None] * al
            for xe, sg in ((x0 - ex, 1), (x1 + ex, -1)): cv2.ellipse(fr, (xe, (ya + yb) // 2), (7, r2), 0, 0, 360, (150, 146, 138), -1, cv2.LINE_AA); cv2.ellipse(fr, (xe, (ya + yb) // 2), (3, max(2, r2 // 2)), 0, 0, 360, (96, 92, 86), -1, cv2.LINE_AA)
        return np.clip(fr, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    ks = [k for k in R if not sys.argv[2:] or k[:2] in sys.argv[2:]]
    if sys.argv[1] == "still":
        o = Image.new("RGB", (6 * 330, 584 * len(ks)), "white")
        for j, k in enumerate(ks):
            s = Scene(k)
            for i, t in enumerate((0, 1.2, 3.4, 5.6, s.pen0 + .5, s.end - .3)): o.paste(Image.fromarray(s.frame(t)).resize((324, 576), Image.LANCZOS), (i * 330, j * 584))
        o.save("/home/claude/wk3/rc2.jpg", quality=92)
    else:
        import subprocess
        from rc import FPS
        for k in ks:
            s = Scene(k); a = rc.sound(k, s); out = H / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
            for f in range(int(s.end * FPS)): p.stdin.write(s.frame(f / FPS).tobytes())
            p.stdin.close(); p.wait(); Image.fromarray(s.frame(0)).save(H / f"pub/{k}_cover.jpg", quality=93); print("OK", k, flush=True)
