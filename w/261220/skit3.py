# 콩트 3 '생일이 신고 마감 날인 팀장'(안심클립, 2027-01-27). 영상은 플로우 Veo 3.1 Lite 세 편(src/A, B, C)
import subprocess
import numpy as np
from PIL import Image, ImageDraw
from lib import *  # noqa: F403
SID = "K3_birthday"
CX = 500
# (원본, 시작, 끝, 길이)
CUTS = [("A", 0.0, 3.62, 3.9), ("A", 5.95, 7.98, 3.3), ("B", 0.0, 2.8, 2.8),
        ("B", 4.46, 7.98, 3.52), ("C", 0.85, 4.6, 3.75), ("C", 4.6, 7.96, 4.15)]
st = np.cumsum([0] + [c[3] for c in CUTS]); T_END = float(st[-1])
END = dict(title="안심클립", body="우리 회사 예상 부담금 1분 계산", url="ansimclip.kr",
           small="예상 참고액이며 최종 인정은 한국장애인고용공단이 합니다\n문의 070-8098-9342")
E_LEN = 4.7
TOTAL = round(T_END + E_LEN, 2)


def cap(lines=(), chip=None, who=None, title=None, tag=None, y=1170, name="x"):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = np.zeros((H, W, 4), np.uint8); yy = np.arange(H)[:, None]
    g[..., 3] = np.broadcast_to(np.clip((yy - 900) * 0.16, 0, 110), (H, W)).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g, "RGBA")); d = ImageDraw.Draw(im)
    if title:
        f1, f2 = fit(d, [title[0]], SERIF, 84, 900), fit(d, [title[1]], SERIF, 96, 900)
        d.text((CX - tw(d, title[0], f1) // 2, 838), title[0], font=f1, fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
        d.text((CX - tw(d, title[1], f2) // 2, 954), title[1], font=f2, fill=(255, 214, 120), stroke_width=6, stroke_fill=(0, 0, 0))
    lab = chip or who
    if lab and lines:
        lf = F(SANS_B, 38); lw = tw(d, lab, lf)
        col = BLUE if who else (255, 214, 120)
        d.rounded_rectangle((CX - lw // 2 - 24, y - 74, CX + lw // 2 + 24, y - 14), radius=12, fill=col + (240,))
        d.text((CX - lw // 2, y - 70), lab, font=lf, fill=NAVY)
    if lines:
        f = fit(d, lines, SANS_B, 68, 880, 46)
        for i, s in enumerate(lines):
            d.text((CX - tw(d, s, f) // 2, y + i * int(f.size * 1.36)), s, font=f, fill=WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
    if tag:
        vtag(d, tag)
    p = TMP / f"{SID}_{name}.png"; im.save(p)
    return p


v = {k: vlen(k)[1] for k in "s3_n1 s3_n2 s3_n3 s3_p1 s3_t1 s3_e1".split()}
A1, A2, A3 = 0.35, st[1] + 0.12, st[2] + 0.12
P = st[3] + 0.4
T = st[5] - 0.05
E1 = T_END + 0.3
CAPS = [
    (0, st[1], cap(["올해도 이날이 왔도다"], title=("생일 케이크를", "결재판 위에 올린 이유"), tag=(742, 520), name="a", y=1190)),
    (st[1], st[2], cap(["서류와 함께 초를 불었고"], chip="작년", tag=(742, 520), name="b")),
    (st[2], st[3], cap(["그러하였다"], chip="재작년", tag=(742, 250), name="c")),
    (st[3], P, cap(tag=(60, 236), name="d0")),
    (P, P + 2.08, cap(["팀장님,", "신고 어제 끝냈어요"], who="박 대리", tag=(60, 236), name="d1")),
    (P + 2.08, P + v["s3_p1"] + 0.12, cap(["계산은 안심클립으로", "미리 했고요"], who="박 대리", tag=(60, 236), name="d2")),
    (P + v["s3_p1"] + 0.12, T, cap(["(서류를 찾는 중)"], tag=(60, 236), name="e")),
    (T, T + 1.68, cap(["그럼 나는 이제"], who="팀장", tag=(60, 236), name="f1")),
    (T + 1.68, T_END, cap(["무얼 걱정하며", "초를 분단 말이오"], who="팀장", tag=(60, 236), name="f2")),
]
GR = "eq=contrast=1.03:saturation=1.0"
inp, fc, n = [], "", 0
for i, (s, a, b, L) in enumerate(CUTS):
    inp += ["-ss", f"{a}", "-t", f"{b - a:.3f}", "-i", str(HERE / "src" / f"{s}.mp4")]
    k = L / (b - a)
    sm = ",minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if k > 1.25 else ",fps=30"
    z = "" if i not in (2,) else ",zoompan=z='1+0.05*on/84':x='iw/2-(iw/zoom/2)':y='ih*0.25-(ih/zoom*0.25)':d=1:s=1080x1920:fps=30"
    fc += (f"[{i}:v]setpts={k:.4f}*(PTS-STARTPTS){sm},crop=704:1252:8:14,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5{z},{GR},"
           f"tpad=stop_mode=clone:stop_duration=1,trim=duration={L:.3f},setpts=PTS-STARTPTS,settb=AVTB[c{i}];")
fc += "".join(f"[c{i}]" for i in range(len(CUTS))) + f"concat=n={len(CUTS)}:v=1:a=0[v0];"
m = len(CUTS)
for j, (a, b, p) in enumerate(CAPS):
    inp += ["-loop", "1", "-i", str(p)]
    fc += f"[v{j}][{m + j}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[v{j + 1}];"
fc += f"[v{len(CAPS)}]format=yuv420p[out]"
body = TMP / f"{SID}_body.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "[out]", "-t", f"{T_END:.3f}", "-r", "30",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(body)], check=True)
sp = dict(id=SID, brand="clip", end=END)
ec = narr.endcard(sp, E_LEN, TMP / f"{SID}_endc.mp4")
lst = TMP / f"{SID}_l.txt"; lst.write_text(f"file '{body}'\nfile '{ec}'\n")
vid = TMP / f"{SID}_v.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "16", "-r", "30", "-pix_fmt", "yuv420p", str(vid)], check=True)
rng = np.random.default_rng(5)
D = float(st[4])  # C 시작
pats = [D + (t - 0.85) for t in (1.95, 2.35, 3.0, 3.7)]
ev = [(0.0, "boom", 0.55), (float(st[1]), "whoosh", 0.45), (float(st[1]) + 0.5, "whoosh", 0.3), (float(st[2]), "whoosh", 0.5),
      (float(st[3]), "thunk", 1.0), (float(st[3]) + 0.06, "ding", 0.5)]
ev += [(p, "thunk", 0.55) for p in pats] + [(T_END, "ding", 0.8), (T_END + 0.35, "logo", 0.5)]
wav = mix(SID, TOTAL, [(0, float(st[3]) - 0.45, "theme", "D"), (float(st[3]) + 0.1, T_END, "comedy", "C"), (T_END, TOTAL, "office", "C")],
          [("s3_n1", A1), ("s3_n2", A2), ("s3_n3", A3), ("s3_p1", P), ("s3_t1", T), ("s3_e1", E1)], ev,
          cuts=[(float(st[3]) - 0.45, float(st[3]) + 0.05)], extra=[(float(st[3]) + 0.1, claps(2.6, rng), 0.10)])
out = PUB / f"{SID}.mp4"
finish(vid, wav, out); cover(out, 1.2)
print(SID, TOTAL, [round(float(x), 2) for x in st], {k: round(x, 2) for k, x in v.items()}, "P", round(P, 2), "T", round(T, 2))
