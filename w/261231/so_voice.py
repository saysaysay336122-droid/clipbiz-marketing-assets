# 소한 편 낭독 세 토막을 받아 소리만 뽑고, 문장과 목소리 높이와 말하는 때를 확인한다.
# 사용: python3 so_voice.py a.mp4 b.mp4 c.mp4 나갈폴더. 통과하면 so_a.wav, so_b.wav, so_c.wav, so_cue.json 을 쓴다.
import sys, json, re, subprocess, difflib, wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
SAY = ["대한이 소한 집에 놀러 갔다가 얼어 죽었대요. 이름은 대한이 더 큰데, 더 추운 건 소한이래요.",
       "진짜로 재 보면요. 47년 동안 대한이 더 추웠던 해가 23번, 소한이 더 추웠던 해가 24번. 딱 한 번 차이예요.",
       "오늘 밤 11시 10분, 소한이에요. 이름 작다고 얕보지 말고, 목도리 하나 더 하고 나가세요."]
NUM = [("사십칠", "47"), ("스물세", "23"), ("스물네", "24"), ("열한", "11"), ("십분", "10분"), ("소환", "소한"), ("대안", "대한")]
def norm(t):
    t = re.sub(r"[^가-힣0-9]", "", t)
    for a, b in NUM: t = t.replace(a, b)
    return t
out = Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True); m = WhisperModel("small", compute_type="int8"); cue, f0s, ok = {}, [], True
for i, src in enumerate(sys.argv[1:4]):
    k = "abc"[i]; w = out / f"so_{k}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "48000", "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse,loudnorm=I=-17:TP=-2:LRA=11,aresample=48000", str(w)], check=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(w), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], stdout=subprocess.PIPE).stdout; a = np.frombuffer(r, np.int16).astype(np.float32) / 32768
    seg = list(m.transcribe(a, language="ko", word_timestamps=True)[0]); txt = " ".join(s.text.strip() for s in seg); W = [x for s in seg for x in s.words]
    rate = difflib.SequenceMatcher(None, norm(SAY[i]), norm(txt)).ratio(); F = []
    for j in range(0, len(a) - 800, 800):
        g = a[j:j + 800]
        if np.sqrt((g ** 2).mean()) < .02: continue
        g = g - g.mean(); c = np.correlate(g, g, "full")[799:]; q = 53 + int(np.argmax(c[53:228]))
        if c[q] > .35 * c[0]: F.append(16000 / q)
    f0 = float(np.median(F)); f0s.append(f0); print(k, round(len(a) / 16000, 2), "초  일치", round(rate, 3), " 높이", round(f0), "Hz ", txt); ok &= rate >= .93
    def at(*keys, last=False):
        h = [x.start for x in W if any(y in x.word for y in keys)]; return float(h[-1] if last else h[0]) if h else None
    if k == "a": v = {"a2": at("이름")}
    elif k == "b": v = {"t47": at("47", "사십"), "t23": at("23", "스물세"), "t24": at("24", "스물네"), "one": at("딱")}
    else: v = {"name": at("이름"), "scarf": at("목도리")}
    cue.update({x: round(float(y), 2) for x, y in v.items() if y is not None})
if max(f0s) / min(f0s) > 1.22: ok = False; print("목소리 높이가 토막마다 다름")
print("때", cue); (out / "so_cue.json").write_text(json.dumps(cue)); print("통과" if ok else "다시 들을 것"); sys.exit(0 if ok else 1)
