# 홍책사 옛말 풀이: 소한과 대한(2026-12-31). 구글 플로우 사진 네 장(Nano Banana 3)과 움직이는 장면(Veo 3.1 Lite), 낭독(플로우 목소리 '홍책사')을 쓴다.
# 표시 무늬는 지우지 않는다. flow/so/s1~s4.mp4 가 없으면 사진으로, voice/so_a~c.wav 가 없으면 음악만으로 콘티 판을 만든다. 사용: python3 sohan.py [check]
import os, subprocess, sys
from pathlib import Path
import folk10 as K
from folk10 import np, cv2, W, HH, H, T, E, X, S, SE, SA, SB, WH, GO, SM, TAG, kb, text, put, endcard, endtext, yy, Image, ImageDraw, hcs_music, sfx
P = S / "flow/so"; V = Path(os.environ.get("SO_VOICE", H / "voice")); OUT = Path(os.environ.get("SO_OUT", H / "pub"))
def mask(top, y0=980, y1=700): return (1 - top * np.clip((y0 - yy) / y1, 0, 1))[..., None]
def scene_src(i, a, d, top, y0=980, y1=700):
    m = cv2.merge([(mask(top, y0, y1) * 255).astype(np.uint8)[..., 0]] * 3) if mask(top, y0, y1).shape[1] == W else cv2.merge([np.repeat((mask(top, y0, y1) * 255).astype(np.uint8)[..., 0], W, 1)] * 3)
    c = P / f"s{i}.mp4"
    if c.exists():
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", str(c), "-t", str((d + X + .1) / SL.get(i, 1.0)), "-vf", (f"setpts={SL[i]:.4f}*PTS,minterpolate=fps=30:mi_mode=blend," if SL.get(i, 1.0) > 1.001 else "") + f"fps=30,scale={W}:{HH}:flags=lanczos,unsharp=5:5:0.4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE).stdout
        f = np.frombuffer(r, np.uint8).reshape(-1, HH, W, 3); g = lambda t: f[min(len(f) - 1, max(0, int(t * 30)))]
        if i == 1: g = back(g, a)
    else: g = kb(cv2.cvtColor(cv2.imread(str(P / f"s{i}.jpg")), cv2.COLOR_BGR2RGB), d, 1.0, 1.06, 540, 1150); g = K.snowy(g)
    return lambda t: cv2.multiply(g(t), m, scale=1 / 255)
def back(g, a):
    """대한이 다가오며 커지는 만큼 화면을 아래 가운데 기준으로 줄여 갓 끝을 585 아래에 둔다. 모자란 가장자리는 바깥쪽 배경(하늘, 담)을 조금 늘려 메운다. 표시 무늬는 남는다."""
    U, V_ = np.arange(W, dtype=np.float32), np.arange(HH, dtype=np.float32)
    def h(t):
        top = np.interp(t + a, [0, 1, 2, 3, 4, 5], [591, 563, 516, 479, 469, 500]); z = min(1.0, (HH - 585) / (HH - top)); e = (1 - z) * W / 2; gy = (1 - z) * HH
        if z > .999: return g(t)
        mx = np.interp(U, [0, e + z * 150, W - e - z * 150, W], [0, 150, W - 150, W]).astype(np.float32); my = np.interp(V_, [0, gy + z * 260, HH], [0, 260, HH]).astype(np.float32)
        return cv2.remap(g(t), np.tile(mx, (HH, 1)), np.repeat(my[:, None], W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return h
def who(g, x, y):
    im = Image.new("L", (W, HH), 0); ImageDraw.Draw(im).text((x, y), "가상인물", font=K.Z.F(SA, 34), fill=255, anchor="mm"); a = np.asarray(im, np.float32)[..., None] / 255
    sk = Image.new("L", (W, HH), 0); ImageDraw.Draw(sk).text((x, y), "가상인물", font=K.Z.F(SA, 34), fill=255, anchor="mm", stroke_width=5, stroke_fill=255); b = cv2.GaussianBlur(np.asarray(sk, np.float32) / 255, (0, 0), 2)[..., None]; s = slice(max(0, y - 50), y + 50)
    def h(t): f = g(t).astype(np.float32); f[s] = (f * (1 - np.clip(b, 0, .72)) * (1 - a) + 255 * a)[s]; return f.astype(np.uint8)
    return h
VO = [V / f"so_{k}.wav" for k in "abc"]; ALL = all(x.exists() for x in VO); q = [4.4, 4.4, 8.0, 6.0]; slow3 = 1.0
C = dict(t47=1.6, t23=4.2, t24=4.9, one=6.0, name=1.8, scarf=3.6)  # 낭독이 없을 때 글자가 나오는 때(장면 안 초)
if ALL:
    import json, wave
    def wl(x): w = wave.open(str(x)); return w.getnframes() / w.getframerate()
    J = json.loads((V / "so_cue.json").read_text()) if (V / "so_cue.json").exists() else {}; L = [wl(x) for x in VO]; J = {k: v + .2 for k, v in J.items() if k in C}; C.update(J)
    s2 = json.loads((V / "so_cue.json").read_text()).get("a2", 4.42) if (V / "so_cue.json").exists() else 4.42; q[0] = round(s2 + .25 - .12, 2); q[1] = round(max(3.6, .25 + L[0] + .35 - q[0]), 2)
    q[2] = round(max(7.4, .2 + L[1] + .45), 2); q[3] = round(max(5.6, .2 + L[2] + .7), 2); slow3 = max(1.0, (q[2] + .4) / 7.95)
SL = {3: slow3, 4: max(1.0, (q[3] + .4) / 7.7)}; B = np.cumsum([0] + q)
def score(g):
    """두 영감님 머리 위에 이긴 해의 수를 띄운다. 왼쪽 대한 23, 오른쪽 소한 24."""
    L = text([("대한 23번", 706, 78, WH, SE, C["t23"])]); R = text([("소한 24번", 706, 92, GO, SE, C["t24"])])
    def h(t):
        f = np.ascontiguousarray(g(t)).copy()
        for lay, dx in ((L, -250), (R, 250)):
            k = np.zeros_like(f); put(k, lay, t); k = np.roll(k, dx, 1); M = k.max(2, keepdims=True).astype(np.float32) / 255; sh = cv2.GaussianBlur(M[..., 0], (0, 0), 14)[..., None]
            f = (f * (1 - np.clip(sh * 1.5, 0, .75)) * (1 - M) + k.astype(np.float32)).clip(0, 255).astype(np.uint8)
        return f
    return h
SC = [(q[0], who(scene_src(1, .2, q[0], .45), 260, 960), [("대한이 소한 집에", 266, 98, WH, SE, -1), ("놀러 갔다가", 382, 98, WH, SE, -1), ("얼어 죽었대요", 500, 108, GO, SE, -1)]),
      (q[1], who(scene_src(2, .2, q[1], .86, 1000, 520), 860, 1130), [("이름은 대한이", 290, 96, WH, SE, .28), ("더 큰데", 410, 96, WH, SE, .28), ("더 추운 건 소한이래요", 532, 92, GO, SE, 1.6)]),
      (q[2], who(score(scene_src(3, 0, q[2], .84, 1040, 420)), 600, 1050), [("진짜로 재 보면", 286, 100, WH, SE, .28), ("47년 동안 더 추웠던 해는", 402, 70, WH, SE, C["t47"]), ("딱 한 번 차이", 512, 104, GO, SE, C["one"]), ("1973년부터 2019년까지, 문화일보 보도", 598, 38, SM, SA, C["t23"])]),
      (q[3], who(scene_src(4, .2, q[3], .60, 900, 620), 106, 905), [("오늘 밤 11시 10분, 소한", 286, 82, WH, SE, .28), ("이름 작다고 얕보지 말고", 400, 84, WH, SE, C["name"]), ("목도리 하나 더", 520, 112, GO, SE, C["scarf"])])]
SC.append((E, kb(endcard(), E, 1.0, 1.03, 540, 400), endtext("추위 타는 사람에게 보낼", "옛말 하나 더")))
D = [s[0] for s in SC]; B = np.cumsum([0] + D); TOT = float(B[-1]); TX = [text(s[2]) for s in SC]; n = os.environ.get("SO_NAME", "sohan0105m"); N = len(SC) - 1
def scene(i, t):
    f = np.ascontiguousarray(SC[i][1](t)).copy(); put(f, TX[i], t)
    if i < N: put(f, TAG, 9)
    return f
if __name__ == "__main__":
    chk = "check" in sys.argv; sil = T / f"{n}_s.mp4"; out = []; f = SC[0][1](2.2).copy(); put(f, TX[0], 9); put(f, TAG, 9); Image.fromarray(f).save(OUT / f"{n}_cover.jpg", quality=93)
    p = None if chk else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE)
    st = {0, int((B[1] + 3) * 30), int((B[2] + 3) * 30), int((B[2] + 7.4) * 30), int((B[3] + 5) * 30), int((B[4] + 3.5) * 30)}
    for k in range(int(TOT * 30)):
        if chk and k not in st: continue
        t = k / 30; i = int(np.searchsorted(B, t, side="right") - 1); f = scene(i, t - B[i])
        if i > 0 and t - B[i] < X: e = (t - B[i]) / X; f = cv2.addWeighted(scene(i - 1, t - B[i - 1]), 1 - e, f, e, 0)
        out.append(cv2.resize(f, (432, 768), interpolation=cv2.INTER_AREA)) if chk else p.stdin.write(f.tobytes())
    if chk: Image.fromarray(np.vstack([np.hstack(out[:3]), np.hstack(out[3:6])])).save(T / f"check_{n}.jpg", quality=90); print(len(out), round(TOT, 1)); sys.exit()
    p.stdin.close(); p.wait(); mu, mx = T / f"{n}_m.wav", T / f"{n}_x.wav"; c = float(B[N]); vo = [(x, a) for x, a in ((V / "so_a.wav", .25), (V / "so_b.wav", float(B[2]) + .2), (V / "so_c.wav", float(B[3]) + .2)) if ALL]
    hcs_music.make(TOT, [(0, c, "comedy", "G"), (c, TOT, "theme", "G")], str(mu), room=.22); sfx.mix(TOT, str(mx), music=str(mu), music_gain=.34 if vo else .70, events=[(float(B[2]) + C["t23"], "pop", .26), (float(B[2]) + C["t24"], "pop", .30), (float(B[2]) + C["one"], "chime", .26), (c + .2, "coin", .34)])
    IN = sum([["-i", str(x)] for x, _ in vo], []); cl = [(P / f"s{i + 1}.mp4", [.2, .2, 0, .2][i], q[i], float(B[i])) for i in range(4) if (P / f"s{i + 1}.mp4").exists()]; IN += sum([["-ss", str(a), "-t", str(d), "-i", str(x)] for x, a, d, _ in cl], [])
    z = [f"[{j + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0,adelay={int(a * 1000)}:all=1[v{j}]" for j, (_, a) in enumerate(vo)] + [f"[{j + 2 + len(vo)}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.12,afade=t=out:st={d - .5}:d=0.5,volume={((.30, 0, .22, .35) if ALL else (.5, 0, .4, .6))[j]},adelay={int(b * 1000)}:all=1[c{j}]" for j, (_, a, d, b) in enumerate(cl)]
    lab = "".join(f"[v{j}]" for j in range(len(vo))) + "".join(f"[c{j}]" for j in range(len(cl))); z += [f"[1:a]aformat=channel_layouts=stereo,aresample=48000[m]", f"[m]{lab}amix=inputs={1 + len(vo) + len(cl)}:normalize=0:duration=first,afade=t=out:st={TOT - .7}:d=0.7,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=.60:level=false,aresample=48000,lowpass=f=15500[o]"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sil), "-i", str(mx)] + IN + ["-filter_complex", ";".join(z), "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-aac_coder", "fast", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", "-shortest", str(OUT / f"{n}.mp4")], check=True); print(n, round(TOT, 1))
