"""빠른 소식 편의 짧은 기타 음(voice/stac.flac)을 만든다. 실제로 녹음한 기타(FreePats Spanish Classical Guitar, CC0)를 짧게 끊은 것 여덟 개를 0.5초 간격으로 늘어놓는다.
사용: python3 cue2.py SpanishClassicalGuitar-20190618.sf2. 한 번 만들어 두면 다시 돌릴 일이 없다."""
import sys, struct, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; H = pathlib.Path(__file__).resolve().parent; P = [52, 55, 57, 59, 60, 62, 64, 71]
raw = open(sys.argv[1], "rb").read(); smp = raw.index(b"smpl") + 8; sh = raw.index(b"shdr"); n = struct.unpack("<I", raw[sh + 4:sh + 8])[0] // 46; S = []
for i in range(n - 1): a, b, la, lb, rate, pitch, corr, link, typ = struct.unpack("<IIIIIBbHH", raw[sh + 8 + 46 * i + 20: sh + 8 + 46 * i + 46]); S.append((pitch + corr / 100, rate, a, b))
o = np.zeros(int(len(P) * .5 * SR))
for k, m in enumerate(P):
    s = min(S, key=lambda s: (abs(s[0] - m), s[2])); x = np.frombuffer(raw[smp + 2 * s[2]: smp + 2 * s[3]], "<i2").astype(float) / 32768; q = s[1] / SR * 2 ** ((m - s[0]) / 12); y = np.interp(np.arange(int(.22 * SR)) * q, np.arange(len(x)), x); y /= np.abs(y).max() + 1e-9; y *= np.exp(-np.arange(len(y)) / SR * 15); y[-800:] *= np.linspace(1, 0, 800); i = int(k * .5 * SR); o[i:i + len(y)] = y * .7
sf.write(H / "voice" / "stac.flac", sosfilt(butter(2, 120, "hp", fs=SR, output="sos"), o), SR, subtype="PCM_16")
