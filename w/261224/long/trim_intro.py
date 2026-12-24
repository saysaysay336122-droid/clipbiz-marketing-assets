# 첫 안내가 27초로 길어 두 문장을 뺀다(처음 30초에 떠나는 사람을 줄이려고). 나머지 시각을 당긴다.
import json, numpy as np, soundfile as sf
from pathlib import Path
H = Path(__file__).resolve().parent
T = json.load(open(H / "time_L1_a.json")); v, sr = sf.read(H / "voice_L1_a.wav")
L = T[0]["lines"]; mid = lambda i: (L[i - 1][1] + L[i][0]) / 2
cuts = [(mid(3), mid(4)), (mid(5), mid(6))]; print(cuts, sum(b - a for a, b in cuts))
keep, p = [], 0.0
f = int(.012 * sr)
for a, b in cuts + [(len(v) / sr, None)]:
    s = v[int(p * sr):int(a * sr)].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); keep.append(s); p = b
v2 = np.concatenate(keep); sf.write(H / "voice_L1.wav", v2, sr)
sh = lambda t: round(t - sum(b - a for a, b in cuts if t >= b - 1e-6), 3)
T[0]["lines"] = [x for i, x in enumerate(L) if i not in (3, 5)]
for o in T:
    o["lines"] = [[sh(a), sh(b)] for a, b in o["lines"]]
    for k in ("start", "end", "voice_end"): o[k] = sh(o[k])
json.dump(T, open(H / "time_L1.json", "w"), indent=1)
print(len(v2) / sr, T[-1]["end"], T[0]["lines"])
print(" ".join(f"{o['id']} {int((o['start']-.4)//60)}:{int((o['start']-.4)%60):02d}" for o in T))
