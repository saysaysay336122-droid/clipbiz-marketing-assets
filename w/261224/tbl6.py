# 홍책사 순위표 렌더러(2026-12-24). w/261219b/tbl3.py에서 생년 숫자와 띠 글자만 키웠다(시청자 97%가 45세 이상).
# 아래는 v3 설명 그대로.
# 홍책사 가족 생년표 v3 렌더러(2026-12-19 저녁)
# v2(w/261219/tbl2.py)와 다른 점
# 1. 유튜브와 페이스북판: 0초부터 표 전체(내 칸 찾기), 8.5~10.5초로 짧게. 찾는 기준마다 바탕색을 달리한다.
# 2. 인스타판: 1.3초 얼굴 장면 뒤 표가 나오고, 칸 안의 내용은 가려 두었다가 한 줄씩 연다. 순위는 12위부터 1위로 올라간다.
# 3. 오른쪽 140px과 아래 380px(쇼츠와 릴스 단추, 제목 자리)에는 글자를 두지 않는다.
# 사용: python3 tbl3.py [--only yt|ig] ID ...   (voice/ID.mp3 필요)
import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "w/261219b", ROOT / "tools", ROOT / "w/261213", HERE):
    sys.path.insert(0, str(p))
import hcs_music  # noqa: E402
import sfx  # noqa: E402
from tbl import F, tw, fit, years, SERIF, SANS_B, SANS, GOLD, FG, MUTE  # noqa: E402
from tables6 import BY, EP  # noqa: E402

W, H, FPS = 1080, 1920, 30
STOCK = HERE / "src"
REFS = ROOT / "w/refs_backup_261213"
TMP = HERE / "tmp"
OUT = HERE / "pub"
FACES = ["mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg", "jik01_goat_A_crop_196cf0.jpg",
         "jik02_rabbit_R3_crop_f4ba33.jpg", "hong_A_turtleneck.jpg"]
FACEBOX = [(0.50, 0.535, 0.32), (0.495, 0.74, 0.35), (0.51, 0.715, 0.37), (0.50, 0.535, 0.32)]  # 가로 중심, 세로 중심, 반폭(모두 가로 폭 기준)
MUSIC = [("theme", "F"), ("romance", "F"), ("theme", "G"), ("romance", "D")]
TINT = {"year": (9, 20, 17), "month": (10, 18, 36), "digit": (34, 14, 24), "family": (34, 22, 12)}
CX = 520
RX = 936          # 글자 오른쪽 끝
IG_HOOK = 2.2      # 인스타 첫 장면. 2026-12-21 대표 지적(글자 읽기 전에 넘어감)으로 1.3에서 늘림
IG_SUFFIX = "_ig"  # 인스타판 파일 이름 꼬리
XF = 0.3
RANK = ("rank", "rankm")


def geo(ep):
    n = len(ep["rows"])
    big = n > 6
    top, bottom = (462, 1350) if big else (498, 1180)
    return n, big, top, bottom, (bottom - top) // n


def shadow(d, xy, s, f, fill, off=3):
    d.text((xy[0] + off, xy[1] + off), s, font=f, fill=(0, 0, 0, 170))
    d.text(xy, s, font=f, fill=fill)


def fy_end(ly):
    return ly + 54 + 124 + 36


def frame(ep, idx):
    """제목, 표 판, 근거, 한 수(줄 내용은 없음)."""
    n, big, top, bottom, rh = geo(ep)
    t = TINT[ep["axis"]]
    g = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H)[:, None]
    a = np.clip(158 - np.maximum(0, yy - 420) * 0.35, 66, 158)
    a = np.where(yy > 1560, np.clip(66 + (yy - 1560) * 0.15, 66, 110), a)
    g[..., 3] = np.broadcast_to(a, (H, W)).astype(np.uint8)
    g[..., :3] = t
    im = Image.fromarray(g, "RGBA")
    d = ImageDraw.Draw(im)
    tf = F(SANS_B, 34)
    w = tw(d, ep["tag"], tf)
    d.rounded_rectangle((CX - w // 2 - 24, 148, CX + w // 2 + 24, 204), radius=28, fill=t + (225,), outline=GOLD + (255,), width=3)
    d.text((CX - w // 2, 153), ep["tag"], font=tf, fill=GOLD)
    h1, h2 = ep["hook"]
    f1 = fit(d, h1, SERIF, 76, 900, 50)
    f2 = fit(d, h2, SERIF, 84, 900, 46)
    shadow(d, (CX - tw(d, h1, f1) // 2, 216), h1, f1, FG)
    shadow(d, (CX - tw(d, h2, f2) // 2, 216 + int(f1.size * 1.28)), h2, f2, GOLD)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((40, top - 14, W - 40, bottom + 12), radius=32, fill=t + (196,),
                                            outline=GOLD + (120,), width=2)
    im = Image.alpha_composite(im, panel)
    d = ImageDraw.Draw(im)
    for k in range(n - 1):
        y = top + (k + 1) * rh - 1
        d.line([(80, y), (W - 80, y)], fill=(150, 132, 92, 150), width=2)
    ly = bottom + 24
    bf = fit(d, ep["basis"], SANS, 31, 900, 22)
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(st).rounded_rectangle((40, ly - 8, W - 40, fy_end(ly)), radius=26, fill=t + (150,))
    im = Image.alpha_composite(im, st)
    d = ImageDraw.Draw(im)
    shadow(d, (CX - tw(d, ep["basis"], bf) // 2, ly), ep["basis"], bf, (218, 220, 212), 2)
    face = Image.open(REFS / FACES[idx % len(FACES)]).convert("RGB")
    fw = face.width
    cx, cy, hw = FACEBOX[idx % len(FACES)]
    c = face.crop((int(fw * (cx - hw)), int(fw * (cy - hw)), int(fw * (cx + hw)), int(fw * (cy + hw))))
    c = c.resize((124, 124), Image.LANCZOS)
    m = Image.new("L", (124, 124), 0)
    ImageDraw.Draw(m).ellipse((2, 2, 122, 122), fill=255)
    fy = ly + 54
    im.paste(c, (84, fy), m)
    d.ellipse((82, fy - 2, 210, fy + 126), outline=GOLD + (255,), width=3)
    d.text((106, fy + 128), "가상인물", font=F(SANS, 20), fill=MUTE)
    d.text((236, fy + 6), "홍책사 한 수", font=F(SANS_B, 32), fill=GOLD)
    hf = fit(d, ep["hansu"], SANS_B, 46, RX - 236, 30)
    d.text((236, fy + 52), ep["hansu"], font=hf, fill=FG)
    return im


def rowimg(ep, k, part="all"):
    """줄 하나. part: all, label(왼쪽만), body(오른쪽만)."""
    n, big, top, bottom, rh = geo(ep)
    im = Image.new("RGBA", (W, rh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = ep["rows"][k]
    kind = ep["kind"]
    cy = rh // 2
    lab, body = part in ("all", "label"), part in ("all", "body")

    def put(x, s, f, fill, on=True):
        if on:
            d.text((x, cy - int(f.size * 0.66)), s, font=f, fill=fill)

    x0 = 84
    if kind in RANK or kind == "digit":
        rr = int(min(56, rh * 0.39))
        cxr = 84 + rr
        s = str(k + 1) if kind in RANK else r[0]
        first = kind in RANK and k == 0
        if lab:
            if first or kind == "digit":
                d.ellipse((cxr - rr, cy - rr, cxr + rr, cy + rr), fill=GOLD + (255,))
            else:
                d.ellipse((cxr - rr, cy - rr, cxr + rr, cy + rr), outline=GOLD + (255,), width=3)
            nf = F(SANS_B, int(rr * (1.12 if len(s) < 2 else 0.98)))
            d.text((cxr - tw(d, s, nf) // 2, cy - int(nf.size * 0.68)), s, font=nf,
                   fill=(30, 26, 18) if first or kind == "digit" else GOLD)
        x0 = cxr + rr + 24
    if kind in ("rank", "years"):
        t, lo, hi = r
        lf = F(SERIF, min(70, int(rh * 0.62) if big else int(rh * 0.42)))
        on = body
        put(x0, f"{t}띠", lf, GOLD, on)
        ys = [f"{y % 100:02d}" for y in years(t, lo, hi)]
        s = "    ".join(ys) + ("" if big else "년생")
        wmax = max(tw(d, f"{x[0]}띠", lf) for x in ep["rows"])
        xs = x0 + wmax + 30
        longest = max(("    ".join(f"{y % 100:02d}" for y in years(*x)) + ("" if big else "년생") for x in ep["rows"]), key=len)
        yf = fit(d, longest, SANS_B, min(62, int(rh * (0.72 if big else 0.36))), RX - xs, 28)
        put(xs, s, yf, FG, on)
    elif kind == "digit":
        bf = fit(d, max((x[1] for x in ep["rows"]), key=len), SANS_B, min(54, int(rh * 0.56)), RX - x0, 30)
        put(x0, r[1], bf, FG, body)
    elif kind == "cal":
        lf = F(SERIF, int(rh * 0.56))
        put(84, r[0], lf, GOLD, lab)
        bf = F(SANS_B, int(rh * 0.54))
        sf_ = F(SANS, int(rh * 0.40))
        put(330, "힘", sf_, (170, 220, 180), body)
        put(384, r[1], bf, FG, body)
        put(640, "쉼", sf_, (240, 190, 150), body)
        put(694, r[2], bf, (214, 214, 206), body)
    elif kind == "age":
        t = r[0]
        lf = F(SERIF, int(rh * 0.52))
        put(84, f"{t}띠", lf, GOLD, lab)
        xs = 84 + max(tw(d, f"{x[0]}띠", lf) for x in ep["rows"]) + 24
        ys = years(t, 1960, 2007)
        colw = (RX - xs) // len(ys)
        bf, nf = F(SANS_B, int(rh * 0.52)), F(SANS, int(rh * 0.42))
        for c, y in enumerate(ys):
            put(xs + c * colw, f"{y % 100:02d}년", nf, (200, 202, 192), body)
            put(xs + c * colw + tw(d, "00년", nf) + 8, str(2027 - y), bf, FG, body)
    else:  # text, rankm
        lf = F(SERIF, min(60, int(rh * (0.56 if big else 0.36 if rh > 130 else 0.50))))
        lf = fit(d, max((x[0] for x in ep["rows"]), key=len), SERIF, lf.size, 350 if big or rh > 130 else 430, 28)
        islab = body if kind == "rankm" else lab
        put(x0, r[0], lf, GOLD, islab)
        xs = x0 + max(tw(d, x[0], lf) for x in ep["rows"]) + 28
        lines = [x[1] for x in ep["rows"]]
        bf = fit(d, max(lines, key=lambda s: tw(d, s, F(SANS_B, 40))), SANS_B, min(54, int(rh * (0.54 if big else 0.36 if rh > 130 else 0.46))), RX - xs, 28)
        put(xs, r[1], bf, FG, body)
    return im


def band(rh, strong=False):
    b = Image.new("RGBA", (W - 2 * 54, rh - 8), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=20, fill=GOLD + (84 if strong else 48,),
                                        outline=GOLD + (220 if strong else 130,), width=3)
    return b


def hook_img(ep):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H)[:, None]
    g[..., 3] = np.broadcast_to(np.clip((yy - 880) * 0.36, 0, 205), (H, W)).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(g, "RGBA"))
    d = ImageDraw.Draw(im)
    l1, l2 = ep["ig"]
    f1 = fit(d, l1, SERIF, 108, 900, 60)
    f2 = fit(d, l2, SERIF, 116, 900, 60)
    y = 1190
    for s, f, c in ((l1, f1, FG), (l2, f2, GOLD)):
        shadow(d, (CX - tw(d, s, f) // 2, y), s, f, c, 5)
        y += int(f.size * 1.28)
    if ep.get("vlabel"):
        lx, ly = ep["vlabel"]
        lf = F(SANS_B, 28)
        lw = tw(d, "가상인물", lf)
        d.rounded_rectangle((lx, ly, lx + lw + 28, ly + 44), radius=22, fill=(0, 0, 0, 150))
        d.text((lx + 14, ly + 5), "가상인물", font=lf, fill=(255, 255, 255, 235))
    return im


def bgf(ep, blur):
    z = ep.get("bgzoom", 1.0)
    if z > 1.0:
        zw, zh = int(1080 * z) // 2 * 2, int(1920 * z) // 2 * 2
        ox, oy = ep.get("bgoff", ("(iw-1080)/2", "(ih-1920)/2"))
        f = f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop=1080:1920:{ox}:{oy},fps=30"
    else:
        f = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
    if blur:
        return f + ",scale=270:480,gblur=sigma=2.0,scale=1080:1920:flags=bilinear,eq=brightness=0.0:saturation=1.0"
    return f + ",eq=brightness=-0.01:saturation=1.06"


def master(src, out):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "loudnorm=I=-14:TP=-2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1])
    af = (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "2", str(out)], check=True)


def audio(eid, idx, total, vw, voice_at, events):
    st = MUSIC[idx % len(MUSIC)]
    mw = TMP / f"{eid}_music.wav"
    hcs_music.make(total, [(0, total, st[0], st[1])], str(mw), room=0.2)
    bed = TMP / f"{eid}_bed.wav"
    sfx.mix(total, str(bed), music=str(mw), music_gain=0.55, events=events)
    yb, sr = sf.read(bed)
    mix = yb * 0.34
    yv, _ = librosa.load(str(vw), sr=sr)
    off = int(voice_at * sr)
    seg = yv[: max(0, len(mix) - off)]
    mix[off: off + len(seg)] += seg
    mix = np.tanh(mix / 0.95) * 0.95
    raw, fin = TMP / f"{eid}_mix.wav", TMP / f"{eid}_fin.wav"
    sf.write(raw, mix, sr)
    master(raw, fin)
    return fin


ENC = ["-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "6000k", "-maxrate", "8000k", "-bufsize", "12000k",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-map_metadata", "-1"]


def order(ep):
    n = len(ep["rows"])
    return list(range(n - 1, -1, -1)) if ep["kind"] in RANK else list(range(n))


def yt(ep, idx, vw, vlen):
    eid = ep["id"]
    n, big, top, bottom, rh = geo(ep)
    total = round(max(ep.get("dur", 10.5 if big else 8.6), vlen + 1.9), 2)
    im = frame(ep, idx)
    for k in range(n):
        im.alpha_composite(rowimg(ep, k), (0, top + k * rh))
    fp = TMP / f"{eid}_yt.png"
    im.save(fp)
    step = min(1.15, (total - 1.8) / n)
    inp = ["-stream_loop", "-1", "-ss", str(ep["bg"][1]), "-i", str(STOCK / f"pexels_{ep['bg'][0]}.mp4"), "-loop", "1", "-i", str(fp)]
    fc = f"[0]{bgf(ep, True)}[b];[b][1]overlay=0:0[v0]"
    ev = [(0.0, "coin", 0.85)]
    for i, k in enumerate(order(ep)):
        t0 = 0.2 + i * step
        strong = ep["kind"] in RANK and k == 0
        bp = TMP / f"{eid}_b{int(strong)}.png"
        band(rh, strong).save(bp)
        inp += ["-loop", "1", "-i", str(bp)]
        t1 = total if strong else t0 + step + 0.12
        fc += f";[v{i}][{i + 2}]overlay=54:{top + k * rh + 3}:enable='between(t,{t0:.2f},{t1:.2f})'[v{i + 1}]"
        ev.append((t0, "ding" if strong else "pop", 0.6 if strong else 0.3))
    fc += f";[v{n}]format=yuv420p[out]"
    aw = audio(eid + "_yt", idx, total, vw, 0.12, ev)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", str(aw), "-filter_complex", fc, "-map", "[out]",
                    "-map", f"{n + 2}:a", "-t", f"{total:.2f}", *ENC, str(OUT / f"{eid}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.1", "-i", str(OUT / f"{eid}.mp4"), "-frames:v", "1", "-q:v", "3",
                    str(OUT / f"{eid}_cover.jpg")], check=True)
    return total


def ig_steps(ep):
    """인스타판에서 줄 하나가 열린 뒤 다음 줄까지 두는 시간. 글자 줄은 공백 뺀 글자 수로 읽을 시간을 잡고,
    생년 숫자, 달, 나이 줄은 자기 줄만 찾으면 되니 짧게 둔다."""
    n, big = len(ep["rows"]), len(ep["rows"]) > 6
    out = []
    for r in ep["rows"]:
        kind = ep["kind"]
        if kind in ("text", "digit", "rankm"):
            L = len(str(r[1] if kind != "text" else r[-1]).replace(" ", ""))
            out.append(min(1.5, max(0.85 if big else 1.1, 0.42 + 0.07 * L)))
        else:
            out.append(0.85 if big else 1.2)
    return out


def ig(ep, idx, vw, vlen):
    eid = ep["id"]
    if ep.get("igbg"):  # 인스타 첫 장면만 한국인 인물로 바꾼 편(2026-12-20)
        ep = dict(ep, bg=ep["igbg"])
    n, big, top, bottom, rh = geo(ep)
    od = order(ep)
    steps = ig_steps(ep)  # 줄마다 읽을 시간(2026-12-21 개정, 예전은 큰 표 0.52초, 작은 표 0.85초 일정)
    t0s, t = [], 0.45
    for i, k in enumerate(od):
        if ep["kind"] in RANK and k == 0:
            t += 0.35
        t0s.append(t)
        t += steps[k]
    t_tab = round(max(t + (3.0 if big else 2.6), vlen + 1.2), 2)
    off = IG_HOOK - XF
    total = round(off + t_tab, 2)
    base = frame(ep, idx)
    for k in range(n):
        base.alpha_composite(rowimg(ep, k, "label"), (0, top + k * rh))
    fp, hp = TMP / f"{eid}_ig.png", TMP / f"{eid}_ighook.png"
    base.save(fp)
    hook_img(ep).save(hp)
    s = str(STOCK / f"pexels_{ep['bg'][0]}.mp4")
    inp = ["-stream_loop", "-1", "-ss", str(ep["bg"][1]), "-i", s, "-ss", str(ep["bg"][1] + off), "-i", s,
           "-loop", "1", "-i", str(hp), "-loop", "1", "-i", str(fp)]
    fc = (f"[0]{bgf(ep, False)},trim=duration={IG_HOOK},setpts=PTS-STARTPTS[h0];[h0][2]overlay=0:0:shortest=1,format=yuv420p,settb=AVTB[h];"
          f"[1]{bgf(ep, True)},tpad=stop_mode=clone:stop_duration=60[b];[b][3]overlay=0:0[v0]")
    ev = [(0.0, "whoosh", 0.7), (0.06, "ding", 0.35)]
    j = 4
    cur = 0
    for i, k in enumerate(od):
        t0 = t0s[i]
        strong = ep["kind"] in RANK and k == 0
        rp = TMP / f"{eid}_r{k}.png"
        rowimg(ep, k, "body").save(rp)
        bp = TMP / f"{eid}_gb{int(strong)}.png"
        band(rh, strong).save(bp)
        inp += ["-loop", "1", "-i", str(bp), "-loop", "1", "-i", str(rp)]
        t1 = t_tab if strong else t0 + steps[k] + 0.1
        fc += f";[v{cur}][{j}]overlay=54:{top + k * rh + 3}:enable='between(t,{t0:.2f},{t1:.2f})'[v{cur + 1}]"
        fc += f";[v{cur + 1}][{j + 1}]overlay=0:{top + k * rh}:enable='gte(t,{t0:.2f})'[v{cur + 2}]"
        cur += 2
        j += 2
        ev.append((off + t0, "ding" if strong else "pop", 0.75 if strong else 0.42))
    fc += (f";[v{cur}]format=yuv420p,trim=duration={t_tab},setpts=PTS-STARTPTS,settb=AVTB[tb];"
           f"[h][tb]xfade=transition=fade:duration={XF}:offset={off:.2f},format=yuv420p[out]")
    aw = audio(eid + "_ig", idx, total, vw, 0.1, ev)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", str(aw), "-filter_complex", fc, "-map", "[out]",
                    "-map", f"{j}:a", "-t", f"{total:.2f}", *ENC, str(OUT / f"{eid}{IG_SUFFIX}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.6", "-i", str(OUT / f"{eid}{IG_SUFFIX}.mp4"), "-frames:v", "1", "-q:v", "3",
                    str(OUT / f"{eid}{IG_SUFFIX}_cover.jpg")], check=True)
    return total


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    args = sys.argv[1:]
    only = None
    if args and args[0] == "--only":
        only, args = args[1], args[2:]
    ids = [e["id"] for e in EP]
    for eid in args or ids:
        ep, idx = BY[eid], ids.index(eid)
        vw = TMP / f"{eid}_voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice" / f"{eid}.mp3"), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
        vlen = librosa.get_duration(path=str(vw))
        a = yt(ep, idx, vw, vlen) if only != "ig" else None
        b = ig(ep, idx, vw, vlen) if only != "yt" and not eid.startswith("X") else None
        print("OK", eid, "voice", round(vlen, 2), "yt", a, "ig", b, flush=True)
