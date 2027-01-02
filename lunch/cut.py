"""사람이 직접 읽은 녹음을 대본대로 잘라 voice.py와 같은 꼴(폴더/번호.wav, timing.json)로 만든다.
사용: python3 cut.py 녹음파일 대본.json 폴더 [대본2.json 폴더2 ...]
같은 문장을 여러 번 읽었으면 대본과 가장 잘 맞고 높낮이가 살아 있는 것을 고른다. 한 대목의 두 문장은 되도록 같은 번에 읽은 것을 쓴다.
녹음 원본과 자른 소리는 저장소에 올리지 않는다"""
import sys, json, re, pathlib, subprocess, tempfile, numpy as np, soundfile as sf
sys.argv, A = sys.argv[:1] + ["", "", "n"], sys.argv[1:]
from voice import key, dist, model
SR = 48000
NUM = {"십일": "11", "열한": "11", "열": "10", "스물세": "23", "다섯": "5", "여섯": "6", "일곱": "7", "네": "4", "두": "2", "한": "1", "아홉": "9", "백": "100", "이십": "20", "사십": "40", "오십구": "59", "오십만": "50만", "이천이십칠": "2027", "열네": "14", "사흘": "사흘"}
def variants(s):
    """받아쓰기가 숫자로 적을 수 있어 숫자로 바꾼 꼴도 함께 견준다"""
    t = s.replace("퍼센트", "%")
    for a, b in sorted(NUM.items(), key=lambda q: -len(q[0])): t = re.sub(rf"(^|\s){a}(?=\s?(시|분|년|명|번|%|만|켤레|개|대|월|일))", rf"\g<1>{b}", t)
    return {key(s), key(t)}
def load(f, clean=True):
    af = "highpass=f=70" + (",afftdn=nr=12:nf=-50:tn=1" if clean else ""); g = tempfile.mktemp(suffix=".wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", str(SR), "-af", af, g], check=True); return sf.read(g)[0]
def words(x):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    M = WhisperModel(model("mobiuslabsgmbh/faster-whisper-large-v3-turbo", "mobiuslabsgmbh/faster-whisper-large-v3-turbo"), device="cpu", compute_type="int8"); y = resample_poly(x, 1, 3).astype(np.float32); y = y / max(.05, np.abs(y).max()) * .9
    return [w for s in M.transcribe(y, language="ko", beam_size=5, word_timestamps=True, vad_filter=True, condition_on_previous_text=False)[0] for w in s.words]
def finds(W, sent):
    V = variants(sent); n = min(map(len, V)); K = [key(w.word) for w in W]; out = []
    for i in range(len(W)):
        t, best = "", None
        for j in range(i, min(len(W), i + 30)):
            t += K[j]
            if len(t) > n * 1.6 + 4: break
            if len(t) < n * .5: continue
            e = min(dist(t, v) / len(v) for v in V)
            if best is None or e < best[0] - 1e-9: best = (e, i, j)
        if best and best[0] < .34: out.append(best)
    keep = []
    for c in sorted(out):
        if all(c[2] < k[1] or c[1] > k[2] for k in keep): keep.append(c)
    return sorted(keep, key=lambda c: c[1])
def edge(x, a, b):
    """말의 앞뒤 끝을 소리 크기로 다시 잡는다"""
    w = int(.01 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")); th = max(np.percentile(e, 20) * 3, np.percentile(e, 95) * .035); i, j = int(a * SR), min(len(x) - 1, int(b * SR)); lo, hi = max(0, i - int(.18 * SR)), min(len(x), j + int(.35 * SR)); q = np.flatnonzero(e[lo:hi] > th); return (lo + q[0] - int(.025 * SR), lo + q[-1] + int(.09 * SR)) if len(q) else (i, j)
def lively(x):
    import parselmouth
    v = parselmouth.Sound(x, SR).to_pitch(time_step=.01, pitch_floor=65, pitch_ceiling=330).selected_array["frequency"]; v = v[v > 0]; return (float(np.median(v)), float(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10)))) if len(v) > 8 else (0, 0)
def main(src, pairs):
    x = load(src); W = words(x); print("받아쓰기:", " ".join(w.word.strip() for w in W)); miss = 0
    for sj, out in pairs:
        out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); T = {}; rate = []
        for e in json.loads(pathlib.Path(sj).read_text()):
            C = [finds(W, s) for s in e["say"]]
            if not all(C): print(e["id"], "찾지 못함:", [s for s, c in zip(e["say"], C) if not c]); miss += 1; continue
            best = None
            for first in C[0]:
                pick, cost = [first], first[0] * 4
                for c in C[1:]:
                    nx = min(c, key=lambda q: q[0] * 4 + (.0 if 0 < q[1] - pick[-1][2] <= 2 else .35)); cost += nx[0] * 4 + (.0 if 0 < nx[1] - pick[-1][2] <= 2 else .35); pick.append(nx)
                seg = [edge(x, W[i].start, W[j].end) for _, i, j in pick]; part = [x[a:b] for a, b in seg]; wid = np.mean([lively(p)[1] for p in part]); cost -= .05 * min(wid, 11)
                print(e["id"], round(W[pick[0][1]].start, 1), "초부터", "비용", round(cost, 2), "폭", round(wid, 1), [round(p[0], 2) for p in pick])
                if best is None or cost < best[0]: best = (cost, pick, seg, part)
            _, pick, seg, part = best; y = []; cut = []
            for k, p in enumerate(part):
                f = int(.012 * SR); p = p.copy(); p[:f] *= np.linspace(0, 1, f); p[-f * 3:] *= np.linspace(1, 0, f * 3); rms = np.sqrt((p ** 2).mean()); p *= .08 / max(rms, 1e-4)
                if k: gap = np.clip((seg[k][0] - seg[k - 1][1]) / SR if 0 < pick[k][1] - pick[k - 1][2] <= 2 else .3, .18, .42); cut.append(round(sum(map(len, y)) / SR + gap / 2, 2)); y.append(np.zeros(int(gap * SR)))
                y.append(p)
            y = np.concatenate(y); y = np.clip(y, -.98, .98); sf.write(out / f"{e['id']}.wav", y, SR); n = len(key("".join(e["say"]))); rate.append((n, len(y) / SR)); T[e["id"]] = dict(len=len(y) / SR, cut=cut, heard=" ".join(W[i].word.strip() for p in pick for i in range(p[1], p[2] + 1)))
        (out / "timing.json").write_text(json.dumps(T, ensure_ascii=False, indent=1)); print(out, "대목", len(T), "초당", round(sum(a for a, _ in rate) / max(.1, sum(b for _, b in rate)), 2))
    print("빠진 대목", miss)
if __name__ == "__main__": main(A[0], list(zip(A[1::2], A[2::2])))
