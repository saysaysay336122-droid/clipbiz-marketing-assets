"""점심 얘깃거리 소리. 10초(96BPM 네 마디)가 끊김 없이 이어진다. 악기 소리까지 코드로 만든 직접 작곡이라 남의 음원이 없다."""
import numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import butter, sosfilt
SR = 48000; N = SR * 10; B = SR * 60 / 96; rng = np.random.default_rng(3); mix = np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(x, beat, g=1, pan=0):
    i = int(beat * B) % N; idx = (i + np.arange(len(x))) % N; a = (pan + 1) * np.pi / 4
    np.add.at(mix, (idx, 0), x * g * np.cos(a)); np.add.at(mix, (idx, 1), x * g * np.sin(a))
def pluck(m, d=1.4, bright=.45):  # 나일론 줄
    n = int(SR * d); p = int(SR / hz(m)); b = rng.uniform(-1, 1, p); b = np.convolve(np.r_[b, b], np.ones(5) / 5, "same")[:p]; o = np.empty(n); o[:p] = b
    for i in range(p, n, p):
        prev = o[i - p:i]; q = .996 * ((1 - bright * .5) * prev + bright * .5 * np.roll(prev, 1)); o[i:i + p] = q[:min(p, n - i)]
    return o * np.minimum(1, np.arange(n) / 60) * np.linspace(1, 0, n) ** .6
def mallet(m, d=.9):
    t = np.arange(int(SR * d)) / SR; f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 18) + .08 * np.sin(2 * np.pi * f * 9.5 * t) * np.exp(-t * 40)) * np.minimum(1, t / .002)
def bass(m, d=.7):
    t = np.arange(int(SR * d)) / SR; f = hz(m); return np.tanh(1.5 * (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t))) * np.exp(-t * 3.2) * np.minimum(1, t / .006)
def hiss(d, hp, k): x = rng.standard_normal(int(SR * d)); x = sosfilt(butter(4, hp, "hp", fs=SR, output="sos"), x); return x * np.exp(-np.arange(len(x)) / SR * k)
CH = [(48, [64, 67, 71, 74]), (45, [64, 67, 72, 76]), (50, [65, 69, 72, 76]), (43, [65, 69, 71, 74])]
for b, (r, c) in enumerate(CH):
    o = 4 * b
    for k, (at, v) in enumerate([(0, .9), (1.5, .7), (2.5, .8), (3.5, .55)]):
        for j, n in enumerate(c[:3]): put(pluck(n - 12 if j == 0 else n, 1.1), o + at + .012 * j, .30 * v, -.25)
    for at, n, v in [(0, r, 1), (1.5, r + 7 if b != 3 else r + 4, .6), (2, r, .85), (3.5, r + (2 if b in (0, 2) else 0), .5)]: put(bass(n - 12), o + at, .34 * v)
    for i in range(8): put(hiss(.06, 6000, 70), o + i * .5 + (.02 if i % 2 else 0), .045 if i % 2 else .022, .35)
    for at in (1, 3): put(hiss(.11, 1800, 38), o + at, .07, .05)
for at, n, v in [(0, 79, .8), (.5, 76, .55), (1, 79, .7), (2, 83, .8), (3, 79, .55), (4, 81, .8), (4.5, 76, .5), (5.5, 72, .6), (6.5, 76, .6), (8, 81, .8), (8.5, 77, .55), (9, 81, .7), (10, 84, .85), (11, 81, .55), (12, 83, .8), (12.5, 79, .55), (13.5, 77, .65), (14.5, 74, .6)]: put(mallet(n), at, .34 * v, .2)
# 짧은 울림을 돌려서 더한다(끝과 처음이 이어진다)
ir = rng.standard_normal((int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6.5)[:, None]; ir = sosfilt(butter(2, [400, 5000], "bp", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([np.fft.irfft(np.fft.rfft(mix[:, c]) * np.fft.rfft(ir[:, c], N), N) for c in (0, 1)], 1); x = mix + .22 * wet
for _ in range(3): x = x * 10 ** ((-16 - pl.Meter(SR).integrated_loudness(np.tile(x, (2, 1)))) / 20); x = np.tanh(x / .8) * .8
sf.write("tone.flac", x, SR, subtype="PCM_24"); print("peak", 20 * np.log10(np.abs(x).max()).round(3), "LUFS", round(pl.Meter(SR).integrated_loudness(np.tile(x, (2, 1))), 1), "이음매", np.abs(x[0] - x[-1]).max().round(4))
