"""양이 왔어요 음악(직접 작곡, 남의 음원 없음). 재난 영화 음악이 커지다가 뚝 끊기고, 집 안에서는 승강기에서 나올 법한 느긋한 보사노바가 흐른다."""
import subprocess, pathlib, numpy as np, mido, soundfile as sf
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter, LowpassFilter, LowShelfFilter, HighShelfFilter
SR, SF = 48000, "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"; T = pathlib.Path(__file__).resolve().parent / "tmp"; rng = np.random.default_rng(5)
def play(name, prog, notes, total, drum=False, hum=.006, bank=0):
    ev = []; ch = 9 if drum else 0
    for t, d, n, v in notes: t = max(0, t + rng.normal(0, hum)); ev += [(t, 1, n, int(np.clip(v * 127 + rng.normal(0, 4), 1, 127))), (t + d, 0, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0)); tr.append(mido.Message("program_change", channel=ch, program=prog)); last = 0
    for c in (91, 93): tr.append(mido.Message("control_change", channel=ch, control=c, value=0))
    for t, on, n, v in ev: k = int(round(t * 960)); tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=n, velocity=v, time=k - last)); last = k
    a, b = T / f"{name}.mid", T / f"{name}.wav"; m.save(a); subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-F", str(b), SF, str(a)], check=True, capture_output=True)
    x, _ = sf.read(b, dtype="float32"); n = int(SR * (total + 3)); return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def fx(x, *p): return Pedalboard(list(p))(x.T, SR).T
def make(total, hits, stop, home, end):
    """hits 재난 장면이 바뀌는 때, stop 소리가 끊기는 때, home 집 안 음악이 시작하는 때, end 마지막 말이 뜨는 때"""
    roots = [38, 38, 41, 43, 45]; br, tb, st, ch, tk, tp = [], [], [], [], [], []
    H = list(hits) + [stop]
    for i, (a, b) in enumerate(zip(H, H[1:])):
        r = roots[i % 5]; v = .78 + .05 * i; d = b - a
        tb += [(a, d * .96, r, v), (a, d * .96, r + 7, v * .9), (a, d * .96, r + 12, v)]; br += [(a, d * .5, r + 24, v), (a, d * .5, r + 27 if i % 5 in (0, 1) else r + 28, v * .9), (a, d * .5, r + 31, v)]; ch += [(a, d, r + 24, .5 + .08 * i), (a, d, r + 31, .5 + .08 * i), (a, d, r + 36, .45 + .08 * i)]
        tp += [(a, .5, r, .9)]; k = .118
        for s in range(int(d / k)):
            t = a + s * k; st += [(t, k * .8, r + 24 + [0, 0, 3 if i < 2 else 4, 0, 7, 0, 3 if i < 2 else 4, 0][s % 8], .5 + .07 * i + (.14 if s % 4 == 0 else 0)), (t, k * .8, r + 12, .45 + .06 * i)]
            if s % 2 == 0 or i > 2: tk.append((t, .3, 43 + (s % 3) * 4, (.95 if s % 4 == 0 else .5) * (.7 + .07 * i)))
    L, n = H[-2], 15; tk += [(L + (stop - L) * (q / n) ** .8, .2, 48, .5 + .5 * q / n) for q in range(n)]
    e = fx(play("tbn", 57, tb, total), LowShelfFilter(120, 3)) * .9 + play("brs", 61, br, total) * .75 + fx(play("str", 48, st, total), HighShelfFilter(4000, 2)) * .8 + play("cho", 52, ch, total) * .7 + play("tko", 116, tk, total) * 1.25 + play("tim", 47, tp, total) * 1.0
    e = fx(e, HighpassFilter(30), Compressor(-16, 3, 5, 110), Reverb(room_size=.7, wet_level=.2, dry_level=.85)); q = int(stop * SR); f = int(.012 * SR); e[q - f:q] *= np.linspace(1, 0, f)[:, None]; e[q:] = 0
    g = np.ones(len(e)); i0, i1 = int(hits[0] * SR), int(stop * SR); g[i0:i1] = np.linspace(.72, 1.0, i1 - i0); e *= g[:, None]
    # 보사노바, 132BPM
    b = 60 / 132; gt, vb, bs, dr = [], [], [], []; cho = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [55, 59, 62, 65]]; rt = [41, 40, 38, 43]; bars = int((total - home) / (4 * b)) + 1
    for m in range(bars):
        o = home + m * 4 * b; c = cho[m % 4]
        for s in (0, 1.5, 3) if m % 2 == 0 else (.5, 2, 3.5): gt += [(o + s * b + j * .008, .42 * b, n + 12, .5) for j, n in enumerate(c)]
        bs += [(o, 1.4 * b, rt[m % 4], .72), (o + 1.5 * b, .45 * b, rt[m % 4] + 7, .5), (o + 2 * b, 1.4 * b, rt[m % 4] + 7, .66), (o + 3.5 * b, .45 * b, rt[m % 4], .5)]
        dr += [(o + s * b / 2, .1, 42, .34 if s % 2 else .46) for s in range(8)] + [(o + s * b, .1, 37, .55) for s in ((0, 1.5, 3) if m % 2 == 0 else (1, 2.5))] + [(o, .1, 36, .55), (o + 2 * b, .1, 36, .45)]
    mel = [(0, 1, 84), (1, .5, 83), (1.5, 1.5, 79), (3.5, .5, 81), (4, 1, 83), (5, .5, 81), (5.5, 2, 76), (8, 1, 81), (9, .5, 79), (9.5, 1.5, 74), (11.5, .5, 76), (12, 1, 79), (13, 1, 77), (14, 2, 74)]
    vb = [(home + s * b, d * b * 1.2, n, .62) for s, d, n in mel if home + s * b < total]
    h = fx(play("gtr", 24, gt, total) * 1.0 + play("vib", 11, vb, total) * .9 + play("bas", 32, bs, total) * 1.1 + play("brh", 40, dr, total, drum=True) * .8, HighpassFilter(45), LowpassFilter(9000), Reverb(room_size=.25, wet_level=.1, dry_level=.9)); q = int(end * SR); h[:int((home - .05) * SR)] = 0; h[q - f:q] *= np.linspace(1, 0, f)[:, None]; h[q:] = 0
    n = int(total * SR); e, h = e[:n], h[:n]; return e / np.abs(e).max() * .85, h / np.abs(h).max() * .5
def bleat(sec=.95, f0=285, seed=1):
    """양 울음 '메에에'를 만든다: 톱니 소리에 떨림을 주고 입안 울림을 입힌다"""
    from scipy.signal import butter, sosfilt
    g = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; vib = np.sin(2 * np.pi * (8.2 + .8 * np.sin(2 * np.pi * .9 * t)) * t); f = f0 * (1 + .10 * np.exp(-t * 9) - .16 * (t / sec) ** 2 + .035 * vib) * (1 + .006 * np.cumsum(g.standard_normal(n)) / np.sqrt(n)); ph = np.cumsum(f) / SR
    x = 2 * (ph % 1) - 1 + .35 * np.sin(4 * np.pi * ph) + g.standard_normal(n) * .22; y = np.zeros(n)
    for fc, bw, a in ((520, 160, .8), (900, 200, 1.0), (1750, 260, .85), (2650, 380, .5), (3900, 700, .2)): y += sosfilt(butter(2, [fc - bw / 2, fc + bw / 2], "bandpass", fs=SR, output="sos"), x) * a
    o = np.clip(t / .09, 0, 1) ** 1.3 * np.clip((sec - t) / .28, 0, 1) ** .8 * (1 - .42 * (vib * .5 + .5)); y = np.tanh(y * o * 2.2); return np.repeat((y / np.abs(y).max())[:, None], 2, 1)
