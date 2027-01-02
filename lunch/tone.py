"""점심 얘깃거리 소리. 10초(96BPM 네 마디)가 끊김 없이 이어진다. 곡은 직접 적고, 악기는 실제로 녹음한 기타(FreePats Spanish Classical Guitar, CC0)만 쓴다.
사용: python3 tone.py SpanishClassicalGuitar-20190618.sf2   (https://freepats.zenvoid.org/Guitar/acoustic-guitar.html)
평소에는 만들어 둔 tone.flac을 그대로 쓴다."""
import sys, struct, numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; N = SR * 10; B = SR * 60 / 96; rng = np.random.default_rng(11)
raw = open(sys.argv[1], "rb").read(); smp = raw.index(b"smpl") + 8; sh = raw.index(b"shdr"); n = struct.unpack("<I", raw[sh + 4:sh + 8])[0] // 46; S = []
for i in range(n - 1):
    r = raw[sh + 8 + 46 * i: sh + 54 + 46 * i]; nm = r[:20].split(b"\0")[0].decode("latin1"); a, b, la, lb, rate, pitch, corr, link, typ = struct.unpack("<IIIIIBbHH", r[20:46]); S.append((pitch + corr / 100, rate, a, b, typ, nm))
def load(s): return np.frombuffer(raw[smp + 2 * s[2]: smp + 2 * s[3]], "<i2").astype(float) / 32768
def note(m, dur, v):
    near = min(S, key=lambda s: (abs(s[0] - m), s[2])); x = load(near); q = near[1] / SR * 2 ** ((m - near[0]) / 12); k = min(int(len(x) / q) - 2, int((dur + .25) * SR)); y = np.interp(np.arange(k) * q, np.arange(len(x)), x)
    y /= np.abs(y[:SR // 2]).max() + 1e-9; rel = int(.22 * SR); y[-rel:] *= np.linspace(1, 0, rel) ** 1.5
    if v < .6: y = sosfilt(butter(1, 2200 + 5000 * v, fs=SR, output="sos"), y)  # 여리게 뜯으면 덜 밝다
    return y * v
mix = np.zeros((N, 2))
def put(y, beat, pan, hum=.006):
    i = int((beat * B + rng.normal(0, hum) * SR)) % N; idx = (i + np.arange(len(y))) % N; a = (pan + 1) * np.pi / 4; np.add.at(mix, (idx, 0), y * np.cos(a)); np.add.at(mix, (idx, 1), y * np.sin(a))
beat = 60 / 96
CH = [(48, [55, 59, 64]), (45, [55, 60, 64]), (50, [57, 60, 65]), (43, [53, 59, 62])]  # 다장조 1, 6, 2, 5도. 마지막이 처음으로 풀린다
for b, (r, c) in enumerate(CH):
    o = 4 * b; put(note(r, 1.9 * beat, .50), o, -.15); put(note(r if b % 2 else r + 7, 1.2 * beat, .34), o + 2, -.15)
    for at, v in [(.5, .42), (1.5, .50), (2.5, .40), (3, .46), (3.5, .34)]:
        for j, m in enumerate(c): put(note(m, .55 * beat, v * (.9 + .05 * j)), o + at + .014 * j, -.3)
for at, d, m, v in [(0, 1, 76, .72), (1, .5, 79, .6), (1.5, 1.4, 83, .74), (3, .9, 79, .56), (4, 1, 81, .7), (5, .5, 79, .52), (5.5, 1.8, 76, .64), (8, .5, 77, .66), (8.5, .5, 79, .56), (9, 1.4, 81, .74), (10.5, .5, 84, .7), (11, .9, 81, .58), (12, 1, 83, .72), (13, .5, 81, .52), (13.5, .9, 79, .6), (14.5, 1.3, 74, .58)]: put(note(m, d * beat, v), at, .3)
ir = rng.standard_normal((int(.7 * SR), 2)) * np.exp(-np.arange(int(.7 * SR)) / SR * 8)[:, None]; ir = sosfilt(butter(2, [350, 4500], "bp", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([np.fft.irfft(np.fft.rfft(mix[:, c]) * np.fft.rfft(ir[:, c], N), N) for c in (0, 1)], 1); x = mix + .16 * wet
x = np.tile(x, (3, 1)); x = sosfilt(butter(2, 95, "hp", fs=SR, output="sos"), x, axis=0)[N:2 * N]
g = lambda y: pl.Meter(SR).integrated_loudness(np.tile(y, (2, 1)))
for _ in range(3): x = x * 10 ** ((-16 - g(x)) / 20); x = np.tanh(x / .85) * .85
sf.write("tone.flac", x, SR, subtype="PCM_24"); X = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(N, 1 / SR)
print("음원", len(S), "최고", round(20 * np.log10(np.abs(x).max()), 1), "dB, 음량", round(g(x), 1), "이음매", round(float(np.abs(x[0] - x[-1]).max()), 4), "120Hz 아래", round(X[f < 120].sum() / X.sum() * 100, 1), "%, 3kHz 위", round(X[f > 3000].sum() / X.sum() * 100, 1), "%")
