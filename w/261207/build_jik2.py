"""홍책사 생년 직언 편집(사진 콘티와 완성본 공용).
사용: python3 build_jik.py 설계서.json 출력.mp4 [--animatic] [--still 초,초]
--animatic: 샷마다 시작 사진을 천천히 키워 보여 주고(목소리 없음) 효과음과 음악만 얹는다.
기본: clips/샷ID.mp4 생성 클립을 사용 구간대로 잇고 클립 소리(대사)를 살린다.
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "/home/claude/clipbiz-marketing-assets/tools")
import hcs_music  # noqa: E402
import sfx as SFX  # noqa: E402

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
GOLD = (255, 205, 110)
WORK = "/home/claude/jik01"  # spec["work"]가 있으면 그 값
_FC, _OV, _CL = {}, {}, {}
END = {}


def F(path, size):
    k = (path, size)
    if k not in _FC:
        f = None
        for i in range(10):
            f = ImageFont.truetype(path, size, index=i)
            if "KR" in f.getname()[0]:
                break
        _FC[k] = f
    return _FC[k]


def cover(im, z=1.0, cy=0.5):
    iw, ih = im.size
    s = max(W / iw, H / ih) * z
    nw, nh = int(iw * s), int(ih * s)
    r = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - W) // 2
    y0 = int((nh - H) * cy)
    return r.crop((x0, y0, x0 + W, y0 + H))


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def text_c(d, y, s, f, fill, stroke=6):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))


def ov_label():
    if "label" not in _OV:
        im = layer()
        d = ImageDraw.Draw(im)
        t = "가상인물"
        f = F(FR, 28)
        w = d.textlength(t, font=f)
        d.rounded_rectangle((28, 44, 28 + w + 30, 92), 12, fill=(0, 0, 0, 120))
        d.text((43, 50), t, font=f, fill=(255, 255, 255, 220))
        _OV["label"] = im
    return _OV["label"]


def fit(d, lines, size, maxw=980):
    """가장 긴 줄이 화면 폭 안에 들어오도록 글자 크기를 줄인다(모든 줄 같은 크기)."""
    while size > 48 and max(d.textlength(l, font=F(FB, size)) for l in lines) > maxw:
        size -= 2
    return size


def ov_head(lines, basis=None, y0=210):
    """위쪽 큰 제목(첫 줄 금색). basis가 있으면 아래쪽 어두운 띠 안에 작은 근거 한 줄."""
    key = ("head", tuple(lines), basis, y0)
    if key not in _OV:
        im = layer()
        d = ImageDraw.Draw(im)
        y = y0
        sz = fit(d, lines, 84)
        for i, l in enumerate(lines):
            text_c(d, y, l, F(FB, sz), GOLD + (255,) if i == 0 else (255, 255, 255, 255), 7)
            y += int(sz * 1.33)
        if basis:
            f = F(FB, 40)
            w = d.textlength(basis, font=f)
            d.rounded_rectangle(((W - w) / 2 - 28, 1560, (W + w) / 2 + 28, 1636), 20, fill=(0, 0, 0, 150))
            d.text(((W - w) / 2, 1570), basis, font=f, fill=(255, 235, 200, 245))
        _OV[key] = im
    return _OV[key]


def ov_low(lines, yc=1300):
    key = ("low", tuple(lines), yc)
    if key not in _OV:
        im = layer()
        d = ImageDraw.Draw(im)
        y = yc - (len(lines) - 1) * 46
        sz = fit(d, lines, 70)
        for l in lines:
            text_c(d, y, l, F(FB, sz), (255, 255, 255, 255), 7)
            y += 96
        _OV[key] = im
    return _OV[key]


def coin(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(214, 170, 80))
    d.ellipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), fill=(186, 140, 58))
    h = r * 0.32
    d.rectangle((cx - h, cy - h, cx + h, cy + h), fill=(28, 22, 16))


def endcard(lt, bg_path):
    if "end" not in _OV:
        bg = cover(Image.open(bg_path).convert("RGB")).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.38))
        full = bg.copy()
        d = ImageDraw.Draw(full)

        def c(t, f, y, fill):
            w = d.textlength(t, font=f)
            d.text(((W - w) / 2, y), t, font=f, fill=fill)
        c("2027 한 수", F(FB, 60), 940, GOLD)
        c(END.get("line", "다 하려 말고, 하나만 크게"), F(FB, 62), 1030, (255, 255, 255))
        f2 = F(FB, 50)
        u = "hongchaksa.kr/2027"
        w = d.textlength(u, font=f2)
        d.rounded_rectangle((540 - w / 2 - 36, 1170, 540 + w / 2 + 36, 1258), 44, fill=(255, 205, 110))
        c(u, f2, 1180, (30, 24, 16))
        c(END.get("sub", "내 생일로 보는 2027, 요약은 무료예요"), F(FR, 38), 1300, (235, 235, 235))
        c("홍책사는 가상인물이에요. 재미와 자기 성찰을 위한 풀이예요.", F(FR, 28), 1760, (200, 200, 200))
        _OV["end"] = full
        _OV["end_bg"] = bg
    if lt >= 0.45:
        img = _OV["end"].copy()
        d = ImageDraw.Draw(img)
        coin(d, 540, 760, 92)
        return img
    k = 1 - (1 - lt / 0.45) ** 3
    img = _OV["end"].copy()
    d = ImageDraw.Draw(img)
    coin(d, 540, int(-120 + (760 + 120) * k), int(92 * (0.7 + 0.3 * k)))
    return img


class Clip:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.cache = {}

    def at(self, t):
        i = max(0, min(self.n - 1, int(t * self.fps)))
        if i not in self.cache:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, fr = self.cap.read()
            if not ok:
                fr = np.zeros((1280, 720, 3), np.uint8)
            self.cache = {i: Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))}
        return self.cache[i]


def shot_at(spec, t):
    for sh in spec["shots"]:
        a, b = sh["t"]
        if a <= t < b:
            return sh
    return spec["shots"][-1]


def base_frame(spec, sh, lt, animatic):
    if sh["kind"] == "comp":
        return endcard(lt, sh["bg"])
    if animatic:
        if sh["id"] not in _CL:
            _CL[sh["id"]] = Image.open(sh["src_still"]).convert("RGB")
        dur = sh["t"][1] - sh["t"][0]
        return cover(_CL[sh["id"]], 1.0 + 0.05 * lt / dur, 0.45)
    if sh["id"] not in _CL:
        _CL[sh["id"]] = Clip(f"{WORK}/clips/{sh['id']}.mp4")
    fr = _CL[sh["id"]].at(sh["use"][0] + lt)
    return cover(fr, 1.0 + 0.03 * lt / (sh["t"][1] - sh["t"][0]), 0.45)


def frame(spec, t, animatic):
    sh = shot_at(spec, t)
    lt = t - sh["t"][0]
    img = base_frame(spec, sh, lt, animatic).convert("RGBA")
    if sh["kind"] != "comp":
        img.alpha_composite(ov_label())
        cap = sh.get("caption", "").split("\n")
        if sh.get("head"):
            img.alpha_composite(ov_head(cap, sh.get("basis"), sh.get("head_y", 210)))
        elif cap and cap[0]:
            img.alpha_composite(ov_low(cap, sh.get("low_y", 1300)))
    return img.convert("RGB")


def audio(spec, out, animatic):
    total = spec["target_sec"]
    tw = out + ".tmp"
    os.makedirs(tw, exist_ok=True)
    music = f"{tw}/music.wav"
    twist = next(s for s in spec["shots"] if s["id"] == spec.get("twist", "S4"))["t"][0]
    hcs_music.make(total, [(0, twist - 0.45, "theme", "F"), (twist - 0.45, twist, "stop", "F"), (twist, total, "theme", "F")], music)
    ev = [tuple(e) for s in spec["shots"] for e in s.get("sfx", [])]
    fx = f"{tw}/fx.wav"
    SFX.mix(total, fx, events=ev)
    if animatic:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", music, "-i", fx, "-filter_complex",
               "[0:a]volume=0.35[m];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[f];[m][f]amix=inputs=2:normalize=0,"
               "loudnorm=I=-14:TP=-2:LRA=11[a]", "-map", "[a]", "-ar", "48000", f"{tw}/mix.wav"]
        subprocess.run(cmd, check=True)
        return f"{tw}/mix.wav"
    # 대사: 샷마다 클립 소리를 사용 구간만 잘라 제자리에 놓는다.
    parts = []
    for s in spec["shots"]:
        if s["kind"] != "video" or not s.get("audio"):
            continue
        a, b = s["t"]
        p = f"{tw}/v_{s['id']}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["use"][0]), "-t", str(b - a), "-i", f"{WORK}/clips/{s['id']}.mp4",
                        "-vn", "-ac", "2", "-ar", "48000", "-af", f"afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.2f}:d=0.05,adelay={int(a * 1000)}|{int(a * 1000)}", p],
                       check=True)
        parts.append(p)
    ins = []
    for p in parts:
        ins += ["-i", p]
    n = len(parts)
    vmix = "".join(f"[{i + 2}:a]" for i in range(n)) + f"amix=inputs={n}:normalize=0[v]"
    flt = (f"{vmix};[v]asplit[v1][v2];[0:a]volume=0.32[m0];[m0][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[m];"
           "[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=0.8[f];[v2][m][f]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-3:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", music, "-i", fx] + ins + ["-filter_complex", flt, "-map", "[a]", "-ar", "48000", f"{tw}/mix.wav"], check=True)
    return f"{tw}/mix.wav"


def render(spec, out, animatic):
    total = spec["target_sec"]
    vtmp = out + ".v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", vtmp], stdin=subprocess.PIPE)
    for fi in range(int(round(total * FPS))):
        p.stdin.write(np.asarray(frame(spec, (fi + 0.5) / FPS, animatic), np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    a = audio(spec, out, animatic)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vtmp, "-i", a, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    os.remove(vtmp)


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    if spec.get("work"):
        WORK = spec["work"]
    END.update(spec.get("end", {}))
    anim = "--animatic" in sys.argv
    if "--still" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]:
            frame(spec, t, anim).save(f"/tmp/jik_{t:.2f}.jpg", quality=88)
        sys.exit(0)
    render(spec, sys.argv[2], anim)
