# 순위표 v8(2026-12-27): 6~7초, 글자를 화면 가득 굵게, 생년은 45세 이상이 찾는 네 해만. 사용: python3 v8.py still | build [ID ...]
# 견줄 대상은 v7(w/261224/tbl6.py, 8.4~11초). 같은 순위, 같은 제목으로 화면과 길이만 바꾼다.
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261224c"), str(H.parent / "261224"), str(H.parent / "261213"), str(H.parents[1] / "tools")]
import cv2, librosa, numpy as np, soundfile as sf
import hcs_music, sfx, narr, jik7, tables6, tables7
from jik7 import tw, SB, SN, SR, REFS, blend
from PIL import Image, ImageDraw, ImageFont
from read_scripts import Y, PIC
W, HH, FPS, GOLD = 1080, 1920, 30, (250, 206, 96)
BK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; T, P = H / "tmp", H / "pub"
F = lambda p, s: ImageFont.truetype(p, s, index=1)
def fit(d, s, p, sz, mw, mn=40):
    while sz > mn and tw(d, s, F(p, sz)) > mw: sz -= 2
    return F(p, sz)
def rk(e): return [r[0] for r in e["rows"]]
V24, V21, V24C = H.parent / "261224/voice", H.parent / "261221/voice", H.parent / "261224c/voice"
N = lambda s: s.split()
E = {
 "S01_jandays": dict(date="12-29", l1="2027년 1월", l2="내 띠 좋은 날", kind="days", pic="sun", v="voice/days1.wav", rows=[
    ("쥐", "10 22", "3 15 27"), ("소", "9 21", "4 16 28"), ("호랑이", "8 20", "5 17 29"), ("토끼", "7 19 31", "6 18 30"), ("용", "6 18 30", "7 19 31"), ("뱀", "5 17 29", "8 20"),
    ("말", "4 16 28", "9 21"), ("양", "3 15 27", "10 22"), ("원숭이", "2 14 26", "11 23"), ("닭", "1 13 25", "12 24"), ("개", "12 24", "1 13 25"), ("돼지", "11 23", "2 14 26")]),
 "S02_janmoney": dict(date="12-31", l1="1월 재물운", l2="좋은 띠 순위", rank=rk(tables6.BY["E_jan_money"]), v=V24 / "E_jan_money.mp3"),
 "S03_week0104": dict(date="01-03", l1="1월 4일부터 10일", l2="운이 좋은 띠 순위", rank=rk(tables6.BY["J1_week0104"]), v=V24 / "J1_week0104.mp3"),
 "S04_helper": dict(date="01-09", l1="2027년 귀인", l2="만나는 띠 순위", rank=N("말 돼지 토끼 뱀 양 호랑이 원숭이 닭 용 쥐 개 소"), v=V21 / "N0109_helper.mp3"),
 "S05_move": dict(date="01-11", l1="2027년 이사 운", l2="들어오는 띠 순위", rank=rk(tables6.BY["F_2027_move"]), v=V24 / "F_2027_move.mp3"),
 "S06_late": dict(date="01-16", l1="말년복", l2="타고난 띠 순위", rank=rk(tables7.BY["Q01_late"]), v=V24C / "Q01_late.wav"),
 "S07_work": dict(date="01-19", l1="2027년 일복", l2="터지는 띠 순위", rank=None, v=V21 / "N0105_workluck.mp3"),
}
sys.path.insert(0, str(H.parent / "261221"))
TOP, RH = 402, 90


def table(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1, f2 = fit(d, e["l1"], BK, 122, 980), fit(d, e["l2"], BK, 122, 980)
    for s, f, y, c in ((e["l1"], f1, 86, (255, 255, 255)), (e["l2"], f2, 228, GOLD)): d.text(((W - tw(d, s, f)) // 2, y), s, font=f, fill=c, stroke_width=9, stroke_fill=(4, 10, 8))
    rows = e["rows"] if e.get("kind") == "days" else e["rank"]; top = TOP
    if e.get("kind") == "days":
        top = TOP + 62; h = F(BK, 42); d.rounded_rectangle((36, TOP - 2, 1044, TOP + 58), radius=14, fill=(8, 30, 24, 255))
        for s, x, c in (("띠", 110, (230, 234, 226)), ("좋은 날", 450, GOLD), ("쉬어 갈 날", 772, (250, 170, 140))): d.text((x, TOP), s, font=h, fill=c)
    rh = RH if top == TOP else 85
    for k, r in enumerate(rows):
        y = top + k * rh; g = e.get("kind") != "days" and k < 3
        d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(96, 70, 14, 250) if g else ((14, 40, 32, 246) if k % 2 else (7, 22, 18, 246)), outline=GOLD + (255,) if g else None, width=3)
        cy = y + rh // 2
        def put(x, s, f, c, mid=False): d.text((x - (tw(d, s, f) // 2 if mid else 0), cy - int(f.size * .745)), s, font=f, fill=c)
        if e.get("kind") == "days":
            put(58, r[0] + "띠", F(BK, 58), (255, 255, 255)); a = F(BK, 54)
            for s, x, w, c in ((r[1], 330, 118, GOLD), (r[2], 700, 112, (255, 196, 170))):
                q = s.split()
                for j, z in enumerate(q): put(x + w * j + w // 2, z, a, c, True)
        else:
            put(112, f"{k + 1}위", F(BK, 54), GOLD, True); put(196, r + "띠", F(BK, 62), (255, 255, 255))
            for j, z in enumerate(Y[r].split()[:4]): put(536 + 140 * j, z, F(BK, 70), (255, 255, 255) if j % 2 else GOLD, True)
    yb = top + 12 * rh + 14
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, q = .5 * w, .397 * h, .463 * w;  # 정수리부터 턱까지(12-27 고침)
    c = fc.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((116, 116), Image.LANCZOS); m = Image.new("L", (116, 116), 0); ImageDraw.Draw(m).ellipse((2, 2, 114, 114), fill=255)
    d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(5, 14, 11, 238), outline=GOLD + (255,), width=3); im.paste(c, (48, yb + 10), m); d.ellipse((46, yb + 8, 166, yb + 128), outline=GOLD + (255,), width=3)
    d.text((188, yb + 4), e.get("foot", "저녁마다 새 순위가 올라와요"), font=F(BK, 54), fill=(255, 255, 255)); d.text((188, yb + 82), "홍책사, 가상인물. 띠로 보는 재미와 자기 성찰 풀이예요", font=F(SN, 29), fill=(206, 212, 204))
    return im, top, rh


def bg(e):
    n = e.get("pic") or PIC[e["rank"][0]]; b = cv2.cvtColor(cv2.imread(str(H / f"pic/{n}.jpg")), cv2.COLOR_BGR2RGB); return cv2.convertScaleAbs(cv2.GaussianBlur(b, (0, 0), 5), alpha=.55)


def build(k, still=False):
    e = E[k]; im, top, rh = table(e); b = bg(e); h, w = b.shape[:2]
    if still:
        s = W / w * 1.02; fr = cv2.warpAffine(b, np.float32([[s, 0, W / 2 - w / 2 * s], [0, s, HH / 2 - h / 2 * s]]), (W, HH)); return blend(np.ascontiguousarray(fr), im)
    vw = T / f"{k}_v.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(e["v"] if Path(e["v"]).is_absolute() else H / e["v"]), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,aresample=48000", "-ac", "1", str(vw)], check=True)
    y, _ = librosa.load(str(vw), sr=48000); iv = librosa.effects.split(y, top_db=38); vl = iv[-1][1] / 48000; tot = round(max(6.2, vl + .45), 2); n = int(round(tot * FPS)); days = e.get("kind") == "days"
    step = (tot - .9) / 12; order = list(range(12)) if days else list(range(11, -1, -1)); ev = [(0.0, "coin", .8)] + [(.15 + i * step, "ding" if (i == 11 and not days) else "pop", .55 if (i == 11 and not days) else .25) for i in range(12)]
    mw, bed, mix = T / f"{k}_m.wav", T / f"{k}_b.wav", T / f"{k}_x.wav"; hcs_music.make(tot, [(0, tot, "theme", "F" if int(k[2]) % 2 else "G")], str(mw), room=.2); sfx.mix(tot, str(bed), music=str(mw), music_gain=.55, events=ev); yb, sr = sf.read(bed); o = yb[:int(tot * sr)] * .34; m = min(len(o) - int(.05 * sr), len(y)); o[int(.05 * sr):int(.05 * sr) + m] += y[:m]; sf.write(mix, np.tanh(o / .95) * .95, sr)
    sil = T / f"{k}_s.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE)
    bands = {}
    for st in (0, 1):
        q = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); bands[st] = q
    for f in range(n):
        t = f / FPS; s = W / w * (1.02 + .06 * t / tot); fr = cv2.warpAffine(b, np.float32([[s, 0, W / 2 - w / 2 * s], [0, s, HH / 2 - h / 2 * s]]), (W, HH)); fr = blend(np.ascontiguousarray(fr), im)
        i = min(11, max(0, int((t - .15) / step))); r = order[i]; yy = top + r * rh; ov = fr.copy(); cv2.rectangle(ov, (38, yy + 4), (1042, yy + rh - 5), (255, 214, 110), -1); cv2.addWeighted(ov, .20, fr, .80, 0, fr); cv2.rectangle(fr, (36, yy + 2), (1044, yy + rh - 3), (255, 226, 130), 6, cv2.LINE_AA)
        if f == 0: Image.fromarray(blend(np.ascontiguousarray(cv2.warpAffine(b, np.float32([[s, 0, W / 2 - w / 2 * s], [0, s, HH / 2 - h / 2 * s]]), (W, HH))), im)).save(P / f"{k}_cover.jpg", quality=93)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); narr.loudnorm(sil, mix, P / f"{k}.mp4"); print("OK", k, tot, round(vl, 2), flush=True)


import tables4
E["S07_work"]["rank"] = [r[0] for r in tables4.BY["N0105_workluck"]["rows"]]; assert [r[0] for r in tables4.BY["N0109_helper"]["rows"]] == E["S04_helper"]["rank"]
for _k, _e in E.items():
    if _e.get("rank"): assert sorted(_e["rank"]) == sorted(PIC), _k
if __name__ == "__main__":
    if sys.argv[1] == "still": Image.fromarray(np.hstack([cv2.resize(build(k, True), (432, 768), interpolation=cv2.INTER_AREA) for k in (sys.argv[2:] or list(E)[:4])])).save("/tmp/v8.jpg", quality=90)
    else:
        for k in sys.argv[2:] or E: build(k)
