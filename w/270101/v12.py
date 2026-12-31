"""홍책사 짧은 표 v12(2027-01-01): 큰 글자, 7.0초, 끝과 처음이 이어지는 화면과 음악. 사용: python3 v12.py still ID... | build ID...
근거: claude/마케팅_잘되는운세채널분석_261231.md 0절(12초 이하, 큰 글자, 때와 좋은 일이 분명한 제목, 표 한 가지)."""
import subprocess, sys, pathlib, numpy as np, cv2, soundfile as sf
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "261227"), str(R / "261224c"), str(R / "261224"), str(R / "261213"), str(R.parent / "tools"), str(H)]
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import jik7; from jik7 import REFS, tw, blend
from data12 import E, Y5, CREAM_PIC
W, HH, FPS, TOT, BEAT = 1080, 1920, 30, 7.0, .4375
BK, SB, SM = ("/usr/share/fonts/opentype/noto/" + n for n in ("NotoSansCJK-Black.ttc", "NotoSansCJK-Bold.ttc", "NotoSansCJK-Medium.ttc")); F = lambda p, s: ImageFont.truetype(p, s, index=1); GOLD = (250, 206, 96); WH = (255, 255, 255)
TH = dict(green=((14, 40, 32), (7, 22, 18), (.80, 1.0, .92)), navy=((18, 36, 72), (9, 20, 44), (.72, .86, 1.15)), wine=((68, 22, 32), (42, 12, 20), (1.15, .74, .76)), plum=((54, 30, 74), (33, 17, 48), (1.0, .76, 1.15)), brown=((66, 44, 22), (42, 27, 12), (1.12, .92, .70)))
def fit(d, s, sz, mw, p=BK, mn=30):
    while sz > mn and tw(d, s, F(p, sz)) > mw: sz -= 2
    return F(p, sz)
def face(im, d, x, y, q=116, ring=GOLD):
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, k = .5 * w, .397 * h, .463 * w; c = fc.crop((int(cx - k), int(cy - k), int(cx + k), int(cy + k))).resize((q, q), Image.LANCZOS); m = Image.new("L", (q * 2, q * 2), 0); ImageDraw.Draw(m).ellipse((3, 3, 2 * q - 3, 2 * q - 3), fill=255); im.paste(c, (x, y), m.resize((q, q), Image.LANCZOS))
    if ring: d.ellipse((x - 2, y - 2, x + q + 2, y + q + 2), outline=ring + (255,), width=3)
def title(d, e, y1=150, y2=292):
    for s, y, c in ((e["l1"], y1, WH), (e["l2"], y2, GOLD)): d.text((W // 2, y), s, font=fit(d, s, 122, 990), fill=c, stroke_width=9, stroke_fill=(4, 10, 8), anchor="mm")
def dark(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); title(d, e); A, B, _ = TH[e["th"]]; rows, k = e["rows"], e["kind"]; n = len(rows); top = 392; rh = 1092 // n; bx = []
    if e.get("head"):
        rh = (1092 - 60) // n; d.rounded_rectangle((36, top, 1044, top + 56), radius=14, fill=B + (255,)); [d.text((x, top + 28), s, font=F(BK, 40), fill=c, anchor=a) for s, x, c, a in e["head"]]; top += 60
    for i, r in enumerate(rows):
        y = top + i * rh; g = k in ("rank", "rankp", "pairs") and i < 3; d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(104, 76, 14, 252) if g else ((A if i % 2 else B) + (246,)), outline=GOLD + (255,) if g else None, width=3); cy = y + rh // 2; bx.append((y, rh))
        t = lambda x, s, sz, c, a="lm", mw=1000: d.text((x, cy - 2), s, font=fit(d, s, sz, mw), fill=c, anchor=a)
        if k == "rank":
            t(112, f"{i + 1}위", 54, GOLD, "mm"); t(196, r + "띠", 62, WH, mw=270); [t(536 + 140 * j, z, 70, WH if j % 2 else GOLD, "mm") for j, z in enumerate(Y5[r][:4])]
        elif k == "rankp": t(106, f"{i + 1}위", 50, GOLD, "mm"); t(180, r[0] + "띠", 58, WH, mw=236); t(430, r[1], 50, (255, 240, 205), mw=600)
        elif k == "pairs": t(106, f"{i + 1}위", 50, GOLD, "mm"); t(178, r[0], 52, WH, mw=286); t(480, r[1], 48, (255, 240, 205), mw=552)
        elif k == "zp": t(66, r[0] + "띠", 62, WH, mw=270); t(e.get("x", 380), r[1], 64, GOLD, mw=1030 - e.get("x", 380))
        elif k == "big":
            t(64, r[0], e.get("s0", 84), GOLD, mw=e.get("w0", 330)); x = e.get("x", 420)
            if len(r) > 2: d.text((x, cy - 30), r[1], font=fit(d, r[1], e.get("s1", 72), 1030 - x), fill=WH, anchor="lm"); d.text((x, cy + 44), r[2], font=fit(d, r[2], 42, 1030 - x, SB), fill=(236, 222, 190), anchor="lm")
            else: t(x, r[1], e.get("s1", 72), WH, mw=1030 - x)
        elif k == "color":
            t(66, r[0] + "띠", 62, WH, mw=270); d.rounded_rectangle((372, y + 14, 480, y + rh - 15), radius=18, fill=r[2] + (255,), outline=(255, 255, 255, 255), width=4); t(508, r[1], 60, WH, mw=220); t(880, r[3], 70, GOLD, "mm")
    yb = 392 + 1092 + 16; d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(5, 12, 12, 240), outline=GOLD + (255,), width=3); face(im, d, 50, yb + 10)
    d.text((190, yb + 44), e["foot"], font=fit(d, e["foot"], 54, 820), fill=WH, anchor="lm"); d.text((190, yb + 100), "홍책사, 가상인물. 재미와 자기 성찰을 위한 풀이예요", font=F(SM, 31), fill=(214, 220, 212), anchor="lm")
    if e.get("why"): d.text((W // 2, yb + 172), e["why"], font=fit(d, e["why"], 34, 1000, SB), fill=(240, 236, 220), stroke_width=4, stroke_fill=(0, 0, 0), anchor="mm")
    return im, bx
def cream(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); S, P = 560, 1706; sh = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((0, S - 14, W, P + 14), radius=56, fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im); d.rounded_rectangle((0, S, W, P), radius=56, fill=(252, 246, 232, 255)); title(d, e, 96, 214)
    c, n = e["cols"], len(e["cells"]); m = (n + c - 1) // c; rh = 886 // m; cw = 1008 // c; bx = [(S + 34 + rh * r, rh) for r in range(m)]; INK, RED = (38, 30, 24), (178, 44, 34)
    for i, z in enumerate(e["cells"]):
        a, b = 36 + cw * (i % c), S + 34 + rh * (i // c); hi = z[2]; d.rounded_rectangle((a + 5, b + 5, a + cw - 5, b + rh - 5), radius=20, fill=(255, 226, 150) if hi else (255, 255, 252), outline=(206, 160, 70) if hi else (222, 208, 180), width=3)
        d.text((a + cw // 2, b + int(rh * .30)), z[0], font=fit(d, z[0], e["f0"], cw - 24), fill=(52, 42, 32), anchor="mm"); d.text((a + cw // 2, b + int(rh * .70)), z[1], font=fit(d, z[1], e["f1"], cw - 24), fill=RED if hi else INK, anchor="mm")
    y = S + 34 + 886 + 10; face(im, d, 56, y + 4, ring=None); d.text((114, y + 138), "가상인물", font=F(SB, 25), fill=(110, 96, 78), anchor="mm"); d.text((196, y + 34), "홍책사 한 수", font=F(SB, 38), fill=RED, anchor="lm"); d.text((196, y + 92), e["foot"], font=fit(d, e["foot"], 58, 830), fill=INK, anchor="lm"); d.text((196, y + 150), e["why"], font=fit(d, e["why"], 32, 840, SM), fill=(110, 96, 78), anchor="lm"); return im, bx
def pic(n): return cv2.cvtColor(cv2.imread(str(R / f"261227/pic/{n}.jpg")), cv2.COLOR_BGR2RGB)
class Scene:
    def __init__(s, k):
        s.e = e = E[k]; s.cr = e["kind"] == "grid"; im, s.bx = (cream if s.cr else dark)(e); s.l = im; b = pic(e["pic"])
        if s.cr: q = 1180 / b.shape[1]; s.b = cv2.resize(b, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); s.y0 = CREAM_PIC[e["pic"]]
        else: s.b = np.clip(cv2.GaussianBlur(b, (0, 0), 4).astype(np.float32) * .60 * np.array(TH[e["th"]][2], np.float32), 0, 255).astype(np.uint8)
        rg = np.random.default_rng(3); s.fl = [(rg.uniform(0, W), rg.uniform(0, 560), rg.uniform(3, 7), int(rg.integers(1, 3)), rg.uniform(0, 6)) for _ in range(40)]
        n = len(s.bx); st = 1 if n > 7 else 2; o = list(range(n)); o = o[::-1] if e["kind"] in ("rank", "rankp", "pairs") else o; s.seq = [(i * st * BEAT, ((i + 1) * st * BEAT) if i < n - 1 or not o[-1] == 0 else TOT, r) for i, r in enumerate(o)]
    def frame(s, t):
        z = 1 + .022 * (1 - np.cos(2 * np.pi * t / TOT)); H0 = 570
        if s.cr:
            fr = np.zeros((HH, W, 3), np.uint8); fr[:700] = cv2.warpAffine(s.b, np.float32([[z, 0, W / 2 - z * 590], [0, z, 350 - z * (s.y0 + 350)]]), (W, 700)); bs = s.b.shape[0] - 320; fr[1646:] = cv2.resize(s.b[bs:, 0:1180], (W, 293), interpolation=cv2.INTER_AREA)[-274:]; fr[:400] = (fr[:400] * np.linspace(.5, 1, 400)[:, None, None]).astype(np.uint8); sn = fr[:554].copy()
            for x, y, r, k, ph in s.fl: cv2.circle(sn, (int(x + 14 * np.sin(2 * np.pi * k * t / TOT + ph)), int((y + H0 * t / TOT) % H0) - 8), int(r), (255, 255, 255), -1, cv2.LINE_AA)
            fr[:554] = cv2.addWeighted(sn, .7, fr[:554], .3, 0)
        else: h, w = s.b.shape[:2]; q = W / w * z; fr = cv2.warpAffine(s.b, np.float32([[q, 0, W / 2 - w / 2 * q], [0, q, HH / 2 - h / 2 * q]]), (W, HH))
        fr = blend(np.ascontiguousarray(fr), s.l)
        for a, b, r in s.seq:
            if a <= t < b:
                u = (t - a) / (b - a); al = min(1, (t - a) / .06, (b - t) / .08); y, rh = s.bx[r]; c = fr[y:y + rh].copy()
                if s.cr: cv2.rectangle(c, (36, 2), (1044, rh - 2), (214, 60, 40), 8)
                else: ov = c.copy(); cv2.rectangle(ov, (38, 4), (1042, rh - 5), (255, 214, 110), -1); c = cv2.addWeighted(ov, .16, c, .84, 0); cv2.rectangle(c, (37, 3), (1043, rh - 4), (255, 226, 130), 6, cv2.LINE_AA)
                fr[y:y + rh] = cv2.addWeighted(c, al, fr[y:y + rh], 1 - al, 0)
        return fr
def sound(k):
    import pyloudnorm as pl; e = E[k]; m, sr = sf.read(H / f"tmp/loop_{e['mus']}.wav"); m = np.asarray(m); n = len(m); v = np.zeros(n); g = np.full(n, 1.0)
    if e.get("v"):
        import librosa; y, _ = librosa.load(str(H / f"voice/{e['v']}.wav"), sr=sr); a, b = e["cut"]; y = y[int(a * sr):int(b * sr)]; f = int(.02 * sr); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); y *= 10 ** ((-15.5 - pl.Meter(sr).integrated_loudness(np.tile(y, 2))) / 20); i = int(.06 * sr); assert i + len(y) < n - .5 * sr, (k, len(y) / sr); v[i:i + len(y)] = y
        t = np.arange(n) / sr; end = .06 + len(y) / sr; lo = 10 ** (e.get("duck", -11) / 20); hi = 10 ** (-1.5 / 20); g = np.interp(t, [0, end, end + .45, 6.75, 7.0], [lo, lo, hi, hi, lo])
    x = m * g[:, None] + v[:, None]; c = 10 ** (-1.8 / 20)
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4): x = x * 10 ** ((-14.2 - pl.Meter(sr).integrated_loudness(np.tile(x, (2, 1)))) / 20); pk = np.abs(x).max(1); q = np.minimum(1, c / np.maximum(maximum_filter1d(pk, 480, mode="wrap"), 1e-6)); q = np.minimum(gaussian_filter1d(q, 120, mode="wrap"), c / np.maximum(pk, 1e-6)); x = x * q[:, None]
    o = H / f"tmp/{k}.wav"; sf.write(o, x, sr, subtype="PCM_24"); return o
if __name__ == "__main__":
    ids = sys.argv[2:] or list(E)
    if sys.argv[1] == "still":
        im = [Image.fromarray(Scene(k).frame(1.0)).resize((432, 768), Image.LANCZOS) for k in ids]; c = min(6, len(im)); o = Image.new("RGB", (c * 440, (len(im) + c - 1) // c * 776), "white"); [o.paste(x, (i % c * 440, i // c * 776)) for i, x in enumerate(im)]; o.save("/tmp/v12.png"); sys.exit()
    for q in "ABC":
        if not (H / f"tmp/loop_{q}.wav").exists(): subprocess.run([sys.executable, str(H / "loop_music.py"), q, str(H / f"tmp/loop_{q}.wav")], check=True)
    for k in ids:
        s = Scene(k); a = sound(k); out = H / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for f in range(210):
            fr = s.frame(f / FPS); p.stdin.write(fr.tobytes())
        p.stdin.close(); p.wait(); s.seq = []; Image.fromarray(s.frame(0)).save(H / f"pub/{k}_cover.jpg", quality=93); print("OK", k, flush=True)
