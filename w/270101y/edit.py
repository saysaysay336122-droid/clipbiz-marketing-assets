"""양의 해라더니 진짜 양이 왔어요(홍책사, 2027). clips/s01.mp4처럼 움직이는 장면이 있으면 그것을, 없으면 사진을 쓴다."""
import subprocess, pathlib, sys, json, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "tools")]; import music, sfx_cine as sc, sfx
W, HH, FPS, SR = 1080, 1920, 30, 48000; F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; WH, GO = (255, 255, 255), (255, 216, 92)
# 장면: 이름, 시작, 시작 배율, 끝 배율, 가운데 x, y, 흔들림
CUT = dict(s01=0, s02=1.9, s03=2.95, s04=3.95, s05=4.95, s06=5.95, s07=7.75, s08=9.2, s09=10.6, s10=11.6, s11=12.6); E = 15.2; PUN = 13.85
MV = dict(s01=(1.0, 1.16, .5, .52, 0), s02=(1.0, 1.2, .5, .62, 14), s03=(1.0, 1.15, .5, .55, 12), s04=(1.14, 1.0, .5, .9, 12), s05=(1.0, 1.14, .5, .8, 12), s06=(1.0, 1.16, .5, .6, 20), s07=(1.0, 1.1, .5, .62, 0), s08=(1.05, 1.16, .5, .62, 0), s09=(1.04, 1.14, .6, .66, 0), s10=(1.0, 1.08, .55, .55, 0), s11=(1.15, 1.0, .5, .62, 0))
# 글자: 시작, 끝, 글, 크기, 색, 세로
c = CUT; TX = [(0, c["s02"], "양의 해라더니", 112, WH, 210), (.62, c["s02"], "진짜 양이 왔어요", 128, GO, 358),
    (c["s02"], c["s03"], "한 마리가 아니에요", 118, WH, 280), (c["s03"], c["s04"], "엘리베이터 만원", 128, WH, 215), (c["s04"], c["s05"], "주차장 만차", 146, WH, 250), (c["s05"], c["s06"], "고속도로 정체", 136, WH, 250),
    (c["s06"] + .25, c["s07"], "전부 한 집으로", 132, GO, 1480), (c["s06"] + .7, c["s07"], "가는 중", 132, GO, 1640),
    (c["s07"] + .35, c["s08"], "빈손은 아니래요", 122, WH, 240), (c["s08"] + .1, c["s09"], "근데 안 가요", 132, WH, 260), (c["s09"], c["s10"], "먹고 간대요", 138, WH, 260), (c["s10"], c["s11"], "씻고 간대요", 138, WH, 330), (c["s11"] + .1, E, "자고 간대요", 138, WH, 250), (PUN, E, "2027년 내내", 150, GO, 420)]
def font(s): return ImageFont.truetype(F, s, index=1)
def word(t, size, color):
    f = font(size); sw = int(size * .085); b = f.getbbox(t, stroke_width=sw); p = int(size * .3); im = Image.new("RGBA", (b[2] - b[0] + 2 * p, b[3] - b[1] + 2 * p)); o = (p - b[0], p - b[1]); ImageDraw.Draw(im).text((o[0], o[1] + size * .05), t, font=f, fill=(0, 0, 0, 200), stroke_width=int(size * .11), stroke_fill=(0, 0, 0, 200)); im = im.filter(ImageFilter.GaussianBlur(size * .06))
    ImageDraw.Draw(im).text(o, t, font=f, fill=color + (255,), stroke_width=sw, stroke_fill=(12, 10, 8, 255)); return im
def paste(fr, im, cx, cy, k=1.0):
    if abs(k - 1) > .004: im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
pop = lambda d: 1 + .38 * np.exp(-d * 15) * np.cos(d * 19)
def still(name, t0, t1):
    im = Image.open(H / f"src/{name}.jpg").convert("RGB"); z0, z1, cx, cy, sh = MV[name]
    def f(t):
        u = np.clip((t - t0) / (t1 - t0), 0, 1); e = 1 - (1 - u) ** 2.2 if z1 > z0 else u * u * (3 - 2 * u); z = z0 + (z1 - z0) * e + (.07 * np.exp(-(t - t0) * 16) if sh else 0); w, h = im.width / z, im.height / z; s = sh * (np.exp(-(t - t0) * 4) + (.55 if name == "s06" else .18)); x = (im.width - w) * cx + np.sin(t * 67) * s; y = (im.height - h) * cy + np.cos(t * 59) * s
        x, y = np.clip(x, 0, max(0, im.width - w)), np.clip(y, 0, max(0, im.height - h)); return im.transform((W, HH), Image.EXTENT, (x, y, x + w, y + h), Image.BICUBIC)
    return f
def clip(name, t0, a, speed):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(H / f"clips/{name}.mp4"), "-vf", f"scale={W}:{HH}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{HH},unsharp=5:5:0.5,fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; fr = np.frombuffer(r, np.uint8).reshape(-1, HH, W, 3); return lambda t: Image.fromarray(fr[int(np.clip((a + (t - t0) * speed) * 30, 0, len(fr) - 1))])
# 엽전: 네모 구멍이 난 금빛 동전이 돌면서 떨어진다
def coin(R, ph):
    S = 3; r = R * S; im = Image.new("RGBA", (2 * r + 8, 2 * r + 8)); d = ImageDraw.Draw(im); o = r + 4; d.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=(128, 84, 24, 255)); d.ellipse((4 + r * .06, 4 + r * .02, 2 * r + 2, 2 * r + 1), fill=(206, 158, 62, 255)); d.ellipse((4 + r * .2, 4 + r * .2, 4 + 1.8 * r, 4 + 1.8 * r), fill=(160, 112, 36, 255)); d.ellipse((4 + r * .24, 4 + r * .26, 4 + 1.8 * r, 4 + 1.8 * r), fill=(190, 138, 48, 255)); q = r * .27; d.rectangle((o - q - 3, o - q - 3, o + q + 3, o + q + 3), fill=(130, 84, 18, 255)); d.rectangle((o - q, o - q, o + q, o + q), fill=(0, 0, 0, 0)); w = max(3, int((2 * R + 3) * abs(np.cos(ph)))); g = im.resize((w, 2 * R + 3), Image.LANCZOS); return g.rotate(np.degrees(ph) * .6, expand=True, resample=Image.BICUBIC)
COINS = {}
rg = np.random.default_rng(11); PT = {k: [(rg.uniform(0, W), rg.uniform(-HH * 1.1, HH * .25), rg.uniform(900, 1700), rg.uniform(9, 30), rg.uniform(0, 6.28), rg.uniform(6, 15), rg.uniform(-60, 60)) for _ in range(n)] for k, n in (("s06", 80), ("s08", 26))}
def rain(fr, k, d):
    for x, y, v, R, ph, w, dx in PT[k]:
        yy = y + v * d * (R / 20) ** .5 + 260 * d * d; xx = x + dx * d
        if -60 < yy < HH + 60:
            key = (int(R / 3) * 3 + 3, int(((ph + w * d) % 6.283) / 6.283 * 24))
            if key not in COINS: COINS[key] = coin(key[0], key[1] / 24 * 6.283)
            g = COINS[key]; fr.alpha_composite(g, (int(np.clip(xx - g.width / 2, 0, W - g.width)), int(yy - g.height / 2))) if yy - g.height / 2 >= 0 and yy + g.height / 2 < HH else None
def sound():
    n = int(E * SR); ep, ho = music.make(E, [c[k] for k in ("s02", "s03", "s04", "s05", "s06")], c["s07"], c["s08"], PUN - .02); y = ep * .95 + ho * 1.5
    def put(s, t, v, dur=None):
        s = s * v
        if dur: k = int(dur * SR); s = s[:k].copy(); f = int(min(k, len(s)) * .35); s[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(t * SR); e = min(n, i + len(s)); y[i:e] += s[:e - i]
    def add(name, t, v, dur=None):
        s = sc.sound(name); put(np.stack([np.interp(np.arange(0, len(s) / sc.SR, 1 / SR), np.arange(len(s)) / sc.SR, s[:, q]) for q in (0, 1)], 1), t, v, dur)
    b = sfx.bell(np.random.default_rng(0)); b = np.interp(np.arange(0, len(b) / 44100, 1 / SR), np.arange(len(b)) / 44100, b); put(np.repeat(b[:, None], 2, 1), .02, 1.15); put(music.bleat(.85, 250, 1), .98, .36)
    add("braam", c["s02"], .55, 1.6); add("ring", c["s03"], .16, .5)
    for k in ("s03", "s04", "s05"): add("hit", c[k], .30, .9)
    add("braam", c["s06"], .5, 1.78); add("boom", c["s06"], .5, 1.6); add("suck", c["s07"] - .9, .4)
    for i in range(9): add("coinx", c["s07"] + .3 + i * .1, .09, .5)
    put(music.bleat(.6, 300, 4), c["s07"] + .1, .22)
    for i in range(16): add("coinx", c["s08"] + i * .085, .05 + .02 * (i % 3), .5)
    add("splash", c["s10"] + .02, .10, .5); add("clink", c["s09"], .10, .4); put(music.bleat(1.15, 268, 7), PUN + .12, .5)
    for a, at, src, d, v in json.load(open(H / "clips/use.json")) if (H / "clips/use.json").exists() else []:  # 플로우가 함께 만든 소리
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(src), "-t", str(d), "-i", str(H / f"clips/{a}.mp4"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout; put(np.frombuffer(r, np.float32).reshape(-1, 2).copy(), at, v, d)
    import pyloudnorm as pl; from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4): y = y * 10 ** ((-14.3 - pl.Meter(SR).integrated_loudness(y)) / 20); pk = np.abs(y).max(1); q = 10 ** (-2.2 / 20); g = np.minimum(1, q / np.maximum(maximum_filter1d(pk, 480), 1e-6)); y = y * np.minimum(gaussian_filter1d(g, 120), q / np.maximum(pk, 1e-6))[:, None]
    f = int(.01 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(H / "tmp/mix.wav", y, SR, subtype="PCM_24")
def render(out):
    sound(); K = list(CUT); use = json.load(open(H / "clips/clips.json")) if (H / "clips/clips.json").exists() else {}; S = {k: clip(k, CUT[k], *use[k]) if k in use else still(k, CUT[k], (list(CUT.values()) + [E])[i + 1]) for i, k in enumerate(K)}; IM = [word(t, s, col) for _, _, t, s, col, _ in TX]
    w = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(H / "tmp/mix.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for i in range(int(round(E * FPS))):
        t = i / FPS; k = [q for q in K if CUT[q] <= t + 1e-6][-1]; fr = S[k](t).convert("RGBA")
        if k in PT and k not in use: rain(fr, k, t - CUT[k])
        for (a, z, *_, y), im in zip(TX, IM):
            if a <= t + 1e-6 < z: paste(fr, im, W / 2, y, pop(t - a))
        w.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    w.stdin.close(); w.wait()
if __name__ == "__main__": render(H / (sys.argv[1] if len(sys.argv) > 1 else "tmp/v1.mp4"))
