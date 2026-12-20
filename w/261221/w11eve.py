# 정월대보름 편을 전날 저녁(02-20)에 올리는 판으로 다시 만든다. 아침 풍속이라 당일 저녁에 올리면 쓸 수 없다.
import subprocess, sys
from pathlib import Path
import wfirst
from wfirst import HERE, tables3, tbl3, librosa
src = HERE / "src"
tbl3.HERE, tbl3.TMP, tbl3.OUT = HERE, HERE / "tmp", HERE / "pub"
stock = tbl3.STOCK
e = next(x for x in tables3.EP if x["id"] == "W11_daeboreum")
e = dict(e, id="W11_daeboreum_eve", date="2027-02-20", tag="내일 정월대보름", hook=("내일 정월대보름", "아침에 이 순서대로"), ig=("내일 아침엔", "이름 불러도 대답 금지"))
al = [x["id"] for x in tables3.EP]
vw = tbl3.TMP / "W11_eve_voice.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice/W11_daeboreum_eve.mp3"), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
v = librosa.get_duration(path=str(vw))
i = al.index("W11_daeboreum")
print("yt", v, tbl3.yt(e, i, vw, v), flush=True)
tbl3.STOCK = src
g = dict(e, igbg=("W11", 0), vlabel=(300, 560)); g.pop("bgzoom", None); g.pop("bgoff", None)
print("ig", tbl3.ig(g, i, vw, v), flush=True)
