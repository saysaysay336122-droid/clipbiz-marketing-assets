# 홍책사 '가족 생년표' 쇼츠(2026-12-13). 8~11초 한 화면, 반복 재생에 맞춘 형식.
# 근거(경쟁 쇼츠 184편, 2026-12 한국 유튜브): 10초 안 중간값 8,680회, 20~30초 432회.
# 제목에 부모, 가족, 자식이 들어간 편 중간값 6,871회(없는 편 1,794회). 가족 생년을 찾게 해 보내기를 부른다.
# 사용: python3 tbl.py ID [음성주소]
import subprocess
import sys
import urllib.request
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))
import hcs_music  # noqa: E402
import sfx  # noqa: E402
from tables import TABLES, TT  # noqa: E402

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/noto/"
SERIF = FD + "NotoSerifCJK-Bold.ttc"
SANS_B = FD + "NotoSansCJK-Bold.ttc"
SANS = FD + "NotoSansCJK-Regular.ttc"
REFS = ROOT / "w/refs_backup_261213"
TMP = HERE / "tmp"
OUT = HERE / "out"
BG = (20, 30, 27)
GOLD = (226, 188, 112)
FG = (244, 240, 230)
MUTE = (165, 172, 166)
LINE = (92, 84, 60)
CX = 500


def F(p, s):
    return ImageFont.truetype(p, s, index=1)


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def fit(d, s, p, size, maxw, mn=30):
    while size > mn and tw(d, s, F(p, size)) > maxw:
        size -= 2
    return F(p, size)


def years(t, lo, hi):
    i = TT.index(t)
    return [y for y in range(lo, hi + 1) if (y - 4) % 12 == i]


def background():
    im = Image.new("RGB", (W, H), BG)
    px = np.array(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 300) / 600) ** 2)) * 26
    px += glow[..., None] * np.array([1.0, 0.85, 0.55])
    vig = 1 - 0.35 * (((xx - 540) / 760) ** 2 + ((yy - 960) / 1200) ** 2)
    px *= np.clip(vig, 0.55, 1)[..., None]
    return Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))


def layers(tb):
    """바탕(제목 포함), 줄마다 그림, 아래 한 수 칸."""
    base = background()
    d = ImageDraw.Draw(base)
    # 맨 위 작은 꼬리표
    tf = F(SANS_B, 34)
    tag = tb.get("tag", "2027 정미년")
    w = tw(d, tag, tf)
    d.rounded_rectangle((CX - w // 2 - 22, 168, CX + w // 2 + 22, 222), radius=27, outline=GOLD, width=3)
    d.text((CX - w // 2, 172), tag, font=tf, fill=GOLD)
    h1, h2 = tb["hook"]
    f1 = fit(d, h1, SERIF, 78, 900, 50)
    f2 = fit(d, h2, SERIF, 84, 900, 50)
    d.text((CX - tw(d, h1, f1) // 2, 250), h1, font=f1, fill=FG)
    d.text((CX - tw(d, h2, f2) // 2, 250 + int(f1.size * 1.3)), h2, font=f2, fill=GOLD)
    rows = tb["rows"]
    n = len(rows)
    big = n > 6
    top, bottom = (458, 1432) if big else (500, 1290)
    rh = (bottom - top) // n
    if tb["kind"] != "years":
        lf0 = F(SERIF, min(56, int(rh * 0.5)))
        xt = 80 + max(tw(d, a, lf0) for a, _ in rows) + 34
    rimgs = []
    for k, r in enumerate(rows):
        im = Image.new("RGBA", (W, rh), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        if k < n - 1:
            dr.line([(70, rh - 2), (930, rh - 2)], fill=LINE + (255,), width=2)
        if tb["kind"] == "years":
            t, lo, hi = r[:3]
            lf = F(SERIF, min(70, int(rh * 0.42)))
            dr.text((80, rh // 2 - int(lf.size * 0.62)), r[3] if len(r) > 3 else f"{t}띠", font=lf, fill=GOLD)
            ys = [f"{y % 100:02d}" for y in years(t, lo, hi)]
            s = "  ".join(ys) + "년생"
            yf = fit(dr, s, SANS_B, min(64, int(rh * 0.4)), 930 - 330, 30)
            dr.text((330, rh // 2 - int(yf.size * 0.66)), s, font=yf, fill=FG)
        else:  # 짧은 글 표: (왼쪽, 오른쪽)
            a, b = r
            dr.text((80, rh // 2 - int(lf0.size * 0.62)), a, font=lf0, fill=GOLD)
            bf = fit(dr, b, SANS_B, min(46, int(rh * 0.46)), 940 - xt, 26)
            dr.text((xt, rh // 2 - int(bf.size * 0.66)), b, font=bf, fill=FG)
        rimgs.append((im, top + k * rh))
    # 아래: 근거 한 줄, 홍책사 한 수(사진과 글)
    low = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    dl = ImageDraw.Draw(low)
    bf = fit(dl, tb["basis"], SANS, 30, 860, 22)
    dl.text((CX - tw(dl, tb["basis"], bf) // 2, 8), tb["basis"], font=bf, fill=MUTE)
    face = Image.open(REFS / tb.get("face", "mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg")).convert("RGB")
    fw = face.width
    c = face.crop((int(fw * 0.18), int(face.height * 0.12), int(fw * 0.82), int(face.height * 0.12) + int(fw * 0.64)))
    c = c.resize((150, 150), Image.LANCZOS)
    m = Image.new("L", (150, 150), 0)
    ImageDraw.Draw(m).ellipse((2, 2, 148, 148), fill=255)
    low.paste(c, (90, 80), m)
    dl.ellipse((88, 78, 242, 232), outline=GOLD, width=3)
    vf = F(SANS, 20)
    dl.text((120, 236), "가상인물", font=vf, fill=MUTE)
    hf = F(SANS_B, 36)
    dl.text((270, 92), "홍책사 한 수", font=hf, fill=GOLD)
    tf2 = fit(dl, tb["hansu"], SANS_B, 46, 930 - 270, 28)
    dl.text((270, 146), tb["hansu"], font=tf2, fill=FG)
    return base, rimgs, low


def render_video(tb, vwav, out):
    base, rimgs, low = layers(tb)
    n = len(rimgs)
    vlen = 0.0
    if vwav:
        vlen = librosa.get_duration(path=str(vwav))
    total = max(tb.get("dur", 8.5 if n <= 6 else 11.0), vlen + 3.2)
    N = int(round(total * FPS))
    # 첫 화면부터 표 전체가 보이게(멈추고 찾게), 금빛 띠가 줄을 따라 내려가며 시선을 끈다
    basearr = np.array(base.convert("RGB")).astype(np.float32)
    for ra, y0 in rimgs:
        ra = np.array(ra)
        al = ra[..., 3:4].astype(np.float32) / 255
        reg = basearr[y0:y0 + ra.shape[0]]
        reg[:] = reg * (1 - al) + ra[..., :3] * al
    larr = np.array(low)
    al = larr[..., 3:4].astype(np.float32) / 255
    ly = 1440 if n > 6 else 1300
    reg = basearr[ly:ly + larr.shape[0]]
    reg[:] = reg * (1 - al) + larr[..., :3] * al
    t_rows = [0.2 + k * min(1.1, (total - 1.5) / max(1, n)) for k in range(n)]
    t_low = t_rows[-1] + 0.8
    ys = [y for _, y in rimgs]
    rh = rimgs[1][1] - rimgs[0][1] if n > 1 else 790
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-vf", f"zoompan=z='1+0.035*on/{N}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                             str(TMP / f"{tb['id']}_v.mp4")], stdin=subprocess.PIPE)
    gold = np.array(GOLD, np.float32)
    for f in range(N):
        t = f / FPS
        fr = basearr.copy()
        k = max([i for i, t0 in enumerate(t_rows) if t >= t0] or [0])
        if t < t_low + 0.6:
            y0 = ys[k]
            a = 0.16 * min(1.0, (t - t_rows[k]) / 0.2 if t >= t_rows[k] else 0)
            fr[y0 + 4:y0 + rh - 4, 60:940] = fr[y0 + 4:y0 + rh - 4, 60:940] * (1 - a) + gold * a
        proc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    # 소리: 음악, 첫 소리 엽전, 줄마다 톡, 한 수에 종
    mw = TMP / f"{tb['id']}_music.wav"
    hcs_music.make(total, [(0, total, tb.get("music", "theme"), tb.get("key", "F"))], str(mw), room=0.2)
    ev = [(0.0, "coin", 0.85)] + [(t0, "pop", 0.35) for t0 in t_rows] + [(t_low, "chime", 0.5)]
    bed = TMP / f"{tb['id']}_bed.wav"
    sfx.mix(total, str(bed), music=str(mw), music_gain=0.55, events=ev)
    yb, sr = sf.read(bed)
    mix = yb * (0.34 if vwav else 0.8)
    if vwav:
        yv, _ = librosa.load(str(vwav), sr=sr)
        off = int(0.12 * sr)
        seg = yv[: len(mix) - off]
        mix[off: off + len(seg)] += seg
    mix = np.tanh(mix / 0.95) * 0.95
    aw = TMP / f"{tb['id']}_mix.wav"
    sf.write(aw, mix, sr)
    sys.path.insert(0, str(HERE))
    from narr import loudnorm
    loudnorm(TMP / f"{tb['id']}_v.mp4", aw, out)
    return total


def voice(tb, url):
    raw = TMP / f"{tb['id']}_tts.mp3"
    if not raw.exists():
        urllib.request.urlretrieve(url, raw)
    out = TMP / f"{tb['id']}_voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000",
                    "-ac", "1", str(out)], check=True)
    return out


if __name__ == "__main__":
    tb = TABLES[sys.argv[1]]
    if len(sys.argv) > 2 and sys.argv[2] == "text":
        print(tb["tts"])
    else:
        vw = voice(tb, sys.argv[2]) if len(sys.argv) > 2 else None
        out = OUT / f"{tb['id']}.mp4"
        print(out, render_video(tb, vw, out))
