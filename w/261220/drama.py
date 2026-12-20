# 정지 사진을 영화처럼 움직여 잇는 편집기(2026-12-21). 카메라 움직임, 필름 입자, 대사 자막, 방 소리.
import subprocess
import cv2
import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from lib import *  # noqa: F403

PIC = HERE / "pic"
V2 = HERE / "voice2"
FPS = 30


def ease(x):
    return x * x * (3 - 2 * x)


def grade(img, kind):
    f = img.astype(np.float32) / 255
    if kind == "warm":
        b = cv2.GaussianBlur(f, (0, 0), 14); f = 1 - (1 - f) * (1 - b * 0.22)
        f *= np.array([0.90, 1.0, 1.07], np.float32)
    elif kind == "cold":
        f *= np.array([1.05, 1.0, 0.93], np.float32); g = f.mean(2, keepdims=True); f = g + (f - g) * 0.72
    elif kind == "doc":
        g = f.mean(2, keepdims=True); f = g + (f - g) * 0.78; f = np.clip((f - 0.02) * 1.06, 0, 1)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def vignette(a):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.72)) ** 2 + ((y - H * 0.45) / (H * 0.66)) ** 2)
    m = 1 - a * np.clip(r - 0.55, 0, 1) ** 1.4
    return (np.clip(m, 0, 1) * 255).astype(np.uint8)


_G = None


def grain(i):
    global _G
    if _G is None:
        rng = np.random.default_rng(3)
        _G = [cv2.GaussianBlur((rng.normal(0, 1, (H, W)) * 9).astype(np.float32), (0, 0), 0.8) for _ in range(6)]
        _G = [np.repeat((g + 20).clip(0, 40).astype(np.uint8)[:, :, None], 3, 2) for g in _G]
    return _G[i % 6]


def _pre(im):
    """RGBA 그림을 영역과 곱해 둔 값으로 바꿔 프레임마다 빨리 얹는다."""
    bb = im.getbbox() or (0, 0, 2, 2); a = np.array(im.crop(bb))
    al = a[..., 3:4].astype(np.uint16); pm = (a[..., 2::-1].astype(np.uint16) * al // 255).astype(np.uint8)
    return bb, pm, cv2.merge([255 - a[..., 3]] * 3)


def shots(cuts, caps, out):
    """cuts=[dict(pic, d, a=(cx,cy,zoom), b=(...), g=색, shake=1, vig=.5)], caps=[(시작, 끝, RGBA 그림)]"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    k = 0; done = 0.0; cache = {}; caps = [(a, b, _pre(c)) for a, b, c in caps]
    for ci, c in enumerate(cuts):
        key = (c["pic"], c.get("g", ""))
        if key not in cache:
            im = cv2.imread(str(PIC / f"{c['pic']}.png"), cv2.IMREAD_COLOR)
            s = 2300 / im.shape[0]
            im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
            bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -0.45, 0)
            cache[key] = grade(im, c.get("g", ""))
        im = cache[key]; ih, iw = im.shape[:2]
        base = max(W / iw, H / ih)
        done += c["d"]; n = int(round(done * FPS)) - k
        vg = cv2.merge([vignette(c.get("vig", 0.5))] * 3); sh = c.get("shake", 1.0)
        a, b = np.array(c["a"], float), np.array(c.get("b", c["a"]), float)
        for j in range(n):
            t = j / max(1, n - 1)
            cx, cy, z = a + (b - a) * t
            T = (k + j) / FPS
            dx = sh * (3.2 * np.sin(T * 1.9 + ci) + 1.8 * np.sin(T * 3.7 + 1.3 * ci)); dy = sh * (2.6 * np.sin(T * 1.5 + 2 * ci) + 1.6 * np.sin(T * 4.3))
            s = base * max(z, 1.012)
            hw, hh = W / 2 / s, H / 2 / s
            x0 = min(max(cx * iw, hw), iw - hw); y0 = min(max(cy * ih, hh), ih - hh)
            M = np.array([[s, 0, W / 2 - s * x0 + dx], [0, s, H / 2 - s * y0 + dy]], np.float32)
            f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            f = cv2.multiply(f, vg, scale=1 / 255)
            f = cv2.subtract(cv2.add(f, grain(k + j)), (20, 20, 20, 0))
            for a0, b0, (bb, pm, inv) in caps:
                if a0 <= T < b0:
                    r = f[bb[1]:bb[3], bb[0]:bb[2]]
                    f[bb[1]:bb[3], bb[0]:bb[2]] = cv2.add(cv2.multiply(r, inv, scale=1 / 255), pm)
            p.stdin.write(f.tobytes())
        k += n
    p.stdin.close(); p.wait()
    return k / FPS


def text(sub=None, who=None, tag=None, title=None, ty=250, y=1245, color=WHITE):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); CX = 510
    if sub:
        g = np.zeros((H, W, 4), np.uint8); yy = np.arange(H)[:, None]
        g[..., 3] = np.broadcast_to(np.clip((yy - 900) * 0.28, 0, 135) * np.clip((H - yy) / 260, 0, 1), (H, W)).astype(np.uint8)
        im.alpha_composite(Image.fromarray(g, "RGBA")); d = ImageDraw.Draw(im)
    if title:
        yy = ty
        for i, (s, hot) in enumerate(title):
            f = fit(d, [s], SERIF, 116 if hot else 84, 950)
            d.text((CX + 20 - tw(d, s, f) // 2, yy), s, font=f, fill=(255, 206, 110) if hot else WHITE, stroke_width=8, stroke_fill=(0, 0, 0)); yy += int(f.size * 1.26)
    if who:
        f = F(SANS_B, 36); w = tw(d, who, f)
        d.rectangle((CX - w // 2 - 18, y - 74, CX + w // 2 + 18, y - 18), fill=(0, 0, 0, 170))
        d.rectangle((CX - w // 2 - 18, y - 74, CX - w // 2 - 12, y - 18), fill=(255, 206, 110, 255))
        d.text((CX - w // 2, y - 71), who, font=f, fill=(255, 232, 180))
    if sub:
        f = fit(d, sub, SANS_B, 66, 900, 44)
        for i, s in enumerate(sub):
            d.text((CX - tw(d, s, f) // 2, y + i * int(f.size * 1.36)), s, font=f, fill=color, stroke_width=6, stroke_fill=(0, 0, 0))
    if tag:
        vtag(d, tag)
    return im


class Film:
    """장면을 한 줄씩 쌓는다. 길이는 목소리 길이에서 나온다."""

    def __init__(self, g):
        self.t = 0.0; self.g = g; self.cuts = []; self.caps = []; self.vo = []; self.fx = []; self.marks = {}

    def beat(self, shots_, v=None, pre=0.1, post=0.25, sub=None, who=None, fx=(), hold=None, mark=None):
        """shots_=[(사진, 비율 또는 None, 시작 화면, 끝 화면, 표시 자리)], v=clip(), sub=[줄] 또는 [(비율, [줄])]"""
        dv = len(v) / SR if v is not None else 0.0
        d = hold if hold else pre + dv + post
        t0 = self.t
        if mark:
            self.marks[mark] = t0
        tot = sum(s[1] for s in shots_); x = t0
        for pic, w, a, b, tag in shots_:
            dd = d * w / tot
            self.cuts.append(dict(pic=pic, d=dd, a=a, b=b, g=self.g))
            if tag:
                self.caps.append((x, x + dd, text(tag=tag)))
            x += dd
        if v is not None:
            self.vo.append((roomy(v) if self.g == "cold" else v, t0 + pre))
        if sub:
            if isinstance(sub[0], str):
                sub = [(1.0, sub)]
            u = t0 + max(0, pre - 0.05); acc = 0
            for i, (fr, ls) in enumerate(sub):
                e = t0 + pre + dv * (acc + fr) + (0.12 if i == len(sub) - 1 else 0)
                self.caps.append((u, min(e, t0 + d), text(sub=ls, who=who))); u = e; acc += fr
        for at, n, gain in fx:
            self.fx.append((t0 + at, n, gain))
        self.t += d
        return t0


def clip(name, a=None, b=None, rate=1.0, rms=0.085):
    y, _ = librosa.load(V2 / f"{name}.mp3", sr=SR)
    y = y[int((a or 0) * SR): int(b * SR) if b else None]
    y, _ = librosa.effects.trim(y, top_db=36)
    if rate != 1:
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={rate}", "-f", "f32le", "-"],
                           input=y.astype(np.float32).tobytes(), capture_output=True, check=True)
        y = np.frombuffer(r.stdout, np.float32).copy()
    k = int(0.012 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
    return y * (rms / (np.sqrt((y ** 2).mean()) + 1e-6))


def room(sec, seed=1, g=0.010):
    rng = np.random.default_rng(seed); n = int(sec * SR)
    x = np.cumsum(rng.normal(0, 1, n)); x -= np.convolve(x, np.ones(2001) / 2001, "same"); x /= np.abs(x).max()
    t = np.arange(n) / SR
    return (x * 0.8 + 0.25 * np.sin(2 * np.pi * 60 * t) + 0.12 * np.sin(2 * np.pi * 120 * t)) * g


def drone(sec, f=55.0, g=0.05):
    t = np.arange(int(sec * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t + p) for m, a, p in ((1, 1, 0), (1.5, .5, 1), (2.02, .35, 2), (2.98, .18, .5)))
    x *= 0.62 + 0.38 * np.sin(2 * np.pi * 0.11 * t - 1.2)
    k = int(0.6 * SR); e = np.ones(len(x)); e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k)
    return x / np.abs(x).max() * g * e


def clock_tick(rng, low=False):
    n = int(0.09 * SR); t = np.arange(n) / SR; f = 1650 if low else 2300
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 150) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 260) + 0.35 * rng.normal(0, 1, n) * np.exp(-t * 500)
    return x * 0.8


def hit(rng):
    n = int(1.6 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (46 + 30 * np.exp(-t * 22)) * t) * np.exp(-t * 3.2) + 0.25 * np.convolve(rng.normal(0, 1, n), np.ones(90) / 90, "same") * np.exp(-t * 6) * 3
    return x


def door(rng):
    n = int(0.7 * SR); x = np.zeros(n)
    for at, f, g, dc in ((0.0, 900, .35, 90), (0.09, 110, 1.0, 22), (0.10, 420, .5, 60), (0.17, 1500, .25, 130)):
        i = int(at * SR); t = np.arange(n - i) / SR
        x[i:] += g * (np.sin(2 * np.pi * f * t) + 0.5 * rng.normal(0, 1, n - i)) * np.exp(-t * dc)
    return np.convolve(x, np.ones(5) / 5, "same")


MY = dict(tickA=lambda r: clock_tick(r), tickB=lambda r: clock_tick(r, True), hit=hit, door=door)


def reverb(x, sec=2.2, wet=0.35):
    from scipy.signal import fftconvolve
    rng = np.random.default_rng(4); n = int(sec * SR); t = np.arange(n) / SR
    ir = np.convolve(rng.normal(0, 1, n) * np.exp(-t * 3.2), np.ones(9) / 9, "same"); ir /= np.sqrt((ir ** 2).sum())
    return x + fftconvolve(x, ir)[: len(x)] * wet


def roomy(x, wet=0.16):
    """회의실에서 말하는 소리처럼 짧은 울림을 얹는다."""
    from scipy.signal import fftconvolve
    rng = np.random.default_rng(6); n = int(0.45 * SR); t = np.arange(n) / SR
    ir = np.convolve(rng.normal(0, 1, n) * np.exp(-t * 13), np.ones(7) / 7, "same"); ir[: int(.008 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    y = np.concatenate([x, np.zeros(int(.3 * SR))]); return y + fftconvolve(y, ir)[: len(y)] * wet


def sad_piano(sec, g=0.10):
    """느린 단조 피아노. 이별 장면처럼 들리게 만든 자체 제작 곡."""
    P = hcs_music.piano; n = int((sec + 3) * SR); x = np.zeros(n); b = 60 / 66
    ch = [(45, 52, 57, 60, 64), (41, 48, 53, 57, 60), (48, 52, 55, 60, 64), (43, 50, 55, 59, 62)]
    mel = [76, 74, 72, 71, 72, 69, 67, 69, 79, 76, 74, 72, 74, 71, 69, 67]
    def put(y, at):
        i = int(at * SR); s = y[: max(0, n - i)]; x[i:i + len(s)] += s
    bar = 0
    while bar * 4 * b < sec:
        c = ch[bar % 4]; t0 = bar * 4 * b
        put(P(c[0] - 0, 3.6, 0.55), t0)
        for j, m in enumerate((c[1], c[2], c[3], c[4], c[3], c[2], c[3])):
            put(P(m, 2.2, 0.28), t0 + (j + 1) * b / 2)
        for j in range(2):
            put(P(mel[(bar * 2 + j) % 16], 3.0, 0.62), t0 + j * 2 * b + 0.02)
        bar += 1
    x = reverb(x[: int(sec * SR)])
    return x / np.abs(x).max() * g


def bus(total, voices, fx, beds):
    """voices=[(배열, 시작)], fx=[(초, sfx 이름, 크기)], beds=[(배열, 시작)]"""
    n = int(total * SR); out = np.zeros(n); rng = np.random.default_rng(8)
    def put(x, at, g=1.0):
        i = int(at * SR); s = x[: max(0, n - i)]; out[i:i + len(s)] += s * g
    for x, at in beds:
        put(x, at)
    for at, name, g in fx:
        put(MY[name](rng) if name in MY else sfx.FX[name](rng), at, g * 0.22)
    for x, at in voices:
        put(x, at)
    return np.tanh(out / 0.6) * 0.6


def make_cover(pic, g, title, out, ty=930, view=(.5, .5, 1.0), tag=None):
    """인스타 격자에서도 제목이 보이는 표지."""
    t = TMP / "cov.mp4"
    shots([dict(pic=pic, d=0.1, a=view, g=g, vig=.75)], [(0, 1, text(title=title, ty=ty, tag=tag))], t)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(t), "-frames:v", "1", "-q:v", "2", str(out)], check=True)
