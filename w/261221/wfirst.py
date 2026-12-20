# 2월 편(W) 인스타 첫 장면을 새 한국인 사진으로 바꾼다(2026-12-21). 내용은 w/261219b/tables3.py 그대로. 사용: python3 wfirst.py [ID 앞 세 글자 ...]
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "261219b"), str(HERE.parent / "261220")]
import librosa, tables3, tbl3
P = dict(W01=(36, (800, 560), ("설은 지났는데", "아직도 웃고 있는 사람")), W03=(28, (340, 260), ("엄마가 택배 보내고", "기다리는 한마디")), W05=(61, (760, 760), None),
         W06=(52, (330, 720), ("태어난 해 끝자리에", "복이 이만큼 있대요")), W08=(21, (700, 560), ("나이 들수록 빛나는", "부모님 태어난 달")), W09=(3, (430, 620), None), W10=(4, (560, 480), None),
         W12=(16, (760, 620), None), W13=(1, (430, 760), ("늘 사람이 모이는", "그분은 몇 년생?")), W16=(15, (690, 730), ("올해 힘 나는 달 말고", "쉬어 갈 달도 있어요")), W18=(44, (780, 660), None))
EXTRA = HERE / "wfirst_extra.py"
if EXTRA.exists():
    exec(EXTRA.read_text())


def main(keys):
    import drama
    drama.PIC = HERE / "pic"; src = HERE / "src"; tbl3.HERE, tbl3.TMP, tbl3.OUT, tbl3.STOCK = HERE, HERE / "tmp", HERE / "pub", src
    al = [e["id"] for e in tables3.EP]
    for k in keys or list(P):
        ph, vl, ig = P[k]; e = next(x for x in tables3.EP if x["id"].startswith(k)); out = src / f"pexels_{k}.mp4"
        if not out.exists():
            x, y = (vl[0] - 90) / 1080, (vl[1] + 90) / 1920; x = .5 + (x - .5) * .35; y = min(.52, y + .06); p = f"b{ph:02d}" if isinstance(ph, int) else ph
            drama.shots([dict(pic=p, d=1.6, a=(.5, .5, 1.0), b=(x, y, 1.07), vig=.45), dict(pic=p, d=10.4, a=(x, y, 1.07), b=(x, y, 1.15), vig=.45)], [], out)
        ep = dict(e, igbg=(k, 0), vlabel=vl, ig=ig or e["ig"]); ep.pop("bgzoom", None); ep.pop("bgoff", None); vw = tbl3.TMP / f"{e['id']}_voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE.parent / "261219b/voice" / f"{e['id']}.mp3"), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
        print("OK", e["id"], tbl3.ig(ep, al.index(e["id"]), vw, librosa.get_duration(path=str(vw))), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
