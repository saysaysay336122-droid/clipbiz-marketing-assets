# 인스타판을 읽을 수 있는 속도로 다시 렌더한다(2026-12-21 대표 지적 '글자 읽기 전에 다음 장면으로 넘어감').
# 첫 장면 2.2초, 줄마다 글자 수에 맞춘 시간(tbl3.ig_steps), 다 열린 뒤 3초 유지. 결과는 pub/ID_igr.mp4.
# 사용: python3 igr.py N1229_party W01 W04 W11eve ...   (N은 tables4 편, W는 2월 편, W11eve는 대보름 전날 판)
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
B = HERE.parent / "261219b"
sys.path[:0] = [str(B), str(HERE.parent / "261220"), str(HERE)]
import librosa, tbl3, tables3, tables4

tbl3.IG_SUFFIX = "_igr"
AF = ("silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
      "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000")


def voice(src, name):
    vw = HERE / "tmp" / f"{name}_voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", AF, "-ac", "1", str(vw)], check=True)
    return vw, librosa.get_duration(path=str(vw))


def n_ep(i):
    tbl3.HERE, tbl3.TMP, tbl3.OUT, tbl3.STOCK = HERE, HERE / "tmp", HERE / "pub", HERE / "src"
    al = [e["id"] for e in tables4.EP]
    vw, vl = voice(HERE / "voice" / f"{i}.mp3", i)
    return tbl3.ig(tables4.BY[i], al.index(i) + 2, vw, vl)


def w_old(k):  # W04, W15, W17: 12-20에 플로우 영상으로 첫 장면을 바꾼 편(저장소 w/261219b)
    tbl3.HERE, tbl3.TMP, tbl3.OUT, tbl3.STOCK = B, B / "tmp", B / "pub", Path("/home/claude/v2/stock")
    al = [e["id"] for e in tables3.EP]
    e = next(x for x in tables3.EP if x["id"].startswith(k))
    vw, vl = voice(B / "voice" / f"{e['id']}.mp3", e["id"])
    return tbl3.ig(e, al.index(e["id"]), vw, vl)


def w11eve():
    tbl3.HERE, tbl3.TMP, tbl3.OUT, tbl3.STOCK = HERE, HERE / "tmp", HERE / "pub", HERE / "src"
    e = next(x for x in tables3.EP if x["id"] == "W11_daeboreum")
    e = dict(e, id="W11_daeboreum_eve", date="2027-02-20", tag="내일 정월대보름", hook=("내일 정월대보름", "아침에 이 순서대로"),
             ig=("내일 아침엔", "이름 불러도 대답 금지"), igbg=("W11", 0), vlabel=(300, 560))
    e.pop("bgzoom", None); e.pop("bgoff", None)
    vw, vl = voice(HERE / "voice/W11_daeboreum_eve.mp3", "W11_eve")
    return tbl3.ig(e, [x["id"] for x in tables3.EP].index("W11_daeboreum"), vw, vl)


if __name__ == "__main__":
    import wfirst
    for a in sys.argv[1:]:
        if a.startswith("N"):
            r = n_ep(a)
        elif a in ("W04", "W15", "W17"):
            r = w_old(a)
        elif a == "W11eve":
            r = w11eve()
        else:
            wfirst.main([a])
            r = "wfirst"
        print("OK", a, r, flush=True)
