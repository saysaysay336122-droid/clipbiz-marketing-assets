# 01-17 유튜브용 낭독판(1월 18~24일 순위). 사람 목소리 녹음 조각을 이어 붙이고 띠 그림과 끝 표를 얹는다.
# 사용: python3 voice17.py 녹음.wav 결과.mp4
import subprocess, sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent
sys.path[:0] = [str(R / "261227"), str(R / "261224c"), str(R / "261224"), str(R / "261213"), str(R.parent / "tools")]
import cv2, librosa, numpy as np, soundfile as sf
import read7, v8, narr, hcs_music, sfx
from read7 import base, view, cap, brand, foot, blend, W, HH, FPS
from read_scripts import r
from PIL import Image, ImageDraw
REC, OUT = sys.argv[1], sys.argv[2]; T = Path("/home/claude/wk/voice/tmp"); T.mkdir(exist_ok=True); SR = 48000
RANK = "돼지 개 소 호랑이 쥐 토끼 용 말 양 뱀 원숭이 닭".split()
# (녹음 시작, 끝, 뒤 쉼, 화면 글, 그림, 순위)
P = [
 (44.70, 48.62, .28, None, "@N", None),
 (49.11, 51.19, .26, "", "rooster", r(12, "닭")), (51.48, 53.28, .26, "", "monkey", r(11, "원숭이")), (53.57, 54.82, .28, "", "snake", r(10, "뱀")),
 (55.20, 57.07, .34, "이번 주는\n*서두르지 않으면* 돼요", "road", None),
 (57.56, 58.59, .24, "", "sheep", r(9, "양")), (58.95, 60.05, .24, "", "horse", r(8, "말")), (60.21, 61.29, .30, "", "dragon", r(7, "용")),
 (61.63, 62.66, .24, "", "rabbit", r(6, "토끼")), (62.95, 63.98, .24, "", "rat", r(5, "쥐")), (64.36, 65.52, .32, "", "tiger", r(4, "호랑이")),
 (65.78, 67.09, .36, "이제 *셋* 남았어요", "sun", None),
 (67.53, 68.52, .22, "", "ox", r(3, "소")), (68.94, 70.83, .32, "지난주 *맨 끝*에서 올라왔어요", None, r(3, "소")), (71.23, 72.21, .45, "", "dog", r(2, "개")),
 (72.50, 73.00, .65, "*1위*는", "store", None), (73.03, 73.58, .24, "", "pig", r(1, "돼지")),
 (74.19, 76.36, .45, "*토요일도 일요일도*\n편한 날이에요", None, r(1, "돼지")),
 (76.89, 79.53, .34, "T", None, None), (79.81, 82.02, 1.10, "T", None, None)]
raw = T / "enh.wav"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", REC, "-af", "aresample=48000,highpass=f=75,afftdn=nr=8:nf=-52,equalizer=f=260:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.1:g=1.5,acompressor=threshold=-24dB:ratio=3:attack=6:release=110:makeup=2", "-ac", "1", "-ar", str(SR), str(raw)], check=True)
Y, _ = librosa.load(str(raw), sr=SR); y0, _ = librosa.load(REC, sr=SR)
def cut(a, b, pre=.03, post=.05):
    if abs(b - 73.00) < .001: post = .01
    if abs(a - 73.03) < .001: pre = 0
    s = Y[int((a - pre) * SR):int((b + post) * SR)].copy(); f = int(.008 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    e = np.array([np.sqrt(np.mean(s[i:i + 2400] ** 2)) for i in range(0, max(1, len(s) - 2400), 1200)]); lv = np.percentile(e, 80); return s * float(np.clip(.12 / lv, .6, 1.7))
st, out, t = [], [np.zeros(int(.04 * SR))], .04
for a, b, g, *_ in P:
    s = cut(a, b); st.append(t); out += [s, np.zeros(int(g * SR))]; t += (len(s) + int(g * SR)) / SR
voc = np.concatenate(out); tot = len(voc) / SR; sf.write(T / "voice.wav", voc, SR); print("길이", round(tot, 2))
ep = dict(chip="1월 18일부터 24일 띠 순위", hook="1월 18일부터 한 주\n*우리 집 띠*는\n몇 위일까요?", rows=[("", p[3], p[4], p[5]) for p in P])
s0 = [0.0] + [x - .04 for x in st[1:]]; en = s0[1:] + [tot]
iT = next(i for i, p in enumerate(P) if p[3] == "T"); S = []
for i, p in enumerate(P[:iT]):
    if p[4]: S.append([p[4], s0[i], en[i]])
    else: S[-1][2] = en[i]
caps = [cap(ep, i) for i in range(iT)]; br, ft = brand(ep), foot(ep, None)
# 끝 표
e = dict(l1="1월 18일부터 24일", l2="운이 좋은 띠 순위", rank=RANK, foot=""); tb, top, rh = v8.table(e); bgim = v8.bg(e); yb = top + 12 * rh + 14
def pill(a, b):
    im = tb.copy(); d = ImageDraw.Draw(im); x0, y1 = 180, yb
    d.rounded_rectangle((176, y1 + 5, 1010, y1 + 131), radius=50, fill=(5, 14, 11, 255))
    d.text((190, y1 + 38), a, font=v8.F(v8.SB, 44), fill=(255, 255, 255), anchor="lm"); d.text((190, y1 + 98), b, font=v8.F(v8.BK, 54), fill=v8.GOLD, anchor="lm")
    g = v8.F(v8.SN, 30); s = "홍책사는 가상인물, 띠로 보는 재미와 자기 성찰 풀이예요"; d.text((540, y1 + 168), s, font=g, fill=(226, 230, 222), stroke_width=3, stroke_fill=(0, 0, 0), anchor="mm"); return im
pl = [pill("추운 주엔", "따뜻한 밥부터 챙겨 드세요"), pill("새 순위는 일요일 저녁마다", "구독해 두세요")]
# 소리
ranks = [s0[i] for i, p in enumerate(P[:iT]) if p[5] and p[3] == "" and p[5]["rank"] not in (1,)]
one = next(s0[i] for i, p in enumerate(P) if p[5] and p[5]["rank"] == 1)
mw = T / "m.wav"; hcs_music.make(tot, [(0, tot, "theme", "F")], str(mw), room=.25)
bed = T / "bed.wav"; sfx.mix(tot, str(bed), music=str(mw), music_gain=.5, events=[(0.0, "coin", .8)] + [(x, "pop", .4) for x in ranks] + [(one - .02, "bell", .75), (s0[iT], "coin", .6)])
b_, sr = sf.read(bed); b_ = b_ if b_.ndim == 1 else b_.mean(1); m = int(tot * SR); mix = np.zeros(m); k = min(m, len(b_)); mix[:k] += b_[:k] * .26; k = min(m, len(voc)); mix[:k] += voc[:k] * 1.25
sf.write(T / "mix.wav", np.tanh(mix / .95) * .95, SR)
# 그림
sil = T / "sil.mp4"; pp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE)
cur = None; prev = None; fr0 = None; n = int(round(tot * FPS)); sT = s0[iT]
for f in range(n):
    t = f / FPS; i = max(j for j in range(len(s0)) if s0[j] <= t + 1e-6)
    if i >= iT:
        h, w = bgim.shape[:2]; s = W / w * (1.02 + .05 * (t - sT) / (tot - sT)); fr = np.ascontiguousarray(cv2.warpAffine(bgim, np.float32([[s, 0, W / 2 - w / 2 * s], [0, s, HH / 2 - h / 2 * s]]), (W, HH))); fr = blend(fr, pl[i - iT])
        if t - sT < .2 and fr0 is not None: q = (t - sT) / .2; fr = cv2.addWeighted(fr, q, last, 1 - q, 0)
        pp.stdin.write(fr.tobytes()); continue
    s = next(x for x in S if x[1] <= t + 1e-6 < x[2] or x is S[-1])
    if cur is not s: prev = fr0; cur, bs = s, base(s[0])
    fr = np.ascontiguousarray(view(bs, s[0], t - s[1], s[2] - s[1], s is S[0]))
    if prev is not None and t - s[1] < .16: q = (t - s[1]) / .16; fr = cv2.addWeighted(fr, q, prev, 1 - q, 0)
    fr0 = fr.copy(); same = i and P[i][5] and P[i - 1][5] == P[i][5]; u = 1 if i == 0 or same else min(1, (t - s0[i] + 1 / FPS) / .12)
    fr = blend(fr, br); fr = blend(fr, ft) if i else fr; fr = blend(fr, caps[i], u, int(18 * (1 - u))); last = fr.copy()
    if f == 3: Image.fromarray(fr).save(str(OUT).replace(".mp4", "_cover.jpg"), quality=92)
    pp.stdin.write(fr.tobytes())
pp.stdin.close(); pp.wait(); narr.loudnorm(sil, T / "mix.wav", OUT); json.dump([round(x, 2) for x in s0], open(T / "s0.json", "w")); print("OK", [round(x, 2) for x in s0])
