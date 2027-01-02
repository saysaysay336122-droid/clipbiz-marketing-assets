"""영수증 편(2027-01-02). 프린터에서 한 줄씩 찍혀 올라오는 영수증. 사람 그림 없음, 실제 사진 배경(Pexels), 소리는 직접 만든 것.
사용: python3 rc.py still|build ID..."""
import sys, subprocess, pathlib, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS = 1080, 1920, 30
GB, G14, PEN = (str(H / "font" / n) for n in ("DoHyeon-Regular.ttf", "DoHyeon-Regular.ttf", "pen.ttf")); NB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F = lambda p, s: ImageFont.truetype(p, s, index=1) if p.endswith("ttc") else ImageFont.truetype(p, s)
PW, SLOT, INK = 900, 1610, (38, 36, 40)
R = {
 "R1_mom": dict(h=("엄마한테서", "청구서가 왔다"), bg="7190547", tint=(1.0, .92, .80), shop="엄마네 밥집", sub="24시간 영업, 쉬는 날 없음", t="엄마가 보낸 영수증", rows=[("새벽밥", "4380그릇"), ("도시락", "2160개"), ("\"나는 됐다\"", "날마다"), ("켜 둔 현관 불", "밤마다"), ("잔소리", "서비스"), ("받은 돈", "0원")], tot="전화 한 통", pen="오늘 안에 꼭 결제하기", mus="C"),
 "R2_friend": dict(h=("10년 친구가", "정산하자고 한다"), bg="18936008", tint=(1.05, .92, .82), shop="10년 친구 상담소", sub="새벽 2시에도 전화 받음", t="친구가 보낸 영수증", rows=[("연애 상담", "312건"), ("아까 한 얘기 또", "298건"), ("\"이번엔 달라\"", "41회"), ("새벽 통화", "87시간"), ("안 돌아온 우산", "6개"), ("우정 할인", "전액")], tot="고기 2인분", pen="이번엔 네가 사", mus="A"),
 "R3_monday": dict(h=("월요일이", "청구서를 보냈다"), bg="27230467", tint=(.86, 1.0, .96), shop="월요일 주식회사", sub="9시 정각, 예외 없음", t="월요일이 보낸 영수증", rows=[("\"네, 알겠습니다\"", "38회"), ("10분짜리 회의", "100분"), ("\"잠깐 시간 돼요?\"", "5건"), ("참은 말", "17마디"), ("커피", "4잔"), ("퇴근 직전 \"이것만\"", "3건")], tot="금요일까지 4일", pen="그래도 오늘 잘 버텼어요", mus="A"),
 "R4_dad": dict(h=("아빠 영수증은", "마지막 줄을 보세요"), bg="36378852", tint=(1.75, 1.62, 1.45), shop="아빠네 정비소", sub="전화하면 바로 출동", t="아빠가 보낸 영수증", rows=[("기름 채워 두기", "520번"), ("역까지 태워 주기", "312번"), ("\"밥은 먹었냐\"", "4015회"), ("말없이 고친 것", "집 전체"), ("\"아빠는 괜찮다\"", "늘"), ("고맙다는 말 들음", "2회")], tot="네 글자", pen="고마워요", mus="C"),
 "R5_seol": dict(h=("설날 큰집에서", "영수증이 나왔다"), bg="30915727", tint=(1.05, .9, .8), shop="큰집 명절 본부", sub="설 연휴 특별 근무", t="설날이 보낸 영수증", rows=[("전 부치기", "6시간"), ("상 차리기", "5번"), ("과일 깎기", "한 박스"), ("\"앉아 있어\"", "9회"), ("설거지", "4판"), ("본인이 앉은 시간", "11분")], tot="설거지 한 번", pen="이번 설거지는 제가 할게요", mus="C"),
}
def fit(d, s, p, sz, mw, st=3):
    while d.textlength(s, font=F(p, sz)) > mw and sz > 24: sz -= st if "Noto" not in p else 2
    return F(p, sz)
def paper(e):
    """위에서부터 줄마다 아래끝 위치를 함께 돌려준다"""
    im = Image.new("RGB", (PW, 2200), (250, 248, 241)); d = ImageDraw.Draw(im); y = 46; L = []
    d.text((PW // 2, y), e["shop"], font=fit(d, e["shop"], GB, 66, 800), fill=INK, anchor="mt"); y += 74; d.text((PW // 2, y), e["sub"], font=fit(d, e["sub"], G14, 46, 820), fill=(92, 88, 90), anchor="mt"); y += 70
    dash = lambda yy: [d.rectangle((40 + 26 * i, yy, 40 + 26 * i + 15, yy + 4), fill=INK) for i in range(32)]
    dash(y); y += 26; d.text((PW // 2, y), e["t"], font=fit(d, e["t"], GB, 118, 840), fill=INK, anchor="mt"); y += 122; dash(y); y += 30; L.append(y)
    for a, b in e["rows"]:
        fa, fb = fit(d, a, GB, 72, 520), F(GB, 72); d.text((44, y + 48), a, font=fa, fill=INK, anchor="lm"); d.text((PW - 44, y + 48), b, font=fb, fill=INK, anchor="rm"); x0, x1 = 44 + d.textlength(a, font=fa) + 18, PW - 44 - d.textlength(b, font=fb) - 18
        for x in np.arange(x0, x1 - 6, 22): d.rectangle((x, y + 60, x + 6, y + 66), fill=(168, 164, 160))
        y += 98; L.append(y)
    y += 8; dash(y); y += 30; d.text((44, y + 56), "합계", font=F(GB, 84), fill=INK, anchor="lm"); d.text((PW - 44, y + 56), e["tot"], font=fit(d, e["tot"], GB, 116, 590), fill=INK, anchor="rm"); y += 128; dash(y); dash(y + 10); y += 30; L.append(y)
    yp = y; y += 168; L.append(y); d.text((PW // 2, y + 6), "홍책사, 웃자고 적은 이야기예요", font=F(G14, 34), fill=(132, 128, 126), anchor="mt"); y += 88; L.append(y)
    im = im.crop((0, 0, PW, y)); a = np.asarray(im).astype(np.float32); rg = np.random.default_rng(5); ho = 1 + .012 * rg.standard_normal((a.shape[0], 1, 1)); ho = cv2.GaussianBlur(ho[:, :, 0].astype(np.float32), (1, 7), 0)[:, :, None]; a *= ho
    a += rg.normal(0, 1.6, a.shape); sh = 1 - .07 * np.abs(np.linspace(-1, 1, PW)) ** 3; a *= sh[None, :, None]; ink = np.asarray(im.convert("L")) < 110; fade = cv2.GaussianBlur(rg.random((a.shape[0], PW)).astype(np.float32), (0, 0), 3); a[ink] += ((fade[ink] - .5) * 260)[:, None].clip(0, 34)
    return np.clip(a, 0, 255).astype(np.uint8), L, yp
def penlayer(e, h, yp):
    im = Image.new("RGBA", (PW, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F(PEN, 150)
    while d.textlength(e["pen"], font=f) > 800: f = F(PEN, f.size - 4)
    d.text((PW // 2, yp + 74), e["pen"], font=f, fill=(206, 34, 30, 255), anchor="mm", stroke_width=2, stroke_fill=(206, 34, 30, 255)); im = im.rotate(1.6, center=(PW // 2, yp + 74), resample=Image.BICUBIC); b = im.getbbox(); return np.asarray(im).astype(np.float32), b
def times(e):
    """줄마다 (찍기 시작, 찍는 시간). 첫 화면에 제목까지 이미 나와 있다"""
    T = []; t = .35
    for a, b in e["rows"]: n = len((a + b).replace(" ", "")); T.append((t, .30)); t += .30 + max(.62, n * .07 + .10)
    t += .55; T.append((t, .75)); t += 1.75; T.append((t, .30)); t += .35; pen0 = t; t += .95; end = t + 2.0; return T, pen0, .95, end
class Scene:
    def __init__(s, k):
        s.e = e = R[k]; s.p, s.L, s.yp = paper(e); s.T, s.pen0, s.pend, s.end = times(e); s.pen, s.pb = penlayer(e, s.p.shape[0], s.yp); b = cv2.cvtColor(cv2.imread(str(H / f"bg/{e['bg']}.jpg")), cv2.COLOR_BGR2RGB); q = max((W + 60) / b.shape[1], (HH + 100) / b.shape[0]); b = cv2.resize(b, None, fx=q, fy=q); b = cv2.GaussianBlur(b, (0, 0), 7).astype(np.float32) * .62 * np.array(e["tint"], np.float32)
        yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]]; v = 1 - .45 * (((xx / b.shape[1] - .5) ** 2 + (yy / b.shape[0] - .5) ** 2) * 2); s.b = np.clip(b * v[:, :, None], 0, 255).astype(np.uint8); s.pr = s.printer(); s.x0 = (W - PW) // 2; s.hk = s.hook()
    def printer(s):
        im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((24, SLOT - 26, W - 24, HH + 60), radius=46, fill=(44, 46, 52, 255)); d.rounded_rectangle((24, SLOT - 26, W - 24, SLOT + 40), radius=34, fill=(70, 73, 80, 255)); d.rounded_rectangle((70, SLOT - 4, W - 70, SLOT + 14), radius=9, fill=(12, 12, 14, 255)); d.ellipse((W - 128, SLOT + 74, W - 104, SLOT + 98), fill=(90, 220, 130, 255)); d.rounded_rectangle((84, SLOT + 72, 300, SLOT + 104), radius=16, fill=(58, 60, 67, 255)); return np.asarray(im).astype(np.float32)
    def hook(s):
        im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, h in enumerate(s.e["h"]): f = fit(d, h, NB.replace("Bold", "Black"), 140, 980); d.text((W // 2, 470 + 170 * i), h, font=f, fill=(255, 255, 255, 255) if i == 0 else (255, 214, 96, 255), stroke_width=10, stroke_fill=(12, 10, 8, 255), anchor="mm")
        return np.asarray(im).astype(np.float32)
    def height(s, t):
        h = s.L[0]
        for (a, d), y0, y1 in zip(s.T, s.L[:-1], s.L[1:]):
            if t >= a + d: h = y1
            elif t >= a: u = (t - a) / d; st = 9 if d > .5 else 5; h = y0 + (y1 - y0) * (np.floor(u * st) + np.clip((u * st % 1) * 1.8, 0, 1)) / st; break
            else: break
        return s.L[-1] if t >= s.T[-1][0] + s.T[-1][1] + .02 else h
    def frame(s, t):
        z = 1 + .035 * t / s.end; M = np.float32([[z, 0, W / 2 - z * s.b.shape[1] / 2], [0, z, HH / 2 - z * s.b.shape[0] / 2]]); fr = cv2.warpAffine(s.b, M, (W, HH)).astype(np.float32); h = int(round(s.height(t))); p = s.p[:h].astype(np.float32).copy()
        if t >= s.pen0:
            u = min(1, (t - s.pen0) / s.pend); x = int(s.pb[0] + (s.pb[2] - s.pb[0] + 30) * u); l = s.pen[:h]; a = l[:, :, 3:] / 255.0; a = a.copy(); a[:, x:] = 0; p = p * (1 - a) + l[:, :, :3] * a
        u = float(np.clip((2.9 - t) / .35, 0, 1))
        if u > 0: a = s.hk[:, :, 3:] / 255 * u; fr = fr * (1 - a) + s.hk[:, :, :3] * a
        top = SLOT + 6 - h; ys = max(0, top); cut = ys - top; vis = p[cut:]; x0 = s.x0; sh = np.zeros((HH, W), np.float32); cv2.rectangle(sh, (x0 + 10, ys + 14), (x0 + PW + 16, SLOT), 1.0, -1); sh = cv2.GaussianBlur(sh, (0, 0), 20); fr *= (1 - .55 * sh)[:, :, None]
        # 윗단 톱니
        n = vis.shape[0]; m = np.ones((n, PW), np.float32)
        if cut == 0:
            zz = (np.abs((np.arange(PW) % 30) - 15) / 15 * 14); m[:16][np.arange(16)[:, None] < zz[None, :]] = 0
        g = 1 - .22 * np.clip((np.arange(n) - (n - 90)) / 90, 0, 1) ** 2; vis = vis * g[:, None, None]; fr[ys:ys + n, x0:x0 + PW] = fr[ys:ys + n, x0:x0 + PW] * (1 - m[:, :, None]) + vis * m[:, :, None]
        a = s.pr[:, :, 3:] / 255; fr = fr * (1 - a) + s.pr[:, :, :3] * a; return np.clip(fr, 0, 255).astype(np.uint8)
def sound(k, s):
    from scipy.signal import butter, sosfilt
    import pyloudnorm as pl; sr = 48000; n = int(s.end * sr); x = np.zeros(n); rg = np.random.default_rng(11)
    def add(t, y, g=1.0): i = int(t * sr); y = y[: n - i]; x[i:i + len(y)] += y * g
    def motor(d, st):
        m = int(d * sr); t = np.arange(m) / sr; nz = sosfilt(butter(3, [900, 5200], "bandpass", fs=sr, output="sos"), rg.standard_normal(m)); am = .35 + .65 * (np.sin(2 * np.pi * 62 * t) > 0); env = .55 + .45 * (np.sin(np.pi * ((t * st / d) % 1)) ** .5); hum = .25 * np.sin(2 * np.pi * 248 * t) + .15 * np.sin(2 * np.pi * 496 * t); e = np.minimum(1, t / .008) * np.minimum(1, (d - t) / .02); return (nz * am * env * .9 + hum * .5) * e
    for (a, d) in s.T: add(a, motor(d, 9 if d > .5 else 5), .15 if d < .5 else .18)
    def tick(f=2400, dec=60): t = np.arange(int(.08 * sr)) / sr; return (np.sin(2 * np.pi * f * t) * .4 + rg.standard_normal(len(t)) * .6) * np.exp(-t * dec)
    for (a, d) in s.T[:-2]: add(a + d, tick(), .07)
    t = np.arange(int(1.6 * sr)) / sr; bell = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) * g for f, q, g in ((1318.5, 3.2, .5), (2637, 5, .22), (3951, 7, .1), (1975.5, 4, .2))); a, d = s.T[-2]; add(a + d + .02, bell * np.minimum(1, t / .002), .26)
    pn = sosfilt(butter(2, [1800, 7000], "bandpass", fs=sr, output="sos"), rg.standard_normal(int(s.pend * sr))); tt = np.arange(len(pn)) / sr; add(s.pen0, pn * (.25 + .75 * np.abs(np.sin(2 * np.pi * 5.3 * tt + np.sin(7 * tt)))) * np.minimum(1, tt / .03) * np.minimum(1, (s.pend - tt) / .05), .07)
    m, r = sf.read(H.parent / f"tmp/loop_{s.e['mus']}.wav"); assert r == sr; m = np.tile(m, (4, 1))[:n]; a, d = s.T[-2]; g = np.interp(np.arange(n) / sr, [0, .6, a - .55, a - .42, a + d, a + d + .3, s.end - .8, s.end], [.25, .30, .30, .0, .0, .55, .55, .0]); y = m * g[:, None] + x[:, None]
    y = y * 10 ** ((-14.5 - pl.Meter(sr).integrated_loudness(y)) / 20) * .86; c = 10 ** (-1.5 / 20); y = np.tanh(y / c * .9) / np.tanh(.9) * c if np.abs(y).max() > c else y; o = H / f"tmp/{k}.wav"; sf.write(o, y, sr, subtype="PCM_24"); return o
if __name__ == "__main__":
    ids = sys.argv[2:] or list(R)
    if sys.argv[1] == "still":
        o = []
        for k in ids:
            s = Scene(k); print(k, round(s.end, 2), s.p.shape)
            for t in (0.0, s.T[3][0] + .5, s.end - .1): o.append(Image.fromarray(s.frame(t)).resize((432, 768), Image.LANCZOS))
        c = min(6, len(o)); im = Image.new("RGB", (c * 440, (len(o) + c - 1) // c * 776), "white"); [im.paste(x, (i % c * 440, i // c * 776)) for i, x in enumerate(o)]; im.save("/home/claude/wk2/v/rc.png"); sys.exit()
    for k in ids:
        s = Scene(k); a = sound(k, s); out = H / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for f in range(int(s.end * FPS)): p.stdin.write(s.frame(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print("OK", k, round(s.end, 2), flush=True)
