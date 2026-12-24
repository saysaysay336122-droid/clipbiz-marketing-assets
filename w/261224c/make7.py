# 사용: python3 make7.py cut | yt [ID ...] | still ID ...
import sys, subprocess, json
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261224"), str(H.parent / "261219b"), str(H.parents[1] / "tools"), str(H.parent / "261213")]
import tbl6 as T
from tables7 import BY, EP
from PIL import Image, ImageDraw
T.TMP, T.OUT = H / "tmp", H / "pub"; T.TMP.mkdir(exist_ok=True); T.OUT.mkdir(exist_ok=True); (H / "voice").mkdir(exist_ok=True)
F, tw, fit, years, SERIF, SANS_B, SANS, GOLD, FG = T.F, T.tw, T.fit, T.years, T.SERIF, T.SANS_B, T.SANS, T.GOLD, T.FG
_row = T.rowimg


def rowimg(ep, k, part="all"):
    n, big, top, bottom, rh = T.geo(ep)
    if ep["kind"] == "years" and ep.get("gold"):
        im = Image.new("RGBA", (T.W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); t, lo, hi = ep["rows"][k]; cy = rh // 2
        lf = F(SERIF, min(70, int(rh * .62))); d.text((84, cy - int(lf.size * .66)), t + "띠", font=lf, fill=FG)
        x = 84 + max(tw(d, r[0] + "띠", lf) for r in ep["rows"]) + 34; w = (T.RX + 24 - x) / 6; f = F(SANS_B, 54)
        for i, y in enumerate(years(t, lo, hi)):
            s = f"{y % 100:02d}"; cx = x + w * (i + .5); on = ep["gold"][t] == y
            if on: d.rounded_rectangle((cx - 46, cy - 31, cx + 46, cy + 31), radius=16, fill=GOLD + (255,))
            d.text((cx - tw(d, s, f) / 2, cy - int(f.size * .7)), s, font=f, fill=(30, 26, 18) if on else (206, 210, 202))
        return im
    if ep["kind"] == "half":
        im = Image.new("RGBA", (T.W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a, b = ep["rows"][k]; cy = rh // 2; up = k < 6
        lf = F(SERIF, int(rh * .60)); d.text((84, cy - int(lf.size * .66)), a, font=lf, fill=GOLD)
        s = "상반기" if up else "하반기"; f = F(SANS_B, 36); x = 330
        d.rounded_rectangle((x, cy - 29, x + 146, cy + 29), radius=29, fill=(214, 96, 70, 255) if up else (70, 122, 190, 255)); d.text((x + 73 - tw(d, s, f) / 2, cy - 26), s, font=f, fill=(255, 255, 255))
        bf = fit(d, max((r[1] for r in ep["rows"]), key=len), SANS_B, 48, T.RX - 506, 30); d.text((506, cy - int(bf.size * .68)), b, font=bf, fill=FG)
        return im
    if ep["id"] == "Q14_double":
        im = Image.new("RGBA", (T.W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a, b = ep["rows"][k]; cy = rh // 2; rr = int(rh * .39); cx = 84 + rr
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), **(dict(fill=GOLD + (255,)) if k == 0 else dict(outline=GOLD + (255,), width=3)))
        nf = F(SANS_B, int(rr * (1.12 if k < 9 else .98))); d.text((cx - tw(d, str(k + 1), nf) // 2, cy - int(nf.size * .68)), str(k + 1), font=nf, fill=(30, 26, 18) if k == 0 else GOLD)
        lf = F(SERIF, int(rh * .62)); d.text((190, cy - int(lf.size * .66)), a, font=lf, fill=FG)
        bf = F(SANS_B, int(rh * .62)); d.text((600, cy - int(bf.size * .68)), b, font=bf, fill=GOLD)
        return im
    if ep["kind"] == "rankm":
        im = Image.new("RGBA", (T.W, rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); a, b = ep["rows"][k]; cy = rh // 2; rr = int(rh * .37); cx = 78 + rr
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), **(dict(fill=GOLD + (255,)) if k == 0 else dict(outline=GOLD + (255,), width=3)))
        nf = F(SANS_B, int(rr * (1.12 if k < 9 else .98))); d.text((cx - tw(d, str(k + 1), nf) // 2, cy - int(nf.size * .68)), str(k + 1), font=nf, fill=(30, 26, 18) if k == 0 else GOLD)
        x0 = cx + rr + 20; lf = fit(d, max((r[0] for r in ep["rows"]), key=len), SERIF, int(rh * .58), 268, 30); d.text((x0, cy - int(lf.size * .66)), a, font=lf, fill=GOLD)
        xs = x0 + max(tw(d, r[0], lf) for r in ep["rows"]) + 24; q = F(SANS_B, 40); bf = fit(d, max((r[1] for r in ep["rows"]), key=lambda s: tw(d, s, q)), SANS_B, int(rh * .66), 952 - xs, 34)
        d.text((xs, cy - int(bf.size * .68)), b, font=bf, fill=FG); return im
    return _row(ep, k, part)


T.rowimg = rowimg
J = [[e["id"] for e in EP[i:i + 6]] for i in range(0, 24, 6)]
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "jobs":
        for g in J: print(json.dumps("\n\n".join(BY[i]["tts"] for i in g), ensure_ascii=False)); print()
    if m == "still":
        L = []
        for i in a:
            ep = BY[i]; im = T.frame(ep, [e["id"] for e in EP].index(i)); n, big, top, bottom, rh = T.geo(ep)
            for k in range(n): im.alpha_composite(rowimg(ep, k), (0, top + k * rh))
            g = subprocess.run(["ffmpeg", "-v", "error", "-ss", "2", "-i", str(T.STOCK / f"pexels_{ep['bg'][0]}.mp4"), "-frames:v", "1", "-vf", T.bgf(ep, True), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            b = Image.frombytes("RGB", (1080, 1920), g).convert("RGBA"); b.alpha_composite(im); L.append(b.convert("RGB").resize((432, 768), Image.LANCZOS))
        S = Image.new("RGB", (432 * 6, 768 * ((len(L) + 5) // 6)))
        for j, x in enumerate(L): S.paste(x, (432 * (j % 6), 768 * (j // 6)))
        S.save("/tmp/st.jpg", quality=88)
    if m == "cut":
        import narr, librosa, soundfile as sf
        for gi, g in enumerate(J):
            f = H / f"voice/g{gi}.mp3"; tx = [BY[i]["tts"] for i in g]; seg, _ = narr.segments(f, len(g), tx); y, sr = librosa.load(str(f), sr=48000)
            for i, (p, q) in zip(g, seg): sf.write(H / f"voice/{i}.wav", y[max(0, int((p - .05) * sr)):int((q + .15) * sr)], sr); print(i, round(q - p, 2))
    if m == "yt":
        import librosa
        al = [e["id"] for e in EP]
        for i in a or al:
            ep = BY[i]; vw = T.TMP / f"{i}_v.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / f"voice/{i}.wav"), "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
            vl = librosa.get_duration(path=str(vw)); print("OK", i, round(vl, 2), T.yt(ep, al.index(i), vw, vl), flush=True)
