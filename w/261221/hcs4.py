# 열두 띠 관찰 편 만들기: 사진을 천천히 밀고 들어가는 배경 영상으로 바꾼 뒤 w/261219b/tbl3.py로 유튜브판과 인스타판을 만든다.
# 사용: python3 hcs4.py bg [ID ...]  |  python3 hcs4.py make [ID ...]
import sys
import tables4
sys.modules["tables3"] = tables4
from pathlib import Path
HERE = Path(__file__).resolve().parent
VL = dict(N1229=(790, 500), N1231=(800, 690), N0104=(660, 650), N0105=(640, 650), N0106=(500, 790), N0107=(430, 640), N0108=(640, 500), N0109=(430, 740), N0111=(480, 640), N0112=(690, 740),
          N0113=(440, 690), N0114=(400, 690), N0116=(640, 700), N0117=(610, 610), N0118=(480, 560), N0119=(640, 290), N0120=(500, 430), N0122=(760, 620), N0123=(700, 480), N0124=(400, 660),
          N0125=(700, 620), N0126=(800, 640), N0127=(740, 640), N0128=(560, 690), N0130=(230, 830), N0131=(380, 700), N0201=(720, 800), N0203=(280, 690), N0206=(430, 760), N0209=(650, 830), N0210=(800, 760), N0202=(300, 610), N0204=(790, 690), N0207=(420, 760), N0208=(430, 760))
for e in tables4.EP:
    e["vlabel"] = VL[e["id"].split("_")[0]]


def bg(ids):
    sys.path.insert(0, str(HERE.parent / "261220"))
    import drama
    drama.PIC = HERE / "pic"; (HERE / "src").mkdir(exist_ok=True)
    for e in tables4.EP:
        if ids and e["id"] not in ids:
            continue
        x, y = (e["vlabel"][0] - 90) / 1080, (e["vlabel"][1] + 90) / 1920; x = .5 + (x - .5) * .35; y = min(.52, y + .06); p = f"b{e['photo']:02d}"
        out = HERE / "src" / f"pexels_{e['bg'][0]}.mp4"
        if out.exists():
            continue
        drama.shots([dict(pic=p, d=1.6, a=(.5, .5, 1.0), b=(x, y, 1.07), vig=.45), dict(pic=p, d=10.4, a=(x, y, 1.07), b=(x, y, 1.15), vig=.45)], [], out)
        print("bg", e["id"], flush=True)


def make(ids):
    sys.path.insert(0, str(HERE.parent / "261219b"))
    import subprocess, librosa, tbl3
    tbl3.HERE, tbl3.TMP, tbl3.OUT, tbl3.STOCK = HERE, HERE / "tmp", HERE / "pub", HERE / "src"
    al = [e["id"] for e in tables4.EP]
    for i in ids or al:
        ep, idx = tables4.BY[i], al.index(i) + 2
        vw = tbl3.TMP / f"{i}_voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice" / f"{i}.mp3"), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
        vl = librosa.get_duration(path=str(vw)); print("OK", i, round(vl, 2), tbl3.yt(ep, idx, vw, vl), tbl3.ig(ep, idx, vw, vl), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](sys.argv[2:])
