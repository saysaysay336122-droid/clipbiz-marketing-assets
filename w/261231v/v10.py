# 그림과 점수표 v10(2026-12-31): 위는 양 그림, 아래는 밝은 종이에 출생연도 42칸 점수. 사용: python3 v10.py still | build
import sys, subprocess, numpy as np, cv2, soundfile as sf
import v9
from v9 import F, BK, SB, SM, RED, INK, NAVY, TT, W, HH, FPS, T, P, H, R, ctr, fit, tw, hcs_music, sfx, narr, jik7, REFS
from PIL import Image, ImageDraw, ImageFilter
RANK = "말 토끼 돼지 양 뱀 호랑이 원숭이 닭 용 쥐 개 소".split(); BR = dict(zip(RANK, (30, 28, 26, 24, 21, 17, 15, 14, 11, 8, 5, 2)))
# 천간 끝자리(0 경 1 신 2 임 3 계 4 갑 5 을 6 병 7 정 8 무 9 기)와 2027년 정(불): 임은 합, 무기는 불이 살리는 흙, 병정은 같은 불, 갑을은 불을 살리는 나무, 경신은 불에 다듬는 쇠, 계는 마주침
ST = {2: 9, 8: 7, 9: 7, 6: 5, 7: 5, 4: 4, 5: 4, 0: 2, 1: 2, 3: 0}
score = lambda y: 60 + BR[TT[(y - 4) % 12]] + ST[y % 10]
YS = list(range(1948, 1990)); TOT = 7.6; SPLIT, PEND = 560, 1706
def art():
    im = Image.open(R / "261227/pic/sheep.jpg").convert("RGB"); w, h = im.size; k = 1180 / w; return im.resize((1180, int(h * k)), Image.LANCZOS)
def layer():
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((0, SPLIT - 14, W, PEND + 14), radius=56, fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    pp = v9.paper().convert("RGBA"); m = Image.new("L", (W, HH), 0); ImageDraw.Draw(m).rounded_rectangle((0, SPLIT, W, PEND), radius=56, fill=255); pl = Image.new("RGBA", (W, HH), (252, 246, 232, 255)); im.paste(pl, (0, 0), m); d = ImageDraw.Draw(im)
    def st(y, s, f, c): d.text((W // 2, y), s, font=f, fill=c, stroke_width=9, stroke_fill=(8, 20, 18), anchor="mm")
    st(96, "2027년 붉은 양의 해", F(BK, 68), (255, 255, 255)); st(212, "우리 식구는 몇 점?", fit(d, "우리 식구는 몇 점?", BK, 120, 1000), (255, 212, 92))
    x0, y0, cw, rh, g = 36, SPLIT + 34, 168, 126, 0
    for i, y in enumerate(YS):
        c, r = i % 6, i // 6; a, b = x0 + cw * c, y0 + rh * r; s = score(y); hi = s >= 90
        d.rounded_rectangle((a + 5, b + 5, a + cw - 5, b + rh - 5), radius=18, fill=(255, 226, 150) if hi else (255, 255, 252), outline=(206, 160, 70) if hi else (222, 208, 180), width=3)
        d.text((a + cw // 2, b + 32), f"{y % 100}년생", font=F(SB, 34), fill=(70, 58, 44), anchor="mm"); d.text((a + cw // 2, b + 82), f"{s}", font=F(BK, 64), fill=RED if hi else INK, anchor="mm")
    y = y0 + rh * 7 + 16
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, q = .5 * w, .397 * h, .463 * w; c = fc.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((116, 116), Image.LANCZOS); mm = Image.new("L", (232, 232), 0); ImageDraw.Draw(mm).ellipse((3, 3, 229, 229), fill=255); im.paste(c, (56, y + 4), mm.resize((116, 116), Image.LANCZOS)); d.text((114, y + 136), "가상인물", font=F(SB, 23), fill=(110, 96, 78), anchor="mm")
    d.text((196, y + 34), "홍책사 한 수", font=F(SB, 36), fill=RED, anchor="lm"); d.text((196, y + 92), "제일 낮은 사람은 밥값 면제", font=F(BK, 56), fill=INK, anchor="lm")
    d.text((196, y + 150), "띠와 태어난 해 글자를 견준 재미 점수, 자기 성찰 풀이예요", font=F(SM, 29), fill=(110, 96, 78), anchor="lm"); return im
def frame(t, a, l):
    z = 1 + .05 * t / TOT; w = int(1080 / z); x = (1180 - w) // 2; hh = int(700 / z); y = 402; c = a[y:y + hh, x:x + w]; fr = np.zeros((HH, W, 3), np.uint8); fr[:700] = cv2.resize(c, (W, 700), interpolation=cv2.INTER_LINEAR); bs = a.shape[0] - 320; fr[PEND - 60:] = cv2.resize(a[bs:, 0:1180], (W, 293), interpolation=cv2.INTER_AREA)[-(HH - PEND + 60):]; g = np.linspace(.5, 1, 400)[:, None, None]; fr[:400] = (fr[:400] * g).astype(np.uint8); al = l[..., 3:].astype(np.float32) / 255; return (fr * (1 - al) + l[..., :3] * al).astype(np.uint8)
def glint(fr, t):
    r = int((t - 1.0) / .75)
    if t < 1.0 or r > 6: return fr
    u = ((t - 1.0) % .75) / .75; a = min(1, u / .2, (1 - u) / .2); y0 = SPLIT + 34 + 126 * r; cv2.rectangle(fr, (36, y0 + 2), (1044, y0 + 124), (214, 60, 40), max(1, int(7 * a))); return fr
if __name__ == "__main__":
    print({z: [(y % 100, score(y)) for y in YS if TT[(y - 4) % 12] == z] for z in RANK}); a, l = np.asarray(art()), np.asarray(layer())
    if sys.argv[1] == "still": Image.fromarray(np.hstack([frame(0, a, l), glint(frame(3, a, l), 3.0)])).resize((1188, 1056), Image.LANCZOS).save("/tmp/v10.png"); sys.exit()
    mw, bed, sil = T / "s_m.wav", T / "s_b.wav", T / "s_s.mp4"; hcs_music.make(TOT, [(0, TOT, "theme", "G")], str(mw), room=.2); sfx.mix(TOT, str(bed), music=str(mw), music_gain=.6, events=[(0, "coin", .7)] + [(1 + .75 * i, "pop", .3) for i in range(7)] + [(6.4, "ding", .5)])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE); rg = np.random.default_rng(3); fl = [(rg.uniform(0, W), rg.uniform(0, 560), rg.uniform(3, 7), rg.uniform(40, 90)) for _ in range(46)]
    for f in range(int(TOT * FPS)):
        t = f / FPS; fr = frame(t, a, l); sn = fr[:SPLIT - 6].copy()
        for x, y, s, v in fl: cv2.circle(sn, (int(x + 14 * np.sin(t * 1.3 + x)), int((y + v * t) % (SPLIT - 10))), int(s), (255, 255, 255), -1, cv2.LINE_AA)
        fr[:SPLIT - 6] = cv2.addWeighted(sn, .7, fr[:SPLIT - 6], .3, 0); fr = glint(fr, t); p.stdin.write(fr.tobytes())
        if f == 0: Image.fromarray(fr).save(P / "S_score_cover.jpg", quality=94)
    p.stdin.close(); p.wait(); narr.loudnorm(sil, bed, P / "S_score.mp4"); print("OK")
