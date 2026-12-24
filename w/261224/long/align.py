# 음성 일곱 묶음을 문장으로 나누고 섹션마다 잘라 새 시간표를 만든다.
import sys, json
from pathlib import Path
import numpy as np, librosa, soundfile as sf
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "261213"), str(HERE.parents[2] / "tools")]
import narr
from script_L1 import SECS
SR = 48000
G = [["intro", "r12"], ["r11", "r10"], ["r09", "r08"], ["r07", "r06"], ["r05", "r04"], ["r03", "r02"], ["r01", "table", "outro"]]
BY = {s["id"]: s for s in SECS}
GAP = 0.85          # 섹션 사이 쉼(엽전 소리 자리)
LEAD = 0.6
out, t, buf, gaps = [], LEAD, [np.zeros(int(LEAD * SR), np.float32)], []
for i, ids in enumerate(G):
    f = HERE.parent / f"voice/L1_{i}.mp3"
    y, _ = librosa.load(str(f), sr=SR, mono=True)
    tx = [l for k in ids for l in BY[k]["lines"]]
    seg, dur = narr.segments(f, len(tx), tx)
    n = 0
    for k in ids:
        L = BY[k]["lines"]; s = seg[n:n + len(L)]; n += len(L)
        a, b = max(0, s[0][0] - 0.06), min(dur, s[-1][1] + 0.12)
        c = y[int(a * SR):int(b * SR)].copy(); m = int(0.03 * SR)
        c[:m] *= np.linspace(0, 1, m); c[-m:] *= np.linspace(1, 0, m)
        out.append(dict(id=k, start=t, lines=[[round(t + p - a, 3), round(t + q - a, 3)] for p, q in s]))
        g = 3.5 if k == "table" else 7.0 if k == "outro" else 1.3 if k == "r02" else GAP
        buf += [c, np.zeros(int(g * SR), np.float32)]
        t += len(c) / SR; out[-1]["voice_end"] = t; t += g; out[-1]["end"] = t
v = np.concatenate(buf); sf.write(HERE / "voice_L1.wav", v, SR)
json.dump(out, open(HERE / "time_L1.json", "w"), indent=1)
print("총", round(t, 1), len(v) / SR)
for o in out:
    print(o["id"], round(o["start"], 1), round(o["end"], 1), [round(q - p, 1) for p, q in o["lines"]])
