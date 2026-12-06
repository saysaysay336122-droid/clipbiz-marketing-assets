"""카드 쇼츠 화면(<ID>_s<n>.png)을 이어 9:16 쇼츠 영상을 만든다. 장마다 천천히 다가가고 0.35초 교차 전환, 자체 제작 음악."""
import json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from music import make_track

import os
TAG = os.environ.get("TAG", "v2")
spec = json.loads(Path(f"cards_{TAG}_spec.json").read_text(encoding="utf-8"))
X = 0.35

def dur(s):
    if s["type"] == "cover":
        return 2.4
    if s["type"] == "cta":
        return 4.2
    txt = "".join(str(v) for k, v in s.items() if k not in ("type",))
    return max(3.2, min(6.0, 2.2 + len(txt) * 0.03))

def build(cid, style):
    card = spec[cid]
    ds = [dur(s) for s in card["slides"]]
    tmp = Path(tempfile.mkdtemp())
    segs = []
    for i, d in enumerate(ds, 1):
        n = int(round(d * 30))
        seg = tmp / f"{i}.mp4"
        vf = (f"scale=2160:3840,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d}", "-i", f"out/{cid}_{TAG}_s{i}.png", "-vf", vf,
                        "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(seg)], check=True)
        segs.append((seg, n / 30))
    # 교차 전환
    inputs, fc, last, off = [], [], "0:v", 0.0
    for i, (seg, d) in enumerate(segs):
        inputs += ["-i", str(seg)]
    for i in range(1, len(segs)):
        off += segs[i - 1][1] - X
        out = f"v{i}"
        fc.append(f"[{last}][{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[{out}]")
        last = out
    total = sum(d for _, d in segs) - X * (len(segs) - 1)
    wav = tmp / "m.wav"
    make_track(total + 0.5, str(wav), style=style, seed=hash(cid) % 97)
    out = Path(f"short/{cid}_{TAG}_short.mp4")
    pre = tmp / "pre.mp4"
    out.parent.mkdir(exist_ok=True)
    fc.append(f"[{len(segs)}:a]atrim=0:{total:.3f},afade=t=in:d=0.3,afade=t=out:st={total-1.2:.3f}:d=1.2,volume=0.55,loudnorm=I=-16:TP=-2,alimiter=limit=0.7:level=false[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", str(wav), "-filter_complex", ";".join(fc),
                    "-map", f"[{last}]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-r", "30", str(pre)], check=True)
    # 고음질 과표본으로 최고점을 -1dBFS 아래로 묶는다
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-c:v", "copy",
                    "-af", "aresample=192000,alimiter=limit=0.56:level=false:attack=2:release=40,aresample=48000",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    print(cid, round(total, 1), out.stat().st_size)

for cid in sys.argv[1:]:
    build(cid, "playful" if cid.startswith(("HC", "HN")) else "bright")
