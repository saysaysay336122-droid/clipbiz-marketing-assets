# 생년 직언 두 편에서 머그잔을 쌓아 든 사진(두 편에 똑같이 쓰임)을 그 말에 맞는 장면으로 바꾼다. 소리와 나머지 장면은 그대로 둔다.
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "261220"))
import drama  # noqa: E402
narr = drama.narr
sp13 = __import__("importlib.util").util
s = sp13.spec_from_file_location("s13", HERE.parent / "261213/scripts.py"); m = sp13.module_from_spec(s); s.loader.exec_module(m)
drama.PIC = HERE / "pic"; narr.TMP = HERE / "tmp"
GR = narr.GRADE
for key, vid, t0, t1, pic, a, b, tag, out in (
        ("B09_dragon", 476994665, 8.4667, 11.9667, "b12", (.5, .5, 1.0), (.5, .46, 1.12), (690, 640), "jik_dragon"),
        ("B12_dog", 465962794, 9.3667, 13.8333, "b27", (.5, .5, 1.0), (.5, .46, 1.10), (430, 640), "jik_dog")):
    d = t1 - t0; seg = HERE / "tmp" / f"{out}_s.mp4"; ov = HERE / "tmp" / f"{out}_o.png"
    drama.shots([dict(pic=pic, d=d + .1, a=a, b=b, vig=.35)], [], seg); narr.overlay(m.SPECS[key], 2, ov, virtual=tag)
    fc = (f"[1]{GR},setpts=PTS-STARTPTS+{t0}/TB[s];[2]format=rgba[o];[0][s]overlay=0:0:enable='between(t,{t0 - .005},{t1 - .02})':eof_action=pass[x];"
          f"[x][o]overlay=0:0:enable='between(t,{t0 - .005},{t1 - .02})',format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/home/claude/v5/vid/{vid}_0.mp4", "-i", str(seg), "-i", str(ov), "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:a", "copy",
                    "-c:v", "libx264", "-preset", "veryfast", "-b:v", "6500k", "-maxrate", "8000k", "-bufsize", "12000k", "-movflags", "+faststart", "-map_metadata", "-1", str(HERE / "pub" / f"{out}.mp4")], check=True)
    print(out)
