"""양 손님 음악(직접 작곡, 남의 음원 없음). 느긋한 보사노바가 흐르다가 양이 쳐다볼 때마다 뚝 끊긴다."""
import sys, pathlib, numpy as np, soundfile as sf
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1] / "tools")]
import importlib.util as iu
sp = iu.spec_from_file_location("gm", H.parents[0] / "270101g/music.py"); gm = iu.module_from_spec(sp); sp.loader.exec_module(gm); gm.T = H / "tmp"; play, fx, SR, sc, sfx = gm.play, gm.fx, gm.SR, gm.sc, gm.sfx
from pedalboard import HighpassFilter, LowpassFilter, Reverb, Compressor
def bossa(home, total, b, tag, tune=True):
    gt, vb, bs, dr, wh = [], [], [], [], []; cho = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [55, 59, 62, 65]]; rt = [41, 40, 38, 43]
    for m in range(int((total - home) / (4 * b)) + 1):
        o = home + m * 4 * b; c = cho[m % 4]
        for s in (0, 1.5, 3) if m % 2 == 0 else (.5, 2, 3.5): gt += [(o + s * b + j * .008, .42 * b, n + 12, .55) for j, n in enumerate(c)]
        bs += [(o, 1.4 * b, rt[m % 4], .76), (o + 1.5 * b, .45 * b, rt[m % 4] + 7, .55), (o + 2 * b, 1.4 * b, rt[m % 4] + 7, .70), (o + 3.5 * b, .45 * b, rt[m % 4], .55)]
        dr += [(o + s * b / 2, .1, 42, .36 if s % 2 else .50) for s in range(8)] + [(o + s * b, .1, 37, .6) for s in ((0, 1.5, 3) if m % 2 == 0 else (1, 2.5))] + [(o, .1, 36, .6), (o + 2 * b, .1, 36, .5)]
    mel = [(0, 1, 84), (1, .5, 83), (1.5, 1.5, 79), (3.5, .5, 81), (4, 1, 83), (5, .5, 81), (5.5, 2, 76), (8, 1, 81), (9, .5, 79), (9.5, 1.5, 74), (11.5, .5, 76), (12, 1, 79), (13, 1, 77), (14, 2, 74)]
    for k in range(3): vb += [(home + (s + 16 * k) * b, d * b * 1.2, n, .66) for s, d, n in mel if home + (s + 16 * k) * b < total]
    wh = [(t, d * .8, n, .40) for t, d, n, _ in vb]
    return fx(play("gtr" + tag, 24, gt, total) * 1.0 + play("vib" + tag, 11, vb, total) * .95 + play("whi" + tag, 78, wh, total) * .30 + play("bas" + tag, 32, bs, total) * 1.15 + play("brh" + tag, 0, dr, total, drum=True) * .55, HighpassFilter(45), LowpassFilter(10500), Compressor(-18, 2, 8, 120), Reverb(room_size=.25, wet_level=.1, dry_level=.9))
def bleat(sec=.7, f0=420, seed=1):
    """아기 양 울음"""
    from scipy.signal import butter, sosfilt
    g = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; vib = np.sin(2 * np.pi * (8.6 + .8 * np.sin(2 * np.pi * .9 * t)) * t); f = f0 * (1 + .10 * np.exp(-t * 9) - .14 * (t / sec) ** 2 + .032 * vib) * (1 + .005 * np.cumsum(g.standard_normal(n)) / np.sqrt(n)); ph = np.cumsum(f) / SR
    x = 2 * (ph % 1) - 1 + .5 * np.sin(4 * np.pi * ph) + g.standard_normal(n) * .14; y = np.zeros(n)
    for fc, bw, a in ((760, 220, .9), (1250, 260, 1.0), (2300, 340, .75), (3300, 460, .4), (4600, 800, .15)): y += sosfilt(butter(2, [fc - bw / 2, fc + bw / 2], "bandpass", fs=SR, output="sos"), x) * a
    o = np.clip(t / .07, 0, 1) ** 1.3 * np.clip((sec - t) / .22, 0, 1) ** .8 * (1 - .38 * (vib * .5 + .5)); y = np.tanh(y * o * 2); return y / np.abs(y).max()
def sound(F, out):
    n = int(F.E * SR); b = F.B; y = np.zeros((n, 2)); g = np.random.default_rng(5)
    m = bossa(F.DOOR, F.E, b, "1")[:n]; w = bossa(F.WAKE + .27, F.E, b, "2")[:n]; t = np.arange(n) / SR
    gate = ((t >= F.DOOR) & (t < F.SOFA2)) | ((t >= F.FR) & (t < F.FR2)) | ((t >= F.BATH) & (t < F.ASK)); lev = np.where(t > F.BED, .62, 1.0) * gate; k = int(.012 * SR); lev = np.convolve(lev, np.ones(k) / k, "same"); m = m / np.abs(m).max() * .5; w = w / np.abs(w).max() * .55; y += m * lev[:, None]; y += w * (t >= F.WAKE + .25)[:, None]
    def put(s, t, v, dur=None, pan=0.):
        s = np.repeat(s[:, None], 2, 1) if s.ndim == 1 else s; s = s * v * np.array([min(1, 1 - pan), min(1, 1 + pan)])
        if dur: q = int(dur * SR); s = s[:q].copy(); f = int(min(q, len(s)) * .4); s[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(t * SR); e = min(n, i + len(s)); y[i:e] += s[:e - i]
    def cin(name, t, v, dur=None, pan=0.): s = sc.sound(name); put(np.stack([np.interp(np.arange(0, len(s) / sc.SR, 1 / SR), np.arange(len(s)) / sc.SR, s[:, q]) for q in (0, 1)], 1), t, v, dur, pan)
    def old(fn, t, v, k=1., dur=None, pan=0.): s = getattr(sfx, fn)(g); put(np.interp(np.arange(0, len(s) / 44100 / k, 1 / SR), np.arange(len(s)) / 44100 / k, s), t, v, dur, pan)
    def tone(f, t, v, d=.9): q = np.arange(int(d * SR)) / SR; put((np.sin(2 * np.pi * f * q) + .35 * np.sin(4 * np.pi * f * q) + .12 * np.sin(6 * np.pi * f * q)) * np.exp(-q * 4.2) * np.clip(q / .004, 0, 1), t, v)
    tone(659.3, .03, .42); tone(523.3, .46, .42, 1.1)                                   # 딩 동
    put(bleat(.62, 430, 1), F.A2 + .03, .42); old("thunk", F.DOOR - .06, .5, .8); cin("clank", F.DOOR - .04, .10, .3)
    for i, (q, *_) in enumerate(F.DROP): cin("plink", q + .26, .20, .5, -.2 + .08 * i); cin("coinx", q + .26, .06, .4)
    for t0 in (.35, .78): old("click", F.SOFA + t0, .4, 1.2)
    old("tapestop", F.SOFA2 - .02, .34, 1.5, .45); cin("cricket", F.SOFA2 + .38, .16, .72)     # 쳐다보면 뚝
    for i in range(4): cin("paper", F.FR + .08 + i * .2, .10, .18)
    old("tapestop", F.FR2 - .02, .34, 1.7, .4); [old("click", F.FR2 + .36 + i * .17, .28, .7) for i in range(3)]  # 아삭아삭
    for i in range(5): cin("coinx", F.BATH + .1 + i * .23, .07, .5)
    old("pop", F.BATH2, .42, 2.1); old("pop", F.BATH2 + .11, .36, 2.6)                       # 오리 삑
    for i in range(3): old("tick", F.ASK + .18 + i * F.B, .55)
    tone(1046.5, F.WAKE, .30, .8); tone(1568, F.WAKE + .07, .22, .9); put(bleat(.85, 395, 7), F.WAKE + 1.62, .36); cin("shimmer", F.WAKE + .30, .18)
    import pyloudnorm as pl; from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4): y = y * 10 ** ((-14.3 - pl.Meter(SR).integrated_loudness(y)) / 20); pk = np.abs(y).max(1); q = 10 ** (-2.2 / 20); gg = np.minimum(1, q / np.maximum(maximum_filter1d(pk, 480), 1e-6)); y = y * np.minimum(gaussian_filter1d(gg, 120), q / np.maximum(pk, 1e-6))[:, None]
    f = int(.25 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(out, y, SR, subtype="PCM_24"); return y
if __name__ == "__main__":
    import film as F; y = sound(F, H / "tmp/mix.wav")
    for a, b in ((0, 1), (1, F.DOOR), (F.DOOR, F.SOFA2), (F.SOFA2, F.FR), (F.FR, F.FR2), (F.FR2, F.BATH), (F.BATH, F.BED), (F.BED, F.ASK), (F.ASK, F.WAKE), (F.WAKE, F.E)): s = y[int(a * SR):int(b * SR)]; print(f"{a:5.2f}~{b:5.2f}  {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f} dB")
