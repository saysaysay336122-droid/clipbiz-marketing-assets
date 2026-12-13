# 0원 내레이션 쇼츠(2026-12-13). 사진, 무료 실사, 합성 음성, 자막, 자체 음악과 효과음.
# 사용: python3 narr.py text ID        -> 음성 생성에 넣을 문장
#       python3 narr.py build ID URL   -> 음성 내려받기, 문장 나누기, 영상 만들기
# 음성: seed-tts-3.0. 홍책사는 Jaeho 3반음 낮춤(목소리 높이 약 92Hz, 직언 영상 홍책사와 맞춤), 클립비즈는 Jiwoo.
import json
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
from scripts import SPECS  # noqa: E402

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/noto/"
SERIF = FD + "NotoSerifCJK-Bold.ttc"
SANS_B = FD + "NotoSansCJK-Bold.ttc"
SANS = FD + "NotoSansCJK-Regular.ttc"
REFS = ROOT / "w/refs_backup_261213"
STOCK = HERE / "stock"
TMP = HERE / "tmp"
OUT = HERE / "out"
TMP.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
CX = 500  # 자막 가운데(오른쪽 150px은 비움)
BRAND = {
    "hcs": dict(bg=(22, 32, 28), gold=(222, 184, 108), fg=(242, 239, 230), mute=(160, 168, 162),
                voice="preset_byteplus_multi_male_sanghee_v3_uranus_bigtts_ko_7dfd7bd0028f140c", pitch=-3),
    "clip": dict(bg=(16, 28, 48), gold=(92, 170, 255), fg=(240, 244, 250), mute=(160, 172, 190),
                 voice="preset_byteplus_multi_female_uje_v3_uranus_bigtts_ko_215e61d8267ca3dc", pitch=0),
}
GRADE = "eq=contrast=1.05:saturation=0.93:gamma=0.98,colorbalance=rs=0.03:gs=0.01:bs=-0.03:rm=0.02:bm=-0.02,vignette=PI/5"


def F(path, size):
    return ImageFont.truetype(path, size, index=1 if path.endswith(".ttc") else 0)


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def fit(d, lines, path, size, maxw, minsize=40):
    while size > minsize:
        f = F(path, size)
        if max(tw(d, s, f) for s in lines) <= maxw:
            return f
        size -= 2
    return F(path, minsize)


def tts_text(sp):
    return " ".join([ln["tts"] for ln in sp["lines"]] + [sp["end"]["tts"]])


# ---------------------------------------------------------------- 음성
def voice(sp, url):
    b = BRAND[sp["brand"]]
    raw = TMP / f"{sp['id']}_tts.mp3"
    if not raw.exists():
        urllib.request.urlretrieve(url, raw)
    out = TMP / f"{sp['id']}_voice.wav"
    af = "highpass=f=70,"
    tempo = sp.get("tempo", 1.16)
    af += f"rubberband=tempo={tempo}:pitch={2 ** (b['pitch'] / 12):.5f}:formant=preserved,"
    af += "acompressor=threshold=-20dB:ratio=3:attack=5:release=90,equalizer=f=3200:t=q:w=1.2:g=2,aresample=48000"
    tmp = TMP / f"{sp['id']}_voice_raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ac", "1", str(tmp)], check=True)
    # 문장 사이 쉼을 0.3초 안으로 줄인다(숏폼 속도)
    y, sr = librosa.load(str(tmp), sr=48000)
    iv = librosa.effects.split(y, top_db=40, frame_length=2048, hop_length=512)
    parts, fade = [], int(0.012 * sr)
    for k, (a, e) in enumerate(iv):
        a = max(0, a - int(0.03 * sr))
        e = min(len(y), e + int(0.05 * sr))
        seg = y[a:e].copy()
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        parts.append(seg)
        if k < len(iv) - 1:
            gap = (iv[k + 1][0] - iv[k][1]) / sr
            parts.append(np.zeros(int(min(gap, sp.get("maxgap", 0.26)) * sr)))
    sf.write(out, np.concatenate(parts), sr)
    return out


def segments(wav, n, texts=None):
    """줄 n개로 나눈다. 글자 수 비율로 잡은 예상 경계에 가깝고 긴 쉼을 고른다(동적 계획)."""
    y, sr = librosa.load(str(wav), sr=16000)
    iv = librosa.effects.split(y, top_db=36, frame_length=1024, hop_length=256) / sr
    G = len(iv) - 1
    gl = [iv[i + 1][0] - iv[i][1] for i in range(G)]
    gm = [(iv[i + 1][0] + iv[i][1]) / 2 for i in range(G)]
    t0, t1 = iv[0][0], iv[-1][1]
    if texts:
        w = [len(t.replace(" ", "")) + 3 * (t.count(",") + t.count(".") + t.count("?")) for t in texts]
    else:
        w = [1] * n
    cs = np.cumsum(w) / sum(w)
    exp = [t0 + (t1 - t0) * c for c in cs[:-1]]
    INF = 1e9
    best = [[INF] * G for _ in range(n - 1)]
    prev = [[-1] * G for _ in range(n - 1)]
    for g in range(G):
        best[0][g] = abs(gm[g] - exp[0]) - 1.0 * gl[g]
    for j in range(1, n - 1):
        for g in range(G):
            c = abs(gm[g] - exp[j]) - 1.0 * gl[g]
            for h in range(g):
                if best[j - 1][h] + c < best[j][g]:
                    best[j][g] = best[j - 1][h] + c
                    prev[j][g] = h
    g = min(range(G), key=lambda k: best[n - 2][k])
    cut = []
    for j in range(n - 2, -1, -1):
        cut.append(g)
        g = prev[j][g]
    cut = sorted(cut)
    if texts:
        try:
            wexp = whisper_bounds(y, sr, texts)
            # 받아쓰기로 찾은 경계에 가장 가까운 쉼으로 맞춘다
            cut = []
            for e in wexp:
                cand = [k for k in range(G) if not cut or k > cut[-1]]
                cut.append(min(cand, key=lambda k: abs(gm[k] - e) - 0.3 * gl[k]))
        except Exception as ex:  # 받아쓰기 실패 시 글자 비율 경계
            print("whisper align failed", ex)
    segs, s = [], 0
    for c in cut + [len(iv) - 1]:
        segs.append((float(iv[s][0]), float(iv[c][1])))
        s = c + 1
    assert len(segs) == n, (len(segs), n)
    return segs, len(y) / sr


_WM = None


def _norm(s):
    return "".join(ch for ch in s if ch.isalnum())


def whisper_bounds(y, sr, texts):
    """받아쓰기 글자 흐름과 대본 글자 흐름을 맞춰 줄 경계 시각을 찾는다."""
    global _WM
    import difflib
    from faster_whisper import WhisperModel
    if _WM is None:
        _WM = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _WM.transcribe(y, language="ko", word_timestamps=True, initial_prompt=" ".join(texts))
    chars, times = [], []
    for s in segs:
        for w in s.words:
            t = _norm(w.word)
            for i, ch in enumerate(t):
                chars.append(ch)
                times.append(w.start + (w.end - w.start) * (i + 0.5) / max(1, len(t)))
    script = [_norm(t) for t in texts]
    stream = "".join(script)
    sm = difflib.SequenceMatcher(None, stream, "".join(chars), autojunk=False)
    m = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            m[a + k] = b + k
    bounds, pos = [], 0
    for t in script[:-1]:
        pos += len(t)
        # 경계 앞 마지막 맞은 글자와 경계 뒤 첫 맞은 글자 사이
        before = max([k for k in m if k < pos], default=None)
        after = min([k for k in m if k >= pos], default=None)
        tb = times[m[before]] if before is not None else 0
        ta = times[m[after]] if after is not None else tb
        bounds.append((tb + ta) / 2)
    return bounds


# ---------------------------------------------------------------- 화면
def overlay(sp, li, path, virtual=False):
    b = BRAND[sp["brand"]]
    ln = sp["lines"][li]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 위아래 어둡게(글자 읽힘)
    for y in range(0, 760):
        a = int(150 * (1 - y / 760) ** 1.8) if li == 0 else int(70 * (1 - y / 760) ** 2)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    for y in range(1000, H):
        a = int(185 * ((y - 1000) / 920) ** 1.2)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    if li == 0 and sp.get("hook"):
        h1, h2 = sp["hook"]
        f1 = fit(d, [h1], SANS_B, 80, 900, 50)
        f2 = fit(d, [h2], SERIF, 132, 900, 80)
        y = 200
        d.text((CX - tw(d, h1, f1) // 2, y), h1, font=f1, fill=b["gold"], stroke_width=4, stroke_fill=(0, 0, 0))
        y += int(f1.size * 1.35)
        d.text((CX - tw(d, h2, f2) // 2, y), h2, font=f2, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    lab = None if ln.get("nolabel") else (ln.get("label") or (sp.get("label") if li > 0 else None))
    if lab:
        lf = F(SANS_B, 40)
        lw = tw(d, lab, lf)
        d.rounded_rectangle((CX - lw // 2 - 26, 1030, CX + lw // 2 + 26, 1094), radius=12, fill=b["gold"] + (235,))
        d.text((CX - lw // 2, 1036), lab, font=lf, fill=b["bg"])
    sub = ln["sub"].split("\n")
    sf_ = fit(d, sub, SANS_B, 64, 860, 46)
    lh = int(sf_.size * 1.38)
    y = 1150
    for s in sub:
        d.text((CX - tw(d, s, sf_) // 2, y), s, font=sf_, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        y += lh
    if virtual:
        vf = F(SANS, 26)
        vx, vy = virtual if isinstance(virtual, tuple) else (60, 820)
        vw = tw(d, "가상인물", vf)
        d.rounded_rectangle((vx, vy, vx + vw + 24, vy + 40), radius=8, fill=(0, 0, 0, 120))
        d.text((vx + 12, vy + 3), "가상인물", font=vf, fill=(235, 235, 235))
    im.save(path)


def shot(sp, li, k, media, dur, out):
    n = max(1, int(round(dur * FPS)))
    kind, src, opt = media
    opt = opt or {}
    ov = TMP / f"{sp['id']}_ov{li}_{k}.png"
    overlay(sp, li, ov, virtual=opt.get("virtual", False))
    if kind == "img":
        p = REFS / src
        zin = opt.get("z", "in") == "in"
        z = f"1+0.07*on/{n}" if zin else f"1.07-0.07*on/{n}"
        fy = opt.get("fy", 0.4)
        src_f = (f"[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=2160:3840,"
                 f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih*{fy}-(ih/zoom*{fy})':d={n}:s=1080x1920:fps={FPS},{GRADE}[bg]")
        inp = ["-i", str(p)]
    else:
        p = STOCK / f"pexels_{src}.mp4"
        ss = opt.get("ss", 1.0)
        cx = opt.get("cx", 0.5)
        sp_ = opt.get("speed", 1.0)
        src_f = (f"[0]setpts=PTS/{sp_},scale=1080:1920:force_original_aspect_ratio=increase,"
                 f"crop=1080:1920:(iw-1080)*{cx}:(ih-1920)/2,fps={FPS},{GRADE}[bg]")
        inp = ["-ss", str(ss), "-i", str(p)]
    fc = src_f + ";[1]format=rgba[ov];[bg][ov]overlay=0:0,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-loop", "1", "-framerate", str(FPS), "-t", f"{n / FPS:.3f}",
                    "-i", str(ov), "-filter_complex", fc, "-frames:v", str(n), "-r", str(FPS), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(out)], check=True)
    return out


def endcard(sp, dur, out):
    b = BRAND[sp["brand"]]
    e = sp["end"]
    im = Image.new("RGB", (W, H), b["bg"])
    d = ImageDraw.Draw(im)
    if sp["brand"] == "hcs":
        coin = Image.open(REFS / "mcp_5dabf3348afb4cfb847faf57b6253dcb.jpg").convert("RGB")
        cw = coin.width
        c = coin.crop((int(cw * 0.12), int(coin.height / 2 - cw * 0.38), int(cw * 0.88), int(coin.height / 2 + cw * 0.38)))
        c = c.resize((520, 520), Image.LANCZOS)
        m = Image.new("L", c.size, 0)
        ImageDraw.Draw(m).ellipse((6, 6, 514, 514), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(3))
        im.paste(c, (CX - 260 + 40, 300), m)
        y = 900
    else:
        y = 700
    f1 = fit(d, [e["title"]], SERIF, 92, 900, 56)
    d.text((CX + 40 - tw(d, e["title"], f1) // 2, y), e["title"], font=f1, fill=b["gold"])
    y += int(f1.size * 1.5)
    if e.get("body"):
        for s in e["body"].split("\n"):
            bf = fit(d, [s], SANS, 46, 880, 34)
            d.text((CX + 40 - tw(d, s, bf) // 2, y), s, font=bf, fill=b["fg"])
            y += int(bf.size * 1.45)
        y += 20
    uf = F(SANS_B, 50)
    uw = tw(d, e["url"], uf)
    d.rounded_rectangle((CX + 40 - uw // 2 - 34, y, CX + 40 + uw // 2 + 34, y + 86), radius=43, fill=b["gold"])
    d.text((CX + 40 - uw // 2, y + 9), e["url"], font=uf, fill=b["bg"])
    y += 120
    if e.get("small"):
        nf = F(SANS, 32)
        for s in e["small"].split("\n"):
            d.text((CX + 40 - tw(d, s, nf) // 2, y), s, font=nf, fill=b["mute"])
            y += 46
    png = TMP / f"{sp['id']}_end.png"
    im.save(png)
    n = int(round(dur * FPS))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(png), "-filter_complex",
                    f"[0]scale=2160:3840,zoompan=z='1+0.03*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},"
                    f"fade=in:st=0:d=0.25,format=yuv420p", "-frames:v", str(n), "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", str(out)], check=True)
    return out


# ---------------------------------------------------------------- 소리
def mixdown(sp, vwav, total, cuts, t_end):
    style, key = sp["music"]
    mw = TMP / f"{sp['id']}_music.wav"
    hcs_music.make(total, [(0, total, style, key)], str(mw), room=0.25)
    ev = [(0.0, "coin" if sp["brand"] == "hcs" else "pop", 0.8)]
    ev += [(t, "whoosh", 0.3) for t in cuts]
    ev += [(t_end, "coin" if sp["brand"] == "hcs" else "ding", 0.8), (t_end + 0.35, "logo", 0.55)]
    bed = TMP / f"{sp['id']}_bed.wav"
    sfx.mix(total, str(bed), music=str(mw), music_gain=0.5, events=ev)
    yb, sr = sf.read(bed)
    yv, srv = librosa.load(str(vwav), sr=sr)
    n = int(total * sr)
    out = np.zeros(n)
    out[: min(n, len(yb))] += yb[:n] * 0.30
    off = int(sp.get("voice_at", 0.05) * sr)
    seg = yv[: max(0, n - off)]
    out[off: off + len(seg)] += seg * 1.0
    out = np.tanh(out / 0.95) * 0.95
    mix = TMP / f"{sp['id']}_mix.wav"
    sf.write(mix, out, sr)
    return mix


def loudnorm(src_v, src_a, out):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src_a), "-af", "loudnorm=I=-14:TP=-2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1]
    m = json.loads(js)
    af = (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src_v), "-i", str(src_a), "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-b:v", "6000k", "-maxrate", "8000k", "-bufsize", "12000k",
                    "-pix_fmt", "yuv420p", "-af", af, "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", "-metadata", "title=", "-metadata", "comment=", str(out)], check=True)


def build(sp, url):
    vw = voice(sp, url)
    nlines = len(sp["lines"])
    segs, vlen = segments(vw, nlines + 1, [ln["tts"] for ln in sp["lines"]] + [sp["end"]["tts"]])
    va = sp.get("voice_at", 0.05)
    starts = [0.0] + [s + va - 0.08 for s, _ in segs[1:]]
    t_end = starts[-1]
    end_dur = max(3.0, segs[-1][1] - segs[-1][0] + 1.6)
    total = t_end + end_dur
    clips, cuts = [], []
    for li, ln in enumerate(sp["lines"]):
        a, bnd = starts[li], starts[li + 1]
        media = ln["shots"]
        each = (bnd - a) / len(media)
        for k, m in enumerate(media):
            if li or k:
                cuts.append(a + k * each)
            clips.append(shot(sp, li, k, m, each, TMP / f"{sp['id']}_c{li}_{k}.mp4"))
    clips.append(endcard(sp, end_dur, TMP / f"{sp['id']}_end.mp4"))
    lst = TMP / f"{sp['id']}_list.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    silent = TMP / f"{sp['id']}_v.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)], check=True)
    mix = mixdown(sp, vw, total, cuts, t_end)
    out = OUT / f"{sp['id']}.mp4"
    loudnorm(silent, mix, out)
    info = dict(id=sp["id"], total=round(total, 2), segs=[[round(a, 2), round(b, 2)] for a, b in segs],
                starts=[round(s, 2) for s in starts])
    (TMP / f"{sp['id']}_timing.json").write_text(json.dumps(info, ensure_ascii=False))
    return out, info


if __name__ == "__main__":
    cmd, vid = sys.argv[1], sys.argv[2]
    sp = SPECS[vid]
    if cmd == "text":
        t = tts_text(sp)
        print(len(t), t)
    else:
        print(build(sp, sys.argv[3]))
