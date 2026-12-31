# 뮤즈 원본(720x1280, 24fps)을 자르고 자막, 가상인물 표시, 끝 화면, 소리를 얹는다. 사용: python3 cut.py [check] 이름
import subprocess, sys, wave
from pathlib import Path
import numpy as np, cv2, librosa, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R.parent / "tools"), str(H)]
import hcs_music, sfx
W, HH, FPS, SR = 1080, 1920, 24, 48000; T = H / "tmp"; SRC = Path("/home/claude/muse/src")
D = "/usr/share/fonts/opentype/noto/"
def F(kind, s): return ImageFont.truetype(D + {"SE": "NotoSerifCJK-Bold.ttc", "SB": "NotoSansCJK-Bold.ttc", "SA": "NotoSansCJK-Medium.ttc", "BL": "NotoSansCJK-Black.ttc"}[kind], s, index=1)
WH, GO, OR = (255, 255, 255), (255, 214, 120), (255, 160, 84)
def layer(items):
    """items: (글자, 중심x, y, 크기, 색, 글꼴[, 정렬])"""
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for it in items:
        t, x, y, z, c, k = it[:6]; an = it[6] if len(it) > 6 else "mm"; f = F(k, z)
        s.text((x, y + 3), t, font=f, fill=(0, 0, 0, 235), anchor=an, stroke_width=max(5, z // 9), stroke_fill=(0, 0, 0, 235)); d.text((x, y), t, font=f, fill=c + (255,), anchor=an, stroke_width=max(2, z // 26), stroke_fill=(12, 10, 8, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); return np.asarray(Image.alpha_composite(sh, im)).astype(np.float32)
def blend(f, L, a):
    if a <= 0: return f
    k = L[..., 3:] / 255 * a; return f * (1 - k) + L[..., :3] * k
def read(name, a, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-i", str(SRC / f"{name}.mp4"), "-frames:v", str(n), "-vf", f"scale={W}:{HH}:flags=lanczos,unsharp=5:5:0.45:3:3:0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True); v = np.frombuffer(p.stdout, np.uint8).reshape(-1, HH, W, 3); return v
def lufs(x):
    import pyloudnorm; return pyloudnorm.Meter(SR).integrated_loudness(x)
def run(c, check):
    n = c["name"]; seg = c["seg"]; fr = [int(round((b - a) * FPS)) for a, b in seg]; B = np.cumsum([0] + fr) / FPS; body = float(B[-1]); E = c["end_len"]; TOT = body + E; NE = int(round(E * FPS))
    subs = [(a, b, layer(L), fd) for a, b, L, fd in c["subs"]]; endL = [(t, layer(L)) for t, L in c["endtext"]]
    raw, _ = librosa.load(str(T / f"{c['src']}.wav"), sr=SR, mono=False); raw = np.atleast_2d(raw); raw = np.vstack([raw, raw])[:2]
    vo = np.zeros((2, int(TOT * SR) + SR), np.float32); xf = int(.03 * SR)
    for i, (a, b) in enumerate(seg):
        a = c.get('asrc', {}).get(i, a); m = int(fr[i] / FPS * SR); s = raw[:, int(a * SR):int(a * SR) + m].copy(); r = np.linspace(0, 1, xf); s[:, :xf] *= r; s[:, -xf:] *= r[::-1]; p = int(B[i] * SR)
        for (x, y, g) in c.get("mute", {}).get(i, []): s[:, int((x - a) * SR):int((y - a) * SR)] *= g
        vo[:, p:p + s.shape[1]] += s
    for (x, y, at, g) in c.get("lay", []):
        s = raw[:, int(x * SR):int(y * SR)].copy(); r = np.linspace(0, 1, xf); s[:, :xf] *= r; s[:, -xf:] *= r[::-1]; p = int(at * SR); vo[:, p:p + s.shape[1]] += s * g
    vo = vo[:, :int(TOT * SR)]
    for (x, y, wet, sec) in c.get("rev", []):
        a0, b0 = int(x * SR), int(y * SR); dry = vo[:, a0:b0].copy(); L = int(sec * SR); g = np.random.default_rng(7); q = np.arange(L) / SR; ir = g.standard_normal((2, L)) * np.exp(-q * 6.2 / sec); ir[:, :int(.018 * SR)] = 0
        k1 = np.exp(-np.arange(24) / 6); k1 /= k1.sum()
        for h in range(2):
            z = np.convolve(ir[h], k1, "same"); z /= np.sqrt((z ** 2).sum()); w = np.fft.irfft(np.fft.rfft(dry[h], len(dry[h]) + L) * np.fft.rfft(z, len(dry[h]) + L)); e = min(vo.shape[1], a0 + len(w)); vo[h, a0:e] += (w[:e - a0] * wet).astype(np.float32)
    out = []; pr = None if check else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", str(T / f"{n}_s.mp4")], stdin=subprocess.PIPE)
    marks = {int((a + min(b, a + 1.2)) / 2 * FPS) for a, b, _, _ in subs} | {int(x * FPS) + 2 for x in B[:-1]}
    def emit(f, k):
        if check:
            if k in marks: out.append(cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA))
        else: pr.stdin.write(f.tobytes())
    k = 0; last = None
    for i, (a, b) in enumerate(seg):
        v = read(c["src"], a, fr[i])
        for j in range(fr[i]):
            t = k / FPS; f = v[min(j, len(v) - 1)]; g = c.get('gamma', {}).get(i); f = (cv2.LUT(f, (np.power(np.arange(256) / 255, 1 / g) * 255).astype(np.uint8)) if g else f).astype(np.float32); z = c.get("zoom", {}).get(i)
            if z:
                q = z[0] + (z[1] - z[0]) * j / max(1, fr[i] - 1); M = np.float32([[q, 0, z[2] * (1 - q)], [0, q, z[3] * (1 - q)]]); f = cv2.warpAffine(f, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            last = f.copy()
            for x, y, L, fd in subs:
                if x <= t < y: f = blend(f, L, min(1, (t - x) / fd if fd else 1, (y - t) / .12))
            emit(np.clip(f, 0, 255).astype(np.uint8), k); k += 1
    if c.get("endbg"): last = read(c["src"], c["endbg"], 1)[0].astype(np.float32)
    dk = c.get("dark", .30); bl = cv2.GaussianBlur(last, (0, 0), 6)
    for j in range(NE):
        u = j / FPS; q = min(1, u / .5); m = last * (1 - q) + bl * q; f = m * (1 - q * (1 - dk))
        for t0, L in endL: f = blend(f, L, np.clip((u - t0) / .3, 0, 1))
        if check:
            if j == NE - 3: out.append(cv2.resize(np.clip(f, 0, 255).astype(np.uint8), (324, 576), interpolation=cv2.INTER_AREA))
        else: pr.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    if check:
        while len(out) % 8: out.append(np.zeros_like(out[0]))
        Image.fromarray(np.vstack([np.hstack(out[j:j + 8]) for j in range(0, len(out), 8)])).save(T / f"check_{n}.jpg", quality=88); print(n, round(body, 2), round(TOT, 2), [round(float(x), 2) for x in B]); return
    pr.stdin.close(); pr.wait(); mu, mx = T / f"{n}_m.wav", T / f"{n}_x.wav"; hcs_music.make(TOT, c["music"](body, TOT), str(mu), room=.25); sfx.mix(TOT, str(mx), music=str(mu), music_gain=c.get("mg", .5), events=c["sfx"](body))
    bg, _ = librosa.load(str(mx), sr=SR, mono=False); bg = np.atleast_2d(bg); bg = np.vstack([bg, bg])[:2]; bg = np.pad(bg, ((0, 0), (0, max(0, vo.shape[1] - bg.shape[1]))))[:, :vo.shape[1]]
    sf.write(str(T / f"{n}_v.wav"), (vo * c.get("vg", 1) + bg).T, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(T / f"{n}_s.mp4"), "-i", str(T / f"{n}_v.wav"), "-i", str(SRC / f"{c['src']}.mp4"), "-filter_complex", f"[1:a]acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:makeup=2,afade=t=out:st={TOT - .6}:d=0.6,loudnorm=I=-15:TP=-2.5:LRA=11,aresample=192000,alimiter=limit=.60:level=false,aresample=48000[o]", "-map", "0:v", "-map", "[o]", "-map_metadata", "2", "-metadata", "comment=AI generated video (Meta Muse Video 2), edited", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(H / f"pub/{n}.mp4")], check=True); print(n, round(TOT, 2))
if __name__ == "__main__":
    import plan
    for v in [v for v in sys.argv[1:] if v != "check"]: run(getattr(plan, v)(), "check" in sys.argv)
