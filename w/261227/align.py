import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent/"261224c"), str(H.parent/"261213"), str(H.parents[1]/"tools")]
import subprocess, re, difflib, librosa, numpy as np, narr
from read_scripts import E, CTA
D = "영일이삼사오육칠팔구"
def kn(m):
    n = int(m.group()); 
    if n == 0: return "영"
    o = ""
    for u, z in ((1000, "천"), (100, "백"), (10, "십"), (1, "")):
        d, n = divmod(n, u)
        if d: o += ("" if d == 1 and u > 1 else D[d]) + z
    return o
def nz(t):
    t = re.sub(r"\d+", kn, t.replace(",", ""))
    return narr._norm(t).replace("육월", "유월").replace("십월", "시월")
def align(w, tx):
    from faster_whisper import WhisperModel
    y, sr = librosa.load(str(w), sr=16000); iv = librosa.effects.split(y, top_db=36, frame_length=1024, hop_length=256) / sr
    sg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(y, language="ko", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, initial_prompt="열두 띠, 쥐띠, 소띠, 호랑이띠, 토끼띠, 용띠, 뱀띠, 말띠, 양띠, 원숭이띠, 닭띠, 개띠, 돼지띠. 홍책사 한 수.")
    ch, ts, raw = [], [], []
    for g in sg:
        raw.append(g.text)
        for x in g.words:
            q = nz(x.word)
            for i, c in enumerate(q): ch.append(c); ts.append((x.start + (x.end - x.start) * i / len(q), x.start + (x.end - x.start) * (i + 1) / len(q)))
    print("받아쓰기:", " ".join(raw))
    sc = [nz(t) for t in tx]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, "".join(sc), "".join(ch), autojunk=False).get_matching_blocks():
        for k in range(n): m[a + k] = b + k
    pos, raw2 = 0, []
    for t in sc:
        ks = [k for k in range(pos, pos + len(t)) if k in m]
        if ks: a = ts[m[ks[0]]][0] - .13 * (ks[0] - pos); b = ts[m[ks[-1]]][1] + .13 * (pos + len(t) - 1 - ks[-1])
        else: a = b = None; print("!! 못 맞춤", t)
        pos += len(t); raw2.append([a, b])
    out = []
    for i, (a, b) in enumerate(raw2):
        if a is None:
            a = raw2[i-1][1] + .1; b = next(z[0] for z in raw2[i+1:] if z[0] is not None) - .1
        c = min(iv[:, 0], key=lambda x: abs(x - a)); d = min(iv[:, 1], key=lambda x: abs(x - b)); out.append([float(c if abs(c - a) < .35 else a), float(d if abs(d - b) < .35 else b)])
    return out
G = {"a": ["R1_firstmonth", "R2_hard2026", "R3_apart"], "b": ["R4_store", "R5_turnaway", "R6_lent"]}
out = {}
for g, ks in G.items():
    w = H/f"voice/{g}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(H/f"voice/{g}.mp3"),"-af","highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000","-ac","1",str(w)],check=True)
    tx = [r[0] for k in ks for r in E[k]["rows"]] + ([CTA] if g == "a" else [])
    s = align(w, tx); i = 0
    for k in ks:
        n = len(E[k]["rows"]); out[k] = dict(src=g, seg=s[i:i+n]); i += n
    if g == "a": out["cta"] = s[-1]
json.dump(out, open(H/"timing.json","w"))
for k in E:
    s = out[k]["seg"]; print(k, round(s[-1][1]-s[0][0],1)); 
    for (a,b),r in zip(s,E[k]["rows"]): print("  %.2f-%.2f (%.2f) %s"%(a-s[0][0],b-s[0][0],b-a,r[0][:26]))
print(out["cta"])
