"""읽는 소리 사이에 놓는 기타 소리 세 개를 만든다(voice/cue_a, cue_b, cue_end.flac). 실제로 녹음한 기타(FreePats Spanish Classical Guitar, CC0). 한 번 만들어 두면 다시 돌릴 일이 없다.
사용: python3 cue.py SpanishClassicalGuitar-20190618.sf2"""
import sys, struct, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; H = pathlib.Path(__file__).resolve().parent
raw = open(sys.argv[1], "rb").read(); smp = raw.index(b"smpl") + 8; sh = raw.index(b"shdr"); n = struct.unpack("<I", raw[sh + 4:sh + 8])[0] // 46; S = []
for i in range(n - 1):
    r = raw[sh + 8 + 46 * i: sh + 54 + 46 * i]; a, b, la, lb, rate, pitch, corr, link, typ = struct.unpack("<IIIIIBbHH", r[20:46]); S.append((pitch + corr / 100, rate, a, b))
def note(m, dur, v):
    near = min(S, key=lambda s: (abs(s[0] - m), s[2])); x = np.frombuffer(raw[smp + 2 * near[2]: smp + 2 * near[3]], "<i2").astype(float) / 32768; q = near[1] / SR * 2 ** ((m - near[0]) / 12); k = min(int(len(x) / q) - 2, int(dur * SR)); y = np.interp(np.arange(k) * q, np.arange(len(x)), x)
    y /= np.abs(y[:SR // 2]).max() + 1e-9; rel = int(.35 * dur * SR); y[-rel:] *= np.linspace(1, 0, rel) ** 1.6; return y * v
def make(ns, T, name):
    o = np.zeros(int(T * SR))
    for t, m, d, v in ns: y = note(m, d, v); i = int(t * SR); k = min(len(y), len(o) - i); o[i:i + k] += y[:k]
    o = sosfilt(butter(2, 110, "hp", fs=SR, output="sos"), o); o *= .5 / np.abs(o).max(); sf.write(H / "voice" / name, o, SR, subtype="PCM_16"); print(name, T)
make([(0, 64, .9, .8), (.11, 71, 1.1, .7)], 1.3, "cue_a.flac"); make([(0, 62, .9, .8), (.11, 69, 1.1, .7)], 1.3, "cue_b.flac"); make([(0, 48, 2.4, .7), (.05, 55, 2.4, .55), (.10, 64, 2.4, .6), (.15, 71, 2.4, .55), (.21, 76, 2.4, .6)], 2.6, "cue_end.flac")
