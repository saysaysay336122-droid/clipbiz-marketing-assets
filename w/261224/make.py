# 사용: python3 make.py yt|ig ID ...   (IG는 얼굴 장면으로 시작하는 판, 파일 꼬리 _ig)
import sys, subprocess, librosa
import tbl6 as T
from tables6 import BY, EP
import tables3
T.TMP.mkdir(exist_ok=True); T.OUT.mkdir(exist_ok=True)
al = [e["id"] for e in EP]
kind, ids = sys.argv[1], sys.argv[2:] or al
for i in ids:
    if i == "X1_jan_rank":
        ep = dict(tables3.BY[i], igbg=("P09", 0), vlabel=(700, 520), ig=("1월 운 1위 띠가", "우리 중에 있대요")); idx = 0; src = T.ROOT / "w/261219b/voice/X1_jan_rank.mp3"
    else:
        ep, idx = BY[i], al.index(i) + 1; src = T.HERE / "voice" / f"{i}.mp3"
    vw = T.TMP / f"{i}_{kind}_voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                    "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
    vl = librosa.get_duration(path=str(vw))
    print("OK", i, kind, round(vl, 2), T.yt(ep, idx, vw, vl) if kind == "yt" else T.ig(ep, idx, vw, vl), flush=True)
