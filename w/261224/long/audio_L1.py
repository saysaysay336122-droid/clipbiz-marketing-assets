# 긴 영상 1편 소리: 음성 위에 자체 음악과 엽전 소리를 얹고 -14 LUFS로 맞춘다.
import sys, json
from pathlib import Path
import numpy as np, soundfile as sf, librosa
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(HERE.parent), str(ROOT / "w/261219b"), str(ROOT / "w/261213")]
import hcs_music, sfx
import tbl6
T = json.load(open(HERE / "time_L1.json")); total = T[-1]["end"]
ST = [("theme", "F"), ("romance", "F"), ("romance", "D"), ("theme", "G"), ("romance", "G")]
secs, ev = [], []
g = [(0, 0), (1, 3), (4, 6), (7, 9), (10, 11), (12, 12), (13, 14)]
for k, (a, b) in enumerate(g):
    secs.append((max(0, T[a]["start"] - .4 if k else 0), T[b]["end"] - (.4 if k < len(g) - 1 else 0), *ST[k % len(ST)]))
for o in T:
    if o["id"].startswith("r"):
        ev.append((o["start"] - .42, "coin", .9 if o["id"] != "r01" else 1.0))
ev += [(T[-2]["start"] - .35, "ding", .5), (T[-1]["start"] - .35, "coin", .7), (T[-1]["voice_end"] + .3, "logo", .6)]
r1 = next(o for o in T if o["id"] == "r01"); ev.append((r1["start"] + .9, "chime", .7))
mw = HERE / "tmp_music.wav"; bed = HERE / "tmp_bed.wav"
hcs_music.make(total, secs, str(mw), room=.2)
sfx.mix(total, str(bed), music=str(mw), music_gain=.24, events=sorted(ev))
b, sr = sf.read(bed); b = b if b.ndim > 1 else np.stack([b, b], 1)
v, _ = librosa.load(str(HERE / "voice_L1.wav"), sr=sr); v = v * (10 ** (-17 / 20) / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)))
n = min(len(b), len(v)); m = b * .25; m[:n] += v[:n, None]
m[-int(2.5 * sr):] *= np.linspace(1, 0, int(2.5 * sr))[:, None]
m = np.tanh(m / .95) * .95
raw = HERE / "tmp_mix.wav"; sf.write(raw, m, sr); tbl6.master(raw, HERE / "a_L1.wav")
print(total, sf.info(HERE / "a_L1.wav"))
