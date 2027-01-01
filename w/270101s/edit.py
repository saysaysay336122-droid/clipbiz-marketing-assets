"""양 세는 밤(홍책사, 2027 붉은 양의 해). clips/A.mp4, B.mp4, C.mp4가 있으면 움직이는 장면을, 없으면 사진을 쓴다."""
import subprocess, pathlib, sys, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "tools")]; import music, sfx_cine as sc
W, HH, FPS, SR = 1080, 1920, 30, 48000
SE, SA = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
GOLD, WH = (255, 214, 106), (255, 252, 244)
T = dict(total=15.0, gate=5.7, burst=6.6, pack=8.4, morning=10.7, jumps=[.3, 1.55, 2.8, 4.05])
if (H / "timing.json").exists(): T.update(json.load(open(H / "timing.json")))
def font(p, s): return ImageFont.truetype(p, s, index=1)
def word(t, size, color, face=SE, stroke=.07, sh=.10):
    """글자 한 줄을 그림자와 함께 그린다"""
    f = font(face, size); b = f.getbbox(t, stroke_width=int(size * stroke)); p = int(size * .35); im = Image.new("RGBA", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); o = (p - b[0], p - b[1])
    s = Image.new("RGBA", im.size); ImageDraw.Draw(s).text((o[0], o[1] + size * .04), t, font=f, fill=(0, 0, 0, 230), stroke_width=int(size * sh), stroke_fill=(0, 0, 0, 230)); s = s.filter(ImageFilter.GaussianBlur(size * .07))
    s.alpha_composite(s); ImageDraw.Draw(s).text(o, t, font=f, fill=color + (255,), stroke_width=int(size * stroke), stroke_fill=(28, 18, 10, 255)); return s
def paste(fr, im, cx, cy, k=1.0, a=1.0):
    if k != 1: im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
pop = lambda x: 1 + .32 * np.exp(-x * 13) * np.cos(x * 20) if x >= 0 else 0
# 글자: (시작, 끝, 글, 크기, 색, 세로 자리, 움직임)
j, g, b, p, m, E = T["jumps"], T["gate"], T["burst"], T["pack"], T["morning"], T["total"]
TX = [(0, g, "잠 안 올 때", 96, WH, 190, "fix"), (0, g, "양 말고 냥을 세세요", 106, GOLD, 322, "fix")]
TX += [(t, (j + [g])[i + 1], w, 190, GOLD, 1625, "popl") for i, (t, w) in enumerate(zip(j, ("한 냥", "두 냥", "세 냥", "세 냥 반")))]
q = (p - b - .1) / 4; TX += [(b + .1 + i * q, b + .1 + (i + 1) * q, w, 210 + i * 14, GOLD, 300, "pop") for i, w in enumerate(("열 냥", "쉰 냥", "백 냥", "천 냥"))]
TX += [(p, p + .95, "만 냥", 290, GOLD, 300, "pop"), (p + .95, m, "세다가 포기", 150, WH, 300, "pop")]
TX += [(m + .3, m + 1.75, "아침에 다 돌아갔는데", 92, WH, 250, "in"), (m + 1.75, E, "한 마리가 안 가요", 112, WH, 190, "in"), (m + 2.65, E, "2027년 내내 산대요", 104, GOLD, 330, "in")]
def still(name, t0, t1, z0, z1, cx=.5, cy=.5, shake=0):
    im = Image.open(H / f"src/{name}.jpg").convert("RGB")
    def f(t):
        u = min(1, max(0, (t - t0) / (t1 - t0))); z = z0 + (z1 - z0) * (u * u * (3 - 2 * u)); w, h = im.width / z, im.height / z; s = shake * np.exp(-(t - t0) * 2.2); x = (im.width - w) * cx + np.sin(t * 61) * s; y = (im.height - h) * cy + np.cos(t * 53) * s
        x, y = np.clip(x, 0, im.width - w), np.clip(y, 0, im.height - h); return im.transform((W, HH), Image.EXTENT, (x, y, x + w, y + h), Image.BICUBIC)
    return f
def clip(name, t0, a, speed=1.0):
    """clips/name.mp4를 a초 지점부터 튼다"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(H / f"clips/{name}.mp4"), "-vf", f"scale={W}:{HH}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{HH},unsharp=5:5:0.5", "-r", "30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(r, np.uint8).reshape(-1, HH, W, 3); return lambda t: Image.fromarray(fr[int(np.clip((a + (t - t0) * speed) * 30, 0, len(fr) - 1))])
C = T.get("clips", {})
def shots():
    if "A" in C: S = [(0, clip("A", 0, *C["A"]))]
    else: cut = [0] + [x - .10 for x in j[1:]] + [g]; S = [(cut[i], still(f"a{i + 1}", cut[i], cut[i + 1], 1.03 + .015 * i, 1.06 + .015 * i, .5, .6)) for i in range(4)]
    if "B" in C: S.append((g, clip("B", g, *C["B"])))
    else: S += [(g, still("b0", g, b, 1.02, 1.14, .5, .42)), (b, still("b1", b, p, 1.22, 1.0, .5, .55, 26)), (p, still("b2", p, m, 1.0, 1.07, .5, .3, 12))]
    S.append((m, clip("C", m, *C["C"]) if "C" in C else still("c", m, E, 1.0, 1.08, .35, .75))); return S
def sound():
    n = int(E * SR); mu = music.make(E, j[0], j[1] - j[0], g - .05, b, m, H / "tmp/music.wav")[:n]; gm = np.full(n, 3.0); gm[int((b - .08) * SR):int(m * SR)] = .78; k = int(.5 * SR); gm[int(m * SR):int(m * SR) + k] = np.linspace(.78, 3.0, k); y = mu * gm[:, None]
    def add(name, t, v, dur=None):
        s = sc.sound(name); s = np.stack([np.interp(np.arange(0, len(s) / sc.SR, 1 / SR), np.arange(len(s)) / sc.SR, s[:, c]) for c in (0, 1)], 1) * v
        if dur: k = int(dur * SR); s = s[:k]; f = int(k * .4); s[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(t * SR); e = min(n, i + len(s)); y[i:e] += s[:e - i]
    for t in j: add("coinx", t, .30, 1.1); add("drum", t, .10, .3)
    add("groan", g + .12, .34, .95); add("boom", b, .5); add("gust", b - .25, .22)
    for i in range(int((m - b) / .24)): add("coinx", b + .1 + i * .24, .10 + .05 * (i % 3), .8)
    for t0 in C.get("use", []):  # 플로우가 함께 만든 소리에서 쓸 구간: [클립, 영상 시각, 클립 시각, 길이, 크기]
        a, at, src, d, v = t0; r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(src), "-t", str(d), "-i", str(H / f"clips/{a}.mp4"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; s = np.frombuffer(r, np.float32).reshape(-1, 2).copy() * v; f = int(.06 * SR); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; i = int(at * SR); e = min(n, i + len(s)); y[i:e] += s[:e - i]
    import pyloudnorm as pl
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4): y = y * 10 ** ((-14.3 - pl.Meter(SR).integrated_loudness(y)) / 20); pk = np.abs(y).max(1); c = 10 ** (-2.2 / 20); gg = np.minimum(1, c / np.maximum(maximum_filter1d(pk, 480), 1e-6)); y = y * np.minimum(gaussian_filter1d(gg, 120), c / np.maximum(pk, 1e-6))[:, None]
    f = int(.02 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(H / "tmp/mix.wav", y, SR, subtype="PCM_24")
def render(out):
    sound(); S = shots(); IM = [word(t, s, c) for _, _, t, s, c, _, _ in TX]; N = int(round(E * FPS))
    w = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(H / "tmp/mix.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; fr = [f for s, f in S if s <= t + 1e-6][-1](t).convert("RGBA")
        for (a, z, *_, y, mo), im in zip(TX, IM):
            if a <= t + 1e-6 < z: d = t - a; paste(fr, im, 400 if mo == "popl" else W / 2, y + (18 * np.exp(-d * 9) if mo == "in" else 0), pop(d) if mo[:3] == "pop" else 1, min(1, d * 7 + .15) if mo == "in" else 1)
        if b - .02 <= t < b + .14: fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 232, 180, 255)), .55 * (1 - (t - b) / .14))
        w.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    w.stdin.close(); w.wait()
if __name__ == "__main__": render(H / (sys.argv[1] if len(sys.argv) > 1 else "tmp/sheep.mp4"))
