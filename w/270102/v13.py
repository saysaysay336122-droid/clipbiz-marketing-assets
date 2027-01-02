"""홍책사 큰 글자 표 v13(2027-01-02). v12와 같은 7.0초 이어지는 화면이고 얼굴과 읽어 주는 목소리를 뺐다.
사용: python3 v13.py still [ID...] | build [ID...]"""
import subprocess, sys, pathlib, numpy as np, cv2, soundfile as sf
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "270101"), str(R / "261227"), str(R / "261224c"), str(R / "261224"), str(R / "261213"), str(R.parent / "tools")]
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import v12
from v12 import W, HH, FPS, TOT, BEAT, BK, SB, SM, F, GOLD, WH, TH, fit, title, tw, blend, pic
from data13 import E, Y5
CREAM_PIC = dict(v12.CREAM_PIC, monkey=480)
def pill(d, e, yb):
    d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(5, 12, 12, 240), outline=GOLD + (255,), width=3)
    d.text((W // 2, yb + 46), e["foot"], font=fit(d, e["foot"], 60, 920), fill=WH, anchor="mm"); d.text((W // 2, yb + 104), "홍책사, 재미와 자기 성찰을 위한 풀이예요", font=F(SM, 32), fill=(214, 220, 212), anchor="mm")
    if e.get("why"): d.text((W // 2, yb + 172), e["why"], font=fit(d, e["why"], 34, 1000, SB), fill=(240, 236, 220), stroke_width=4, stroke_fill=(0, 0, 0), anchor="mm")
def subpill(e):
    """일요일 편 끝 3초에 겹치는 안내"""
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); yb = 1500; d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(178, 36, 30, 255), outline=(255, 236, 190, 255), width=4)
    d.text((W // 2, yb + 44), "다음 주 내 띠 순위는 일요일 저녁에", font=fit(d, "다음 주 내 띠 순위는 일요일 저녁에", 50, 930), fill=WH, anchor="mm"); d.text((W // 2, yb + 100), "구독, 팔로우 해 두세요", font=F(BK, 44), fill=(255, 232, 150), anchor="mm"); return im
def coin(d, cx, cy, r, on=True):
    c, o = ((226, 170, 58), (150, 98, 24)) if on else ((232, 222, 200), (212, 200, 176)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c, outline=o, width=3); q = int(r * .34); d.rectangle((cx - q, cy - q, cx + q, cy + q), fill=(255, 250, 236), outline=o, width=2)
def dark(e):
    k = e["kind"]; A, B, _ = TH[e["th"]]; im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); title(d, e); top, hh = 392, 1092; bx = []
    if k in ("two", "half"):
        for x0, x1, s, c in ((36, 532, e["ha"], (196, 120, 22)), (548, 1044, e["hb"], (30, 108, 150) if e["th"] != "green" else (150, 52, 96))): d.rounded_rectangle((x0, top, x1, top + 92), radius=18, fill=c + (255,)); d.text(((x0 + x1) // 2, top + 45), s, font=fit(d, s, 62, 460), fill=WH, anchor="mm")
        top += 100; hh -= 100
    rows = e.get("rows") or e["a"]; n = len(rows); rh = hh // n
    for i, r in enumerate(rows):
        y = top + i * rh; cy = y + rh // 2; bx.append((y, rh)); g = k == "rank" and i < 3; col = (A if i % 2 else B) + (248,)
        t = lambda x, s, sz, c, a="lm", mw=1000: d.text((x, cy - 2), s, font=fit(d, s, sz, mw), fill=c, anchor=a)
        if k in ("two", "half"):
            for x0, z in ((36, e["a"][i]), (548, e["b"][i])):
                d.rounded_rectangle((x0, y + 2, x0 + 496, y + rh - 3), radius=14, fill=col)
                if k == "two": t(x0 + 26, z[0], 64, WH, mw=250); t(x0 + 476, z[1], 46, GOLD, "rm", mw=196)
                else: d.text((x0 + 248, cy - 34), z[0] + "띠", font=F(BK, 66), fill=GOLD, anchor="mm"); d.text((x0 + 248, cy + 36), "  ".join(z[1]), font=F(BK, 54), fill=WH, anchor="mm")
            continue
        d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(104, 76, 14, 252) if g else col, outline=GOLD + (255,) if g else None, width=3)
        if k == "rank": t(112, f"{i + 1}위", 54, GOLD, "mm"); t(196, r + "띠", 62, WH, mw=270); [t(536 + 140 * j, z, 72, WH if j % 2 else GOLD, "mm") for j, z in enumerate(Y5[r][:4])]
        elif k == "zp": t(66, r[0] + "띠", 62, WH, mw=270); t(e.get("x", 380), r[1], 66, GOLD, mw=1030 - e.get("x", 380))
        elif k == "zm": t(66, r[0] + "띠", 62, WH, mw=250); t(345, "  ".join(Y5[r[0]][:4]), 48, (226, 222, 204), mw=420); t(1020, r[1], 76, GOLD, "rm")
        elif k == "d10":
            d.rounded_rectangle((52, y + 10, 176, y + rh - 11), radius=16, fill=(250, 206, 96, 255)); d.text((114, cy - 3), r[0], font=F(BK, 78), fill=(36, 22, 6), anchor="mm")
            if len(r) == 2: t(222, r[1], 88, WH, mw=800)
            else: t(216, r[1], 80, WH, mw=240); t(470, r[2], 48, (255, 232, 176), mw=560)
        elif k == "sw": t(64, r[0], 100, GOLD, mw=220); d.rounded_rectangle((292, y + 34, 408, y + rh - 35), radius=24, fill=r[3] + (255,), outline=(255, 255, 255, 255), width=5); d.text((440, cy - 38), r[1], font=F(BK, 92), fill=WH, anchor="lm"); d.text((440, cy + 54), r[2], font=fit(d, r[2], 44, 590, SB), fill=(255, 238, 200), anchor="lm")
        elif k == "color3": t(66, r[0] + "띠", 62, WH, mw=270); d.rounded_rectangle((372, y + 14, 470, y + rh - 15), radius=18, fill=r[2] + (255,), outline=(255, 255, 255, 255), width=4); t(504, r[1], 66, WH, mw=520)
    pill(d, e, 1500); return im, bx
def cream(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); S, P = 560, 1706; sh = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((0, S - 14, W, P + 14), radius=56, fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im); d.rounded_rectangle((0, S, W, P), radius=56, fill=(252, 246, 232, 255)); title(d, e, 96, 214)
    c, n = e["cols"], len(e["cells"]); m = (n + c - 1) // c; rh = 906 // m; cw = 1008 // c; bx = [(S + 30 + rh * r, rh) for r in range(m)]; INK, RED = (38, 30, 24), (178, 44, 34)
    for i, z in enumerate(e["cells"]):
        a, b = 36 + cw * (i % c), S + 30 + rh * (i // c); co = e["kind"] == "coin"; hi = z[1] == 5 if co else z[2]; d.rounded_rectangle((a + 5, b + 5, a + cw - 5, b + rh - 5), radius=20, fill=(255, 226, 150) if hi else (255, 255, 252), outline=(206, 160, 70) if hi else (222, 208, 180), width=3)
        if co: d.text((a + cw // 2, b + int(rh * .36)), z[0], font=fit(d, z[0], 46, cw - 20), fill=RED if hi else INK, anchor="mm"); [coin(d, a + cw // 2 + int((j - (z[1] - 1) / 2) * 29), b + int(rh * .74), 14) for j in range(z[1])]
        else: d.text((a + cw // 2, b + int(rh * .34)), z[0], font=fit(d, z[0], e["f0"], cw - 24), fill=INK, anchor="mm"); d.text((a + cw // 2, b + int(rh * .70)), z[1], font=fit(d, z[1], e["f1"], cw - 24), fill=RED if hi else (96, 74, 50), anchor="mm")
    y = S + 30 + 906 + 12; d.text((W // 2, y + 44), e["foot"], font=fit(d, e["foot"], 64, 980), fill=RED, anchor="mm"); d.text((W // 2, y + 104), e["why"], font=fit(d, e["why"], 36, 980, SB), fill=(96, 82, 64), anchor="mm"); d.text((W // 2, y + 152), "홍책사, 재미와 자기 성찰을 위한 풀이예요", font=F(SM, 30), fill=(120, 106, 88), anchor="mm"); return im, bx
class Scene(v12.Scene):
    def __init__(s, k):
        s.e = e = E[k]; s.cr = e["kind"] in ("grid", "coin"); im, s.bx = (cream if s.cr else dark)(e); s.l = im; b = pic(e["pic"]); s.sub = subpill(e) if e.get("sub") else None
        if s.cr: q = 1180 / b.shape[1]; s.b = cv2.resize(b, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); s.y0 = CREAM_PIC[e["pic"]]
        else: s.b = np.clip(cv2.GaussianBlur(b, (0, 0), 4).astype(np.float32) * .60 * np.array(TH[e["th"]][2], np.float32), 0, 255).astype(np.uint8)
        rg = np.random.default_rng(3); s.fl = [(rg.uniform(0, W), rg.uniform(0, 560), rg.uniform(3, 7), int(rg.integers(1, 3)), rg.uniform(0, 6)) for _ in range(40)]
        n = len(s.bx); st = 1 if n > 7 else 2; o = list(range(n)); o = o[::-1] if e["kind"] == "rank" else o; s.seq = [(i * st * BEAT, ((i + 1) * st * BEAT) if i < n - 1 or not o[-1] == 0 else TOT, r) for i, r in enumerate(o)]
    def frame(s, t):
        fr = super().frame(t)
        if s.sub is not None:
            a = np.clip((t - 3.9) / .25, 0, 1) * np.clip((6.95 - t) / .15, 0, 1)
            if a > 0: fr = cv2.addWeighted(blend(fr.copy(), s.sub), float(a), fr, 1 - float(a), 0)
        return fr
def sound(k):
    import pyloudnorm as pl; m, sr = sf.read(H / f"tmp/loop_{E[k]['mus']}.wav"); x = np.asarray(m); x = x * 10 ** ((-14.2 - pl.Meter(sr).integrated_loudness(np.tile(x, (2, 1)))) / 20); pk = np.abs(x).max(); x = x * min(1, 10 ** (-1.8 / 20) / pk); o = H / f"tmp/{k}.wav"; sf.write(o, x, sr, subtype="PCM_24"); return o
if __name__ == "__main__":
    ids = sys.argv[2:] or list(E)
    if sys.argv[1] == "still":
        im = [Image.fromarray(Scene(k).frame(1.0)).resize((432, 768), Image.LANCZOS) for k in ids]; c = min(6, len(im)); o = Image.new("RGB", (c * 440, (len(im) + c - 1) // c * 776), "white"); [o.paste(x, (i % c * 440, i // c * 776)) for i, x in enumerate(im)]; o.save("/home/claude/wk2/v/v13.png"); sys.exit()
    for k in ids:
        s = Scene(k); a = sound(k); out = H / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for f in range(210): p.stdin.write(s.frame(f / FPS).tobytes())
        p.stdin.close(); p.wait(); s.seq = []; Image.fromarray(s.frame(0)).save(H / f"pub/{k}_cover.jpg", quality=93); print("OK", k, flush=True)
