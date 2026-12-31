# 밝은 찾기표 v9(2026-12-31): 태어난 해를 묶음에서 찾는 한 화면 표, 책력 종이 바탕. 사용: python3 v9.py still | build [ID ...]
import subprocess, sys
from datetime import date, timedelta
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent
sys.path[:0] = [str(R / "261227"), str(R / "261224c"), str(R / "261224"), str(R / "261213"), str(R.parent / "tools")]
import cv2, numpy as np, soundfile as sf
import hcs_music, sfx, narr, jik7
from jik7 import REFS, tw
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, HH, FPS = 1080, 1920, 30
BK, SB, SM, SE = ("/usr/share/fonts/opentype/noto/" + n for n in ("NotoSansCJK-Black.ttc", "NotoSansCJK-Bold.ttc", "NotoSansCJK-Medium.ttc", "NotoSerifCJK-Black.ttc"))
F = lambda p, s: ImageFont.truetype(p, s, index=1)
INK, RED, NAVY, GRN, OCH, PAPER = (38, 30, 24), (178, 44, 34), (34, 62, 110), (26, 92, 66), (150, 92, 20), (250, 243, 226)
TT = "쥐 소 호랑이 토끼 용 뱀 말 양 원숭이 닭 개 돼지".split()
yrs = lambda z, a=1943, b=2002: [y for y in range(a, b + 1) if TT[(y - 4) % 12] == z]
T, P = H / "tmp", H / "pub"; T.mkdir(exist_ok=True); P.mkdir(exist_ok=True)
# --- 근거 계산
YH = {0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3, 4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6}; SH = [{8, 0, 4}, {11, 3, 7}, {2, 6, 10}, {5, 9, 1}]; BH = [{11, 0, 1}, {2, 3, 4}, {5, 6, 7}, {8, 9, 10}]; WJ = {0: 7, 7: 0, 1: 6, 6: 1, 2: 9, 9: 2, 3: 8, 8: 3, 4: 11, 11: 4, 5: 10, 10: 5}
def sc(s, b):
    if YH[s] == b: return 3
    if (s - b) % 12 == 6: return -3
    if s == b: return 1
    if any(s in g and b in g for g in SH): return 2
    if WJ[s] == b: return -1
    return 1 if any(s in g and b in g for g in BH) else 0
di = lambda d: (54 + (d - date(2000, 1, 1)).days) % 60 % 12
WK = [date(2027, 1, 4) + timedelta(7 * k) for k in range(4)]
RK = [x.split() for x in ("쥐 돼지 원숭이 닭 뱀 소 토끼 용 개 말 호랑이 양", "말 양 뱀 용 개 토끼 돼지 원숭이 닭 호랑이 쥐 소", "돼지 개 소 호랑이 쥐 토끼 용 말 양 뱀 원숭이 닭", "원숭이 닭 말 뱀 양 용 토끼 호랑이 개 쥐 소 돼지")]
def best():
    o = {k: [] for k in range(4)}
    for i, z in enumerate(TT):
        s = [sum(sc(i, di(a + timedelta(j))) for j in range(7)) for a in WK]; k = max(range(4), key=lambda q: (s[q], -RK[q].index(z))); o[k].append(z); print(z, s, [r.index(z) + 1 for r in RK], "->", k + 1)
    return o
# --- 그림
def paper():
    rg = np.random.default_rng(7); n = cv2.GaussianBlur(rg.normal(0, 1, (HH, W)).astype(np.float32), (0, 0), 1.2) * 5 + cv2.GaussianBlur(rg.normal(0, 1, (HH, W)).astype(np.float32), (0, 0), 40) * 90
    im = np.clip(np.array(PAPER, np.float32) + n[..., None], 0, 255).astype(np.uint8); im = Image.fromarray(im); d = ImageDraw.Draw(im)
    d.rectangle((22, 22, W - 22, HH - 22), outline=(170, 132, 74), width=5); d.rectangle((34, 34, W - 34, HH - 34), outline=(170, 132, 74), width=2); return im
def ctr(d, y, s, f, c, x=W // 2): d.text((x, y), s, font=f, fill=c, anchor="mm")
def fit(d, s, p, z, mw):
    while tw(d, s, F(p, z)) > mw: z -= 2
    return F(p, z)
def title(im, a, b):
    d = ImageDraw.Draw(im); ctr(d, 136, a, fit(d, a, BK, 78, 960), INK); ctr(d, 252, b, fit(d, b, BK, 112, 980), RED)
def foot(im, han, basis):
    d = ImageDraw.Draw(im); y = 1500
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, q = .5 * w, .397 * h, .463 * w
    c = fc.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((120, 120), Image.LANCZOS); m = Image.new("L", (264, 264), 0); ImageDraw.Draw(m).ellipse((4, 4, 260, 260), fill=255); m = m.resize((120, 120), Image.LANCZOS)
    d.rounded_rectangle((60, y, 1020, y + 164), radius=30, fill=(255, 252, 243), outline=(170, 132, 74), width=3); im.paste(c, (86, y + 8), m); d.ellipse((85, y + 7, 207, y + 129), outline=(170, 132, 74), width=3)
    d.text((146, y + 146), "가상인물", font=F(SB, 23), fill=(120, 106, 88), anchor="mm")
    d.text((236, y + 46), "홍책사 한 수", font=F(SB, 38), fill=RED, anchor="lm"); d.text((236, y + 106), han, font=fit(d, han, BK, 56, 760), fill=INK, anchor="lm")
    ctr(d, y + 196, basis, fit(d, basis, SM, 30, 940), (96, 82, 66)); ctr(d, y + 238, "띠로 보는 재미와 자기 성찰 풀이예요", F(SM, 28), (120, 106, 88))
def buckets(im, B, top=338, bot=1478, cols=7, fs=70, gap=14, hh=78):
    """B: [(색, 왼쪽 제목, 오른쪽 작은 글, [숫자...], {강조})]. 묶음마다 상자 위치를 돌려준다."""
    d = ImageDraw.Draw(im); rows = [-(-len(b[3]) // cols) for b in B]; rh = min(150 if cols < 6 else 108, (bot - top - gap * (len(B) - 1) - hh * len(B) - 20 * len(B)) // sum(rows)); y = top; box = []
    y += max(0, (bot - top - gap * (len(B) - 1) - sum(hh + 20 + r * rh for r in rows)) // 2)
    for (c, a, s, ys, em), r in zip(B, rows):
        h = hh + 20 + r * rh; d.rounded_rectangle((60, y, 1020, y + h), radius=24, fill=(255, 253, 247), outline=c, width=4); d.rounded_rectangle((60, y, 1020, y + hh), radius=24, fill=c); d.rectangle((60, y + hh - 24, 1020, y + hh), fill=c)
        f = F(BK, 50); d.text((88, y + hh // 2), a, font=f, fill=(255, 255, 255), anchor="lm"); x = 88 + tw(d, a, f) + 26; d.text((992, y + hh // 2 + 2), s, font=fit(d, s, SB, 36, 992 - x), fill=(255, 240, 206), anchor="rm")
        cw = 920 / cols
        for i, v in enumerate(ys): d.text((80 + cw * (i % cols + .5), y + hh + 10 + rh * (i // cols + .5)), f"{v % 100:02d}", font=F(BK, min(fs, int(rh * .86))), fill=RED if v in em else INK, anchor="mm")
        box.append((60, y, 1020, y + h)); y += h + gap
    return box
def A():
    im = paper(); title(im, "1월 네 주 가운데", "나한테 제일 편한 주는?"); b = best(); lab = ["1월 4일부터 10일", "1월 11일부터 17일", "1월 18일부터 24일", "1월 25일부터 31일"]
    B = [(c, lab[k], ", ".join(z + ("띠" if len(b[k]) < 4 else "") for z in b[k]), sorted(y for z in b[k] for y in yrs(z)), ()) for k, c in enumerate((RED, NAVY, GRN, OCH))]; x = buckets(im, B); foot(im, "편한 주에 미룬 약속 하나만", "태어난 해의 띠와 그 주 이레를 견준 표, 숫자는 태어난 해"); return im, x
def B_():
    im = paper(); title(im, "2027년 웃을 일 많은 집", "두 칸 다 있나요?"); g = "말 토끼 돼지 양 뱀".split(); a = sorted(y for z in g for y in yrs(z, 1941, 1970)); c = sorted(y for z in g for y in yrs(z, 1971, 2003)); em = set(yrs("말", 1941, 2003)); print("부모", a, "자녀", c, "빨강", sorted(em))
    x = buckets(im, [(NAVY, "첫째 칸, 부모님", "태어난 해", a, em), (GRN, "둘째 칸, 자녀", "태어난 해", c, em)], cols=5, fs=96, gap=34, hh=92); foot(im, "한 칸이면 그 사람이 먼저 전화", "양의 해와 짝이거나 같은 편인 띠, 빨간 숫자는 양과 짝인 말띠"); return im, x
def C():
    im = paper(); title(im, "쥐띠도 다 같은 쥐띠가 아니에요", "나는 무슨 색 띠?"); d = ImageDraw.Draw(im); L = [((250, 250, 248), INK, "흰", "0", "1", "쇠"), ((44, 44, 48), (255, 255, 255), "검은", "2", "3", "물"), ((38, 92, 160), (255, 255, 255), "푸른", "4", "5", "나무"), ((190, 44, 34), (255, 255, 255), "붉은", "6", "7", "불"), ((222, 168, 40), INK, "황금", "8", "9", "흙")]
    G = "흰 흰 검은 검은 푸른 푸른 붉은 붉은 황금 황금".split(); y, h, box = 344, 212, []
    for c, fc, n, p, q, el in L:
        d.rounded_rectangle((60, y, 1020, y + h), radius=24, fill=(255, 253, 247), outline=(150, 120, 74), width=3); d.rounded_rectangle((60, y, 300, y + h), radius=24, fill=c, outline=(150, 120, 74), width=3)
        d.text((180, y + 74), n, font=F(BK, 78), fill=fc, anchor="mm"); d.text((180, y + 156), f"끝자리 {p}, {q}", font=F(SB, 40), fill=fc, anchor="mm")
        for r, e in enumerate((p, q)):
            for i, dec in enumerate((1950, 1960, 1970, 1980)):
                Yv = dec + int(e); assert G[Yv % 10] == n; z = TT[(Yv - 4) % 12]; x = 318 + 176 * i; cy = y + 56 + 100 * r; t = f"{Yv % 100}"; f = F(BK, 54); d.text((x, cy), t, font=f, fill=RED, anchor="lm"); d.text((x + tw(d, t, f) + 8, cy + 2), z, font=F(SB, 44 if len(z) < 3 else 31), fill=INK, anchor="lm")
        box.append((60, y, 1020, y + h)); y += h + 14
    foot(im, "우리 집 색을 모아 보세요", "태어난 해 끝자리로 정하는 열 천간의 색, 2027년은 붉은 양의 해"); return im, box
E = {"A_janweek": (A, 9.0, "F"), "B_twobox": (B_, 9.0, "G"), "C_color": (C, 9.5, "D")}
def build(k):
    fn, tot, key = E[k]; im, box = fn(); base = np.asarray(im.convert("RGB")); im.convert("RGB").save(P / f"{k}_cover.jpg", quality=94); n = int(tot * FPS); st = 1.2; step = (tot - st - 1.0) / len(box)
    mw, bed, mix, sil = T / f"{k}_m.wav", T / f"{k}_b.wav", T / f"{k}_x.wav", T / f"{k}_s.mp4"; hcs_music.make(tot, [(0, tot, "theme", key)], str(mw), room=.2); sfx.mix(tot, str(bed), music=str(mw), music_gain=.6, events=[(0.0, "coin", .7)] + [(st + i * step, "pop", .35) for i in range(len(box))] + [(tot - 1.0, "ding", .5)])
    y, sr = sf.read(bed); sf.write(mix, y, sr)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS; fr = base.copy(); i = int((t - st) / step) if t >= st else -1
        if 0 <= i < len(box):
            u = (t - st) % step; a = min(1, u / .15, (step - u) / .15); x0, y0, x1, y1 = box[i]; q = fr[y0 + 6:y1 - 6, x0 + 6:x1 - 6]; q[:] = np.clip(q * (1 - .55 * a * (1 - np.array((255, 214, 92)) / 255)), 0, 255).astype(np.uint8); cv2.rectangle(fr, (x0 - 6, y0 - 6), (x1 + 6, y1 + 6), (214, 150, 20), max(1, int(9 * a)))
        z = 1 + .012 * np.sin(np.pi * t / tot); M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, HH / 2 * (1 - z)]]); fr = cv2.warpAffine(fr, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); narr.loudnorm(sil, mix, P / f"{k}.mp4"); print("OK", k, tot)
if __name__ == "__main__":
    ks = sys.argv[2:] or list(E)
    if sys.argv[1] == "still": Image.fromarray(np.hstack([np.asarray(E[k][0]()[0].convert("RGB").resize((594, 1056), Image.LANCZOS)) for k in ks])).save("/tmp/v9.png")
    else: [build(k) for k in ks]
