# 홍책사 가족 생년표 v2(2026-12-19).
# v1(w/261213/tbl.py)과 달라진 점(채널 진단 2026-12-19 근거)
# 1. 배경이 단색에서 실사 가족 영상(Pexels)으로 바뀜. 흐리게 깔고 표 뒤에만 반투명 판을 둬 글자는 그대로 읽힌다.
# 2. 순위형(rank): 1위 자리 금빛 원과 아래에서 위로 올라오는 강조, 1위는 끝까지 빛난다.
# 3. 판 두 개: 유튜브와 페이스북 판은 첫 화면부터 표 전체(찾게 만들기),
#    인스타 판은 1.3초 동안 실사 장면과 큰 질문을 먼저 보여 주고 표로 넘어간다(인스타 3초 안 넘김 76% 대책).
# 사용: python3 tbl2.py ID [ID ...]   (voice/ID.mp3가 있어야 함)
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "w/261213"))
sys.path.insert(0, str(HERE))
import hcs_music  # noqa: E402
import sfx  # noqa: E402
from narr import loudnorm  # noqa: E402
from tbl import F, tw, fit, years, SERIF, SANS_B, SANS, GOLD, FG, MUTE  # noqa: E402
from tables2 import BY, EP  # noqa: E402

W, H, FPS = 1080, 1920, 30
STOCK = Path("/home/claude/v2/stock")
REFS = ROOT / "w/refs_backup_261213"
TMP = HERE / "tmp"
OUT = HERE / "pub"
FACES = ["mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg", "jik01_goat_A_crop_196cf0.jpg",
         "jik02_rabbit_R3_crop_f4ba33.jpg", "hong_A_turtleneck.jpg"]
MUSIC = [("theme", "F"), ("romance", "F"), ("theme", "G"), ("romance", "D")]
CX = 540
IG_HOOK = 1.3
XF = 0.3


def ffmpeg(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def overlay(ep, idx):
    """표 한 장(투명 바탕). 줄 위치 목록과 함께 돌려준다."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 위아래 어둡게(글자 자리), 가운데는 표 판이 따로 받친다
    g = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H)[:, None]
    a = np.clip(150 - (yy - 120) * 0.10, 70, 150)
    a = np.where(yy > 1350, np.clip(70 + (yy - 1350) * 0.3, 70, 200), a)
    g[..., 3] = np.broadcast_to(a, (H, W)).astype(np.uint8)
    g[..., :3] = (6, 10, 9)
    im = Image.alpha_composite(im, Image.fromarray(g, "RGBA"))
    d = ImageDraw.Draw(im)
    tf = F(SANS_B, 34)
    tag = ep["tag"]
    w = tw(d, tag, tf)
    d.rounded_rectangle((CX - w // 2 - 24, 176, CX + w // 2 + 24, 232), radius=28, fill=(20, 24, 22, 200),
                        outline=GOLD + (255,), width=3)
    d.text((CX - w // 2, 181), tag, font=tf, fill=GOLD)
    h1, h2 = ep["hook"]
    f1 = fit(d, h1, SERIF, 78, 960, 50)
    f2 = fit(d, h2, SERIF, 82, 980, 46)
    for s, f, y, c in ((h1, f1, 262, FG), (h2, f2, 262 + int(f1.size * 1.32), GOLD)):
        x = CX - tw(d, s, f) // 2
        d.text((x + 3, y + 4), s, font=f, fill=(0, 0, 0, 160))
        d.text((x, y), s, font=f, fill=c)
    rows = ep["rows"]
    n = len(rows)
    big = n > 6
    top, bottom = (478, 1400) if big else (512, 1250)
    rh = (bottom - top) // n
    # 표 판(반투명 유리)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((44, top - 18, W - 44, bottom + 14), radius=34, fill=(10, 14, 13, 172),
                                            outline=(226, 188, 112, 110), width=2)
    im = Image.alpha_composite(im, panel)
    d = ImageDraw.Draw(im)
    kind = ep["kind"]
    if kind == "text":
        lf0 = F(SERIF, min(56, int(rh * 0.56)))
        xt = 92 + max(tw(d, a, lf0) for a, _ in rows) + 34
    for k, r in enumerate(rows):
        y0 = top + k * rh
        cy = y0 + rh // 2
        if k < n - 1:
            d.line([(84, y0 + rh - 1), (W - 84, y0 + rh - 1)], fill=(120, 108, 74, 200), width=2)
        if kind in ("years", "rank"):
            t, lo, hi = r[:3]
            x0 = 92
            if kind == "rank":
                rr = int(min(54, rh * 0.36))
                cxr = 92 + rr
                if k == 0:
                    d.ellipse((cxr - rr, cy - rr, cxr + rr, cy + rr), fill=GOLD + (255,))
                    col = (30, 26, 18)
                else:
                    d.ellipse((cxr - rr, cy - rr, cxr + rr, cy + rr), outline=GOLD + (255,), width=4)
                    col = GOLD
                nf = F(SANS_B, int(rr * 1.05))
                s = str(k + 1)
                d.text((cxr - tw(d, s, nf) // 2, cy - int(nf.size * 0.66)), s, font=nf, fill=col)
                x0 = cxr + rr + 26
            lf = F(SERIF, min(66, int(rh * 0.42)))
            lab = f"{t}띠"
            d.text((x0, cy - int(lf.size * 0.64)), lab, font=lf, fill=GOLD)
            ys = [f"{y % 100:02d}" for y in years(t, lo, hi)]
            s = "  ".join(ys) + "년생"
            xs = max(x0 + tw(d, lab, lf) + 30, 330 if kind == "years" else 0)
            yf = fit(d, s, SANS_B, min(60, int(rh * 0.38)), W - 84 - xs, 28)
            d.text((xs, cy - int(yf.size * 0.66)), s, font=yf, fill=FG)
        else:
            a, b = r
            d.text((92, cy - int(lf0.size * 0.64)), a, font=lf0, fill=GOLD)
            bf = fit(d, b, SANS_B, min(50, int(rh * 0.54)), W - 84 - xt, 24)
            d.text((xt, cy - int(bf.size * 0.66)), b, font=bf, fill=FG)
    # 아래: 근거와 홍책사 한 수
    ly = (1420 if big else 1278)
    bf = fit(d, ep["basis"], SANS, 31, 950, 20)
    bx = CX - tw(d, ep["basis"], bf) // 2
    d.text((bx + 2, ly + 2), ep["basis"], font=bf, fill=(0, 0, 0, 180))
    d.text((bx, ly), ep["basis"], font=bf, fill=(214, 216, 208))
    face = Image.open(REFS / FACES[idx % len(FACES)]).convert("RGB")
    fw = face.width
    c = face.crop((int(fw * 0.18), int(face.height * 0.12), int(fw * 0.82), int(face.height * 0.12) + int(fw * 0.64)))
    c = c.resize((140, 140), Image.LANCZOS)
    m = Image.new("L", (140, 140), 0)
    ImageDraw.Draw(m).ellipse((2, 2, 138, 138), fill=255)
    fy = ly + 62
    im.paste(c, (96, fy), m)
    d.ellipse((94, fy - 2, 238, fy + 142), outline=GOLD + (255,), width=3)
    d.text((126, fy + 146), "가상인물", font=F(SANS, 20), fill=MUTE)
    d.text((266, fy + 12), "홍책사 한 수", font=F(SANS_B, 34), fill=GOLD)
    hf = fit(d, ep["hansu"], SANS_B, 46, W - 90 - 266, 26)
    d.text((266, fy + 62), ep["hansu"], font=hf, fill=FG)
    return im, [(top + k * rh, rh) for k in range(n)]


def band(rh, strong=False):
    b = Image.new("RGBA", (W - 2 * 60, rh - 8), (0, 0, 0, 0))
    a = 70 if strong else 42
    ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=22, fill=GOLD + (a,),
                                        outline=GOLD + (200 if strong else 120,), width=3)
    return b


def bg_filter(blur, zoom=1.0, off=None):
    if zoom > 1.0:
        zw, zh = int(1080 * zoom) // 2 * 2, int(1920 * zoom) // 2 * 2
        ox, oy = off if off else ("(iw-1080)/2", 0)
        f = f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop=1080:1920:{ox}:{oy},fps=30"
    else:
        f = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
    if blur:
        f += ",gblur=sigma=12,eq=brightness=-0.05:saturation=0.85"
    else:
        f += ",eq=brightness=-0.02:saturation=1.05"
    return f


def render_table(ep, idx, vwav):
    eid = ep["id"]
    vlen = librosa.get_duration(path=str(vwav))
    n = len(ep["rows"])
    total = round(max(ep.get("dur", 9.0 if n <= 6 else 11.5), vlen + 3.4), 2)
    ov, rows = overlay(ep, idx)
    ovp = TMP / f"{eid}_ov.png"
    ov.save(ovp)
    step = min(1.1, (total - 2.2) / max(1, n))
    order = list(range(n)) if ep["kind"] != "rank" else list(range(n - 1, -1, -1))
    t_rows = [0.25 + i * step for i in range(n)]
    hl = []
    for i, k in enumerate(order):
        y0, rh = rows[k]
        strong = ep["kind"] == "rank" and k == 0
        bp = TMP / f"{eid}_b{k}.png"
        band(rh, strong).save(bp)
        t0 = t_rows[i]
        t1 = total if strong else t0 + step + 0.15
        hl.append((bp, 60, y0 + 4, t0, t1))
    t_low = t_rows[-1] + step * 0.6
    src = STOCK / f"pexels_{ep['bg'][0]}.mp4"
    inputs = ["-stream_loop", "-1", "-ss", str(ep["bg"][1]), "-i", str(src), "-loop", "1", "-i", str(ovp)]
    for bp, *_ in hl:
        inputs += ["-loop", "1", "-i", str(bp)]
    fc = f"[0]{bg_filter(True, ep.get('bgzoom', 1.0), ep.get('bgoff'))}[bg];[bg][1]overlay=0:0[v0]"
    for i, (_, x, y, a, b) in enumerate(hl):
        fc += f";[v{i}][{i + 2}]overlay={x}:{y}:enable='between(t,{a:.2f},{b:.2f})'[v{i + 1}]"
    fc += f";[v{len(hl)}]format=yuv420p[out]"
    vtmp = TMP / f"{eid}_yt_v.mp4"
    ffmpeg(*inputs, "-filter_complex", fc, "-map", "[out]", "-t", f"{total:.2f}", "-r", "30",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an", str(vtmp))
    # 소리
    mstyle = MUSIC[idx % len(MUSIC)]
    mw = TMP / f"{eid}_music.wav"
    hcs_music.make(total + IG_HOOK, [(0, total + IG_HOOK, mstyle[0], mstyle[1])], str(mw), room=0.2)
    ev = [(0.0, "coin", 0.85)] + [(t0, "pop", 0.35) for t0 in t_rows] + [(t_low, "chime", 0.5)]
    bed = TMP / f"{eid}_bed.wav"
    sfx.mix(total, str(bed), music=str(mw), music_gain=0.55, events=ev)
    yb, sr = sf.read(bed)
    mix = yb * 0.34
    yv, _ = librosa.load(str(vwav), sr=sr)
    off = int(0.12 * sr)
    seg = yv[: len(mix) - off]
    mix[off: off + len(seg)] += seg
    mix = np.tanh(mix / 0.95) * 0.95
    aw = TMP / f"{eid}_yt_mix.wav"
    sf.write(aw, mix, sr)
    out = OUT / f"{eid}.mp4"
    loudnorm(vtmp, aw, out)
    return total, vtmp, aw, mw


def ig_version(ep, total, vtmp, aw, mw):
    eid = ep["id"]
    # 1.3초 머리: 흐리지 않은 실사, 아래쪽 어둡게, 큰 질문 두 줄
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = np.zeros((H, W, 4), np.uint8)
    yy = np.arange(H)[:, None]
    g[..., 3] = np.broadcast_to(np.clip((yy - 1050) * 0.30, 0, 200), (H, W)).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(g, "RGBA"))
    d = ImageDraw.Draw(im)
    l1, l2 = ep["ig"]
    f1 = fit(d, l1, SERIF, 104, 960, 60)
    f2 = fit(d, l2, SERIF, 112, 980, 60)
    y = 1350
    for s, f, c in ((l1, f1, FG), (l2, f2, GOLD)):
        x = CX - tw(d, s, f) // 2
        for dx, dy in ((4, 5), (2, 3)):
            d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, 170))
        d.text((x, y), s, font=f, fill=c)
        y += int(f.size * 1.28)
    tf = F(SANS_B, 32)
    tag = "2027 정미년"
    w = tw(d, tag, tf)
    d.rounded_rectangle((CX - w // 2 - 22, 1268, CX + w // 2 + 22, 1320), radius=26, fill=(20, 24, 22, 200),
                        outline=GOLD + (255,), width=3)
    d.text((CX - w // 2, 1272), tag, font=tf, fill=GOLD)
    if ep.get("vlabel"):
        lx, ly = ep["vlabel"]
        lf = F(SANS_B, 28)
        lw = tw(d, "가상인물", lf)
        d.rounded_rectangle((lx, ly, lx + lw + 28, ly + 44), radius=22, fill=(0, 0, 0, 150))
        d.text((lx + 14, ly + 5), "가상인물", font=lf, fill=(255, 255, 255, 235))
    hp = TMP / f"{eid}_ighook.png"
    im.save(hp)
    src = STOCK / f"pexels_{ep['bg'][0]}.mp4"
    hv = TMP / f"{eid}_ighook.mp4"
    ffmpeg("-stream_loop", "-1", "-ss", str(ep["bg"][1]), "-i", str(src), "-loop", "1", "-i", str(hp),
           "-filter_complex", f"[0]{bg_filter(False, ep.get('bgzoom', 1.0), ep.get('bgoff'))}[bg];[bg][1]overlay=0:0,format=yuv420p[out]",
           "-map", "[out]", "-t", f"{IG_HOOK:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "18", "-an", str(hv))
    vig = TMP / f"{eid}_ig_v.mp4"
    off = IG_HOOK - XF
    ffmpeg("-i", str(hv), "-i", str(vtmp), "-filter_complex",
           f"[0][1]xfade=transition=fade:duration={XF}:offset={off:.2f},format=yuv420p[out]",
           "-map", "[out]", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an", str(vig))
    tot = off + total
    sr = 48000
    ya, sr = sf.read(aw)
    buf = np.zeros(int((tot + 0.2) * sr))
    hb = TMP / f"{eid}_ighook_bed.wav"
    sfx.mix(IG_HOOK, str(hb), music=str(mw), music_gain=0.5, events=[(0.0, "whoosh", 0.7), (0.05, "ding", 0.35)])
    yh, _ = sf.read(hb)
    yh = yh[: int(IG_HOOK * sr)] * 0.5
    fade = np.linspace(1, 0, int(XF * sr))
    yh[-len(fade):] *= fade if yh.ndim == 1 else fade[:, None]
    buf[: len(yh)] += yh if yh.ndim == 1 else yh.mean(axis=1)
    s0 = int(off * sr)
    ya1 = ya if ya.ndim == 1 else ya.mean(axis=1)
    e = min(len(buf), s0 + len(ya1))
    buf[s0:e] += ya1[: e - s0]
    buf = np.tanh(buf / 0.95) * 0.95
    aig = TMP / f"{eid}_ig_mix.wav"
    sf.write(aig, buf, sr)
    out = OUT / f"{eid}_ig.mp4"
    loudnorm(vig, aig, out)
    return tot


def covers(eid):
    ffmpeg("-ss", "2.2", "-i", str(OUT / f"{eid}.mp4"), "-frames:v", "1", "-q:v", "3", str(OUT / f"{eid}_cover.jpg"))
    ffmpeg("-ss", "0.7", "-i", str(OUT / f"{eid}_ig.mp4"), "-frames:v", "1", "-q:v", "3",
           str(OUT / f"{eid}_ig_cover.jpg"))


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    ids = sys.argv[1:] or [e["id"] for e in EP]
    order = [e["id"] for e in EP]
    for eid in ids:
        ep = BY[eid]
        idx = order.index(eid)
        vw = TMP / f"{eid}_voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice" / f"{eid}.mp3"), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000",
                        "-ac", "1", str(vw)], check=True)
        total, vtmp, aw, mw = render_table(ep, idx, vw)
        tig = ig_version(ep, total, vtmp, aw, mw)
        covers(eid)
        print("OK", eid, total, round(tig, 2), flush=True)
