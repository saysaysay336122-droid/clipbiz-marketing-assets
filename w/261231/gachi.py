# 홍책사 옛말 풀이: 아침 까치(2026-12-31). 구글 플로우(Veo 3.1 Lite)로 만든 움직이는 장면 다섯 개를 쓴다. 표시 무늬는 지우지 않는다. 사용: python3 gachi.py [check]
import subprocess, sys
import folk10 as K
from folk10 import np, cv2, W, HH, H, T, E, X, S, SE, SA, WH, GO, SM, TAG, kb, text, put, endcard, endtext, yy, Image, hcs_music, sfx
Y3 = np.clip((yy - 700) / 420, 0, 1)
def clip(i, a, d, top=.72):
    n = int((d + X + .1) * 30); r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", str(S / f"flow/f{i}.mp4"), "-t", str(d + X + .1), "-vf", f"fps=30,scale={W}:{HH}:flags=lanczos,unsharp=5:5:0.4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE).stdout
    f = np.frombuffer(r, np.uint8).reshape(-1, HH, W, 3); m = (1 - top * (1 - Y3) * np.clip((980 - yy) / 700, 0, 1))[..., None]; m = np.repeat((m * 255).astype(np.uint8), W, 1) if m.shape[1] == 1 else (m * 255).astype(np.uint8); m = cv2.merge([m[..., 0]] * 3)
    return lambda t: cv2.multiply(f[min(len(f) - 1, max(0, int(t * 30)))], m, scale=1 / 255)
def who(g):
    im = Image.new('L', (W, HH), 0); from PIL import ImageDraw; d = ImageDraw.Draw(im); d.text((1036, 1130), '가상인물', font=K.Z.F(SA, 38), fill=255, anchor='rm'); a = np.asarray(im, np.float32)[..., None] / 255; sk = Image.new('L', (W, HH), 0); ImageDraw.Draw(sk).text((1036, 1130), '가상인물', font=K.Z.F(SA, 38), fill=255, anchor='rm', stroke_width=5, stroke_fill=255); b = cv2.GaussianBlur(np.asarray(sk, np.float32) / 255, (0, 0), 2)[..., None]
    def h(t): f = g(t).astype(np.float32); f[1080:1180] = (f * (1 - np.clip(b, 0, .72)) * (1 - a) + 255 * a)[1080:1180]; return f.astype(np.uint8)
    return h
q = [4.0, 4.0, 4.4, 4.2, 4.6]; B = np.cumsum([0] + q); A0 = [.15, .4, 2.0, 3.0, 3.35]
SC = [(q[0], clip(1, A0[0], q[0], .55), [("아침에 까치가 울면", 300, 104, WH, SE, -1), ("반가운 사람이 온대요", 428, 104, GO, SE, -1), ("근거가 있는 말일까요?", 546, 66, WH, SE, 1.5)]),
      (q[1], clip(2, A0[1], q[1], .80), [("까치는 사람 얼굴을", 300, 100, WH, SE, .28), ("알아본대요", 424, 116, GO, SE, .28), ("서울대 연구팀이 까치로 해 본 실험, 2011년", 540, 42, SM, SA, 1.2)]),
      (q[2], clip(3, A0[2], q[2], .80), [("그래서 낯선 얼굴이 오면", 280, 84, WH, SE, .28), ("크게 울었을 거라는", 384, 92, GO, SE, .9), ("풀이가 있어요", 488, 92, GO, SE, .9)]),
      (q[3], who(clip(4, A0[3], q[3], .85)), [("기다리는 사람한테는", 300, 92, WH, SE, .28), ("그 소리가", 420, 100, GO, SE, 1.0), ("제일 반가웠겠죠", 540, 100, GO, SE, 1.0)]),
      (q[4], clip(5, A0[4], q[4] - .1, .55), [("방금 떠오른 얼굴이 있으면", 296, 84, WH, SE, .28), ("까치보다 먼저", 418, 108, GO, SE, 1.2), ("전화해 보세요", 546, 108, GO, SE, 1.2)])]
SC.append((E, kb(endcard(), E, 1.0, 1.03, 540, 400), endtext("보고 싶은 사람에게 보낼", "옛말 하나 더")))
D = [s[0] for s in SC]; B = np.cumsum([0] + D); TOT = float(B[-1]); TX = [text(s[2]) for s in SC]; n = "gachi2027"
def scene(i, t):
    f = np.ascontiguousarray(SC[i][1](t)).copy(); put(f, TX[i], t)
    if i < 5: put(f, TAG, 9)
    return f
chk = "check" in sys.argv; sil = T / f"{n}_s.mp4"; out = []; f = SC[0][1](1.2).copy(); put(f, TX[0], 9); put(f, TAG, 9); Image.fromarray(f).save(H / f"pub/{n}_cover.jpg", quality=93)
p = None if chk else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE); st = {int((B[i] + x) * 30) for i in range(6) for x in (.05, D[i] - .4)}
for k in range(int(TOT * 30)):
    if chk and k not in st: continue
    t = k / 30; i = int(np.searchsorted(B, t, side="right") - 1); f = scene(i, t - B[i])
    if i > 0 and t - B[i] < X: e = (t - B[i]) / X; f = cv2.addWeighted(scene(i - 1, t - B[i - 1]), 1 - e, f, e, 0)
    out.append(cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA)) if chk else p.stdin.write(f.tobytes())
if chk: Image.fromarray(np.vstack([np.hstack(out[:6]), np.hstack(out[6:12])])).save(T / f"check_{n}.jpg", quality=88); print(len(out)); sys.exit()
p.stdin.close(); p.wait(); mu, mx = T / f"{n}_m.wav", T / f"{n}_x.wav"; c = float(B[5]); hcs_music.make(TOT, [(0, c, "romance", "G"), (c, TOT, "theme", "G")], str(mu), room=.22)
sfx.mix(TOT, str(mx), music=str(mu), music_gain=.60, events=[(c + .2, "coin", .34)]); g = [.75, .5, .85, .5, .6]; IN = sum([["-ss", str(A0[i]), "-t", str(q[i]), "-i", str(S / f"flow/f{i + 1}.mp4")] for i in range(5)], [])
fl = ";".join(f"[{i + 2}:a]aresample=48000,afade=t=in:d=0.12,afade=t=out:st={(q[i]) - .5}:d=0.5,volume={g[i]},adelay={int(B[i] * 1000)}:all=1[a{i}]" for i in range(5))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sil), "-i", str(mx)] + IN + ["-filter_complex", fl + ";[1:a]aformat=channel_layouts=stereo,aresample=48000[m];[m][a0][a1][a2][a3][a4]amix=inputs=6:normalize=0:duration=first,afade=t=out:st=%s:d=0.7,loudnorm=I=-15:TP=-2:LRA=11,aresample=48000[o]" % (TOT - .7), "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-movflags", "+faststart", "-shortest", str(H / f"pub/{n}.mp4")], check=True); print(n, round(TOT, 1))
