# 홍책사가 읽어 주는 순위 렌더러(2026-12-27). 사용: python3 read7.py still ID ... | build ID ...
# 0초에 홍책사 얼굴과 큰 질문, 왼쪽 위에 얼굴과 이름을 끝까지 둔다. 순위마다 띠 그림이 바뀌고 1위 앞에서 0.85초 쉰다.
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261224c"), str(H.parent / "261213"), str(H.parents[1] / "tools")]
import cv2, numpy as np
import jik7, narr
from jik7 import F, tw, fit, SB, SR, SN, REFS, blend, FACE
from PIL import Image, ImageDraw, ImageFilter
from read_scripts import E, CTA, PIC, Y
W, HH, FPS = 1080, 1920, 30
GOLD = (240, 200, 112); T = H / "tmp"; P = H / "pub"; narr.TMP = T
AT = {"@A": jik7.A, "@S": jik7.S_, "@N": jik7.N, "@C": jik7.C, "@D": jik7.D, "@K": jik7.K, "@U": jik7.U}
FOC = {"horse": .27, "dog": .55, "rat": .40, "dragon": .27, "monkey": .38, "pig": .47, "rabbit": .52, "rooster": .42, "snake": .33, "tiger": .55, "sheep": .50, "ox": .45}
DOWN = {"horse": 250, "dragon": 110, "snake": 60}  # 머리가 이름표에 가리는 그림은 내린다
CUT = json.load(open(H / "cut.json"))


def base(n):
    if n[0] == "@": return jik7.base(AT[n])
    im = cv2.cvtColor(cv2.imread(str(H / f"pic/{n}.jpg")), cv2.COLOR_BGR2RGB)
    if n == "rooster": h, w = im.shape[:2]; im = im[int(h * .03):int(h * .97), int(w * .05):int(w * .95)]
    return im


def view(b, n, t, dur, first=False):
    if n[0] == "@": return jik7.view(b, AT[n], t, dur, first)
    h, w = b.shape[:2]; s0 = max(W / w, HH / h); z = 1.02 + .07 * t / max(dur, .1); s = s0 * z; vw, vh = W / s, HH / s
    cx, cy = w / 2, min(max(h * .5, vh / 2), h - vh / 2) - DOWN.get(n, 0) / s
    return cv2.warpAffine(b, np.float32([[s, 0, W / 2 - cx * s], [0, s, HH / 2 - cy * s]]), (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def shade(im, y0, y1, a):
    sh = Image.new("L", (W, HH), 0); ImageDraw.Draw(sh).rounded_rectangle((-90, y0, W + 90, y1), radius=70, fill=a)
    im.paste(Image.new("RGBA", (W, HH), (6, 10, 9, 255)), (0, 0), sh.resize((135, 240)).filter(ImageFilter.GaussianBlur(8)).resize((W, HH), Image.BICUBIC))


def rich(d, lines, f, y, lh, cx=520, sw=7):
    for l in lines:
        seg = [(s, j % 2 == 1) for j, s in enumerate(l.split("*")) if s]; pl = l.replace("*", ""); x = cx - tw(d, pl, f) // 2
        for s, g in seg:
            d.text((x, y), s, font=f, fill=GOLD if g else (255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0)); x += d.textlength(s, font=f)
        y += lh


def cap(ep, i, end="구독"):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); r = ep["rows"][i] if i < len(ep["rows"]) else (CTA, "저녁마다 *순위 하나씩*\n들고 올게요", None, None)
    d = ImageDraw.Draw(im); txt = r[1]
    if txt is None:  # 첫 화면 질문
        L = ep["hook"].split("\n"); f = fit(d, [l.replace("*", "") for l in L], SB, 128, 960, 80); lh = int(f.size * 1.30); y0 = 1330 - lh * len(L) // 2
        shade(im, y0 - 60, y0 + lh * len(L) + 60, 165); d = ImageDraw.Draw(im); rich(d, L, f, y0, lh, 530, 9); return im
    rk = r[3]
    if rk:
        shade(im, 960, 1500, 170); d = ImageDraw.Draw(im)
        if "rank" in rk:
            a, b = f"{rk['rank']}위", rk["tti"] + "띠"; f = fit(d, [a + "  " + b], SR, 158, 930, 100); x = 520 - tw(d, a + "  " + b, f) // 2
            d.text((x, 960), a, font=f, fill=GOLD, stroke_width=5, stroke_fill=(0, 0, 0)); d.text((x + d.textlength(a + "  ", font=f), 960), b, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
            s = Y[rk["tti"]].replace(" ", "  ") + "년생"
        else:
            f = fit(d, [rk["big"]], SR, 150, 930, 84); d.text((520 - tw(d, rk["big"], f) // 2, 1010 - int(f.size * .35)), rk["big"], font=f, fill=GOLD, stroke_width=5, stroke_fill=(0, 0, 0))
            s = rk["sub"] + ("년생" if rk["sub"][0].isdigit() else ""); s = s.replace(" ", "  ") if rk["sub"][0].isdigit() else s
        g = fit(d, [s], SB, 66, 930, 44); d.text((520 - tw(d, s, g) // 2, 1172), s, font=g, fill=(226, 230, 222), stroke_width=4, stroke_fill=(0, 0, 0))
        if txt:
            L = txt.split("\n"); f = fit(d, [l.replace("*", "") for l in L], SB, 74, 930, 50); lh = int(f.size * 1.34); rich(d, L, f, 1290 if len(L) > 1 else 1330, lh, 520, 6)
        return im
    L = txt.split("\n"); f = fit(d, [l.replace("*", "") for l in L], SB, 92, 930, 56); lh = int(f.size * 1.34); han = r[0] == "홍책사 한 수." or (i and any(x[0] == "홍책사 한 수." for x in ep["rows"][:i + 1]) and i < len(ep["rows"]) and not r[2])
    if i == len(ep["rows"]):
        shade(im, 1130, 1500, 165); d = ImageDraw.Draw(im); rich(d, L, f, 1150, lh); g = F(SB, 54); s = f"{end}해 두면 찾기 쉬워요"; w = tw(d, s, g); d.rounded_rectangle((520 - w // 2 - 44, 1404, 520 + w // 2 + 44, 1494), radius=45, fill=GOLD); d.text((520 - w // 2, 1410), s, font=g, fill=(26, 30, 24)); return im
    y0 = (1330 if not han else 1350) - lh * len(L) // 2; shade(im, y0 - 70, y0 + lh * len(L) + 60, 165); d = ImageDraw.Draw(im)
    rich(d, L, f, y0, lh)
    if han and txt != "홍책사 한 수":
        lf = F(SB, 44); s = "홍책사 한 수"; w = tw(d, s, lf); d.rounded_rectangle((520 - w // 2 - 32, y0 - 104, 520 + w // 2 + 32, y0 - 30), radius=37, fill=GOLD); d.text((520 - w // 2, y0 - 99), s, font=lf, fill=(26, 30, 24))
    return im


def brand(ep):
    """왼쪽 위 얼굴과 이름, 주제 줄. 끝까지 둔다."""
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, r = .5 * w, .397 * h, .463 * w;  # 정수리부터 턱까지(12-27 고침)
    c = fc.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((132, 132), Image.LANCZOS)
    m = Image.new("L", (132, 132), 0); ImageDraw.Draw(m).ellipse((2, 2, 130, 130), fill=255); f = F(SR, 48); g = F(SN, 26); t = F(SB, 40); wchip = max(tw(d, ep["chip"], t), 230)
    d.rounded_rectangle((44, 168, 44 + 150 + wchip + 44, 316), radius=74, fill=(12, 22, 18, 215), outline=GOLD + (255,), width=3)
    im.paste(c, (52, 176), m); d.ellipse((50, 174, 186, 310), outline=GOLD + (255,), width=3)
    d.text((206, 178), "홍책사", font=f, fill=(255, 255, 255)); d.text((206 + tw(d, "홍책사", f) + 16, 196), "가상인물", font=g, fill=(200, 206, 198)); d.text((206, 246), ep["chip"], font=t, fill=GOLD); return im


def foot(ep, k):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F(SN, 28); s = "띠로 보는 재미와 자기 성찰 풀이예요"; d.text((520 - tw(d, s, f) // 2, 1512), s, font=f, fill=(214, 218, 210), stroke_width=3, stroke_fill=(0, 0, 0)); return im


def shots(k):
    ep = E[k]; st = CUT[k]["st"]; tot = CUT[k]["total"]; s0 = [0.0] + [a - .05 for a, _ in st[1:]]; en = s0[1:] + [tot]; S = []
    rows = ep["rows"] + [(CTA, "", "@D", None)]
    for i, r in enumerate(rows):
        if r[2]: S.append([r[2], s0[i], en[i]])
        else: S[-1][2] = en[i]
    return ep, s0, S, tot


def frame(k, t, cache={}):
    pass


def build(k):
    ep, s0, S, tot = shots(k); n = int(round(tot * FPS)); caps = [cap(ep, i) for i in range(len(s0))]; br, ft = brand(ep), foot(ep, k)
    lead = [s0[i] for i in range(1, len(ep["rows"])) if ep["rows"][i][3] and ep["rows"][i][1] == ""]
    top1 = [s0[i] for i, r in enumerate(ep["rows"]) if i and ep["rows"][i - 1][0].endswith(("일위는,", "좋은 띠는,"))]
    han = next(s0[i] for i, r in enumerate(ep["rows"]) if r[0] == "홍책사 한 수.")
    import hcs_music, sfx, soundfile as sf, librosa
    mw = T / f"{k}_m.wav"; hcs_music.make(tot, [(0, tot, *{"R1_firstmonth": ("theme", "F"), "R2_hard2026": ("romance", "F"), "R3_apart": ("romance", "D"), "R4_store": ("theme", "G"), "R5_turnaway": ("theme", "F"), "R6_lent": ("theme", "G")}[k])], str(mw), room=.25)
    ev = [(0.0, "coin", .8)] + [(x, "pop", .45) for x in lead if x not in top1] + [(x - .02, "bell", .75) for x in top1] + [(han, "coin", .7)]
    bed = T / f"{k}_bed.wav"; sfx.mix(tot, str(bed), music=str(mw), music_gain=.5, events=ev); yb, sr = sf.read(bed); yv, _ = librosa.load(str(H / f"voice/{k}.wav"), sr=sr); m = int(tot * sr); o = np.zeros(m); o[:min(m, len(yb))] += yb[:m] * .30; o[:min(m, len(yv))] += yv[:m]
    mix = T / f"{k}_mix.wav"; sf.write(mix, np.tanh(o / .95) * .95, sr)
    sil = [T / f"{k}_{v}_s.mp4" for v in "yf"]; pp = [subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(x)], stdin=subprocess.PIPE) for x in sil]; cur = None; last = len(s0) - 1; c2 = cap(ep, last, "팔로우")
    for f in range(n):
        t = f / FPS; s = next(x for x in S if x[1] <= t + 1e-6 < x[2] or x is S[-1])
        if cur is not s: prev = None if cur is None else fr0; cur, bs = s, base(s[0])
        i = max(j for j in range(len(s0)) if s0[j] <= t + 1e-6); fr = view(bs, s[0], t - s[1], s[2] - s[1], s is S[0]); fr = np.ascontiguousarray(fr)
        if prev is not None and t - s[1] < .16: fr = cv2.addWeighted(fr, (t - s[1]) / .16, prev, 1 - (t - s[1]) / .16, 0)
        fr0 = fr.copy(); rk = i < len(ep["rows"]) and ep["rows"][i][3]; same = i and rk and ep["rows"][i - 1][3] == rk and ep["rows"][i - 1][1] == ""
        u = 1 if i == 0 or same else min(1, (t - s0[i] + 1 / FPS) / .12); fr = blend(fr, br); fr = blend(fr, ft); f2 = blend(fr.copy(), c2, u, int(18 * (1 - u))) if i == last else None; fr = blend(fr, caps[i], u, int(18 * (1 - u)))
        if f == 3: Image.fromarray(fr).save(P / f"{k}_cover.jpg", quality=92)
        pp[0].stdin.write(fr.tobytes()); pp[1].stdin.write((fr if f2 is None else f2).tobytes())
    for p, x, v in zip(pp, sil, "yf"): p.stdin.close(); p.wait(); narr.loudnorm(x, mix, P / f"{k}_{v}.mp4")
    print("OK", k, tot, flush=True)


if __name__ == "__main__":
    a = sys.argv[2:] or list(E)
    if sys.argv[1] == "build":
        for k in a: build(k)
    else:
        L = []
        for k in a:
            ep, s0, S, tot = shots(k); br, ft = brand(ep), foot(ep, k)
            for i in range(len(s0)):
                s = next(x for x in S if x[1] <= s0[i] + .01 < x[2] or x is S[-1]); fr = np.ascontiguousarray(view(base(s[0]), s[0], .8, 3)); fr = blend(blend(blend(fr, br), ft), cap(ep, i)); L.append(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA))
            while len(L) % 9: L.append(np.full((480, 270, 3), 30, np.uint8))
        Image.fromarray(np.vstack([np.hstack(L[i:i + 9]) for i in range(0, len(L), 9)])).save("/tmp/read.jpg", quality=86)
