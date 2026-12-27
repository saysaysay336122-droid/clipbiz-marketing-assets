# 문장 조각을 다시 이어 편마다 음성 파일을 만든다. 1위 앞에는 쉼을 길게 둔다.
import json, librosa, numpy as np, soundfile as sf
from read_scripts import E
t = json.load(open("timing.json")); IV = {g: json.load(open(f"tmp/iv_{g}.json")) for g in "ab"}
FIX = {("R1_firstmonth", 11): (30.19, 33.52), ("R1_firstmonth", 12): (33.60, 35.02), ("R2_hard2026", 8): (68.94, 69.93), ("R2_hard2026", 9): (69.96, 70.74), ("R2_hard2026", 15): (84.58, 88.10), ("R3_apart", 0): (88.22, 91.17),
       ("R3_apart", 1): (91.34, 93.97), ("R3_apart", 2): (94.10, 95.26), ("R5_turnaway", 1): (45.15, 46.35), ("R5_turnaway", 2): (46.61, 50.46), ("R5_turnaway", 5): (55.62, 56.72), ("R5_turnaway", 6): (56.93, 59.95), ("R5_turnaway", 7): (60.16, 61.13), ("R5_turnaway", 8): (61.17, 61.94),
       ("R6_lent", 0): (76.83, 79.63), ("R6_lent", 1): (79.86, 81.70), ("R6_lent", 2): (81.86, 82.94), ("R6_lent", 3): (83.17, 86.80), ("R6_lent", 4): (87.01, 88.14), ("R6_lent", 5): (88.34, 91.41), ("R6_lent", 6): (91.62, 92.75), ("R6_lent", 7): (92.94, 94.90), ("R6_lent", 8): (94.98, 95.66), ("R6_lent", 9): (95.70, 96.64), ("R6_lent", 10): (96.86, 98.80), ("R6_lent", 11): (98.88, 102.18), ("R6_lent", 14): (107.56, 109.95),
       ("R4_store", 9): (21.32, 22.16), ("R4_store", 8): (20.66, 21.30), ("R4_store", 11): (26.54, 29.70), ("R4_store", 12): (29.80, 34.24)}
Yw = {g: librosa.load(f"voice/{g}.wav", sr=48000)[0] for g in "ab"}; sr = 48000; out = {}
def piece(y, a, b):
    s = y[max(0, int((a - .04) * sr)):int((b + .07) * sr)].copy(); f = int(.012 * sr); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); return s
ca, cb = t["cta"]
for k in E:
    g = t[k]["src"]; prev = 0; P = []; st = []; cur = .02; R = E[k]["rows"]
    for i, (a, b) in enumerate(t[k]["seg"]):
        if (k, i) in FIX: a, b = FIX[(k, i)]
        else:
            c = [x[0] for x in IV[g] if abs(x[0] - a) < .5 and x[0] >= prev - .02]; a = min(c, key=lambda x: abs(x - a)) if c else max(a, prev + .02)
            d = [x[1] for x in IV[g] if abs(x[1] - b) < .5 and x[1] > a]; b = min(d, key=lambda x: abs(x - b)) if d else b
        prev = b; s = piece(Yw[g], a, b); st.append((round(cur, 3), round(cur + len(s) / sr, 3))); P.append(s); cur += len(s) / sr
        tx = R[i][0]; gap = .85 if tx.endswith(("일위는,", "좋은 띠는,")) else .30 if i + 1 < len(R) and (R[i + 1][3] and R[i + 1][1] == "" or R[i + 1][0] == "홍책사 한 수.") else .16
        P.append(np.zeros(int(gap * sr))); cur += int(gap * sr) / sr
    s = piece(Yw["a"], ca, cb); st.append((round(cur, 3), round(cur + len(s) / sr, 3))); P.append(s); cur += len(s) / sr
    y = np.concatenate([np.zeros(int(.02 * sr))] + P + [np.zeros(int(.35 * sr))]); sf.write(f"voice/{k}.wav", y, sr); out[k] = dict(st=st, total=round(len(y) / sr, 3)); print(k, out[k]["total"])
json.dump(out, open("cut.json", "w"))
