"""점심에 꺼낼 세 가지: 대표 목소리가 세 소식을 읽는 23~28초 릴스. 세 제목이 처음부터 다 보이고 읽는 칸만 펼쳐진다. 끝에는 점심에 그대로 쓸 한마디가 나온다.
사용: python3 three.py check 파일.json   글자, 기호, 길이 검사
      python3 three.py voice 파일.json   목소리 만들기(5분쯤. 숫자는 say에 한글로 적는다)
      python3 three.py still 파일.json   주요 화면을 out.jpg 한 장으로
      python3 three.py build 파일.json   pub/번호.mp4, pub/번호.jpg
자료 형식은 data/t270104.json을 본다."""
import sys, json, pathlib, subprocess, re, unicodedata, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw
from lunch import F, tw, fit, COLOR, INK, SUB, BAD, WORDS, ease, W, HH, FPS
H = pathlib.Path(__file__).resolve().parent; Y0, CL, EX = 280, 126, 984; FY, FH, CY = 338, 408, 768; SRCC = (70, 68, 74); L, R = 64, 1016; GAP, LEAD, TAIL = .34, .24, 1.7; SR = 48000; TEMPO = 1.17  # 읽는 빠르기를 조금 올린다(높이는 그대로)
def check(e):
    o = []; parts = e["items"] + [e["end"]]; txt = [x for p in parts for x in p["say"] + [y for c in p["cap"] for y in c] + p.get("head", []) + [p.get("src", "")] + [y for v in p.get("vs", []) for y in v]] + e["end"]["quote"] + [e.get(k, "") for k in ("ig", "fb", "fbc", "threads", "fbtitle", "alt")] + [e.get("yt", {}).get(k, "") for k in ("title", "text", "q")]; a = "\n".join(txt)
    b = sorted({c for c in a if c in BAD or unicodedata.category(c) == "So"}); o += [f"기호 {b}"] if b else []; w = [x for x in WORDS if x in a]; o += [f"표현 {w}"] if w else []
    if len(e["items"]) != 3: o.append("소식은 세 개")
    for p in parts:
        if len(p["say"]) != len(p["cap"]): o.append("say와 cap의 문장 수가 다르다")
        if re.search(r"[0-9%]", "".join(p["say"])): o.append(f"say에는 숫자를 한글로: {p['say']}")
        for c in p["cap"]:
            if len(c) > 2: o.append(f"자막은 두 줄까지: {c}")
            for l in c:
                if tw(l, F("B", 56)) > R - L: o.append(f"자막이 길다: {l}")
    for p in e["items"]:
        if p["corner"] not in COLOR: o.append("코너 이름")
        if ("vs" in p) == ("photo" in p): o.append("소식마다 vs나 photo 가운데 하나")
        if fit(" ".join(p["head"]), "B", 54, R - L - 78) < 44: o.append(f"제목을 한 줄로 이으면 길다: {p['head']}")
        for t in p["head"]:
            if fit(t, "K", 128, R - L) < 100: o.append(f"제목이 길다: {t}")
    if len({p["corner"] for p in e["items"]}) < 3: o.append("세 소식의 코너(색)가 겹친다")
    if not any("vs" in p for p in e["items"]): o.append("두 칸 비교(vs)가 적어도 하나")
    n = sum(len(re.sub(r"[^가-힣a-zA-Z]", "", x)) for p in parts for x in p["say"]); sec = n / 6.3 + 2.6
    if sec > 29: o.append(f"읽으면 {sec:.0f}초. 28초 안으로 줄인다")
    if len(e.get("sources", [])) < 4: o.append("출처 주소는 소식마다 두 곳, 겹쳐도 네 곳 이상")
    return o
def vdir(e): return H / "voice" / "take" / e["id"]
def timing(e):
    """소식마다 시작 시각과 문장이 바뀌는 시각"""
    T = json.loads((vdir(e) / "timing.json").read_text()); t = LEAD; P = []
    for i in range(4): q = T[str(i + 1)]; P.append((t, [t] + [t + c / TEMPO for c in q["cut"]], t + q["len"] / TEMPO)); t += q["len"] / TEMPO + GAP
    return P, t - GAP + TAIL
class S:
    """검은 바탕 목록에서 읽는 칸만 색으로 펼쳐진다. 펼친 칸: 제목 두 줄, 그림(vs는 두 칸 비교, photo는 사진), 자막, 출처 한 줄"""
    def __init__(s, e):
        s.e = e; s.P, s.T = timing(e); s.N = int(s.T * FPS); s.c = [np.array(COLOR[p["corner"]], np.float32) for p in e["items"]] + [np.array((250, 248, 244), np.float32)]; s.col = []; s.exp = []; s.cap = []; s.fig = []; s.mk = []
        for i, p in enumerate(e["items"]):
            im = Image.new("RGB", (W, CL), INK); d = ImageDraw.Draw(im); one = " ".join(p["head"]); d.line([(L, CL - 1), (R, CL - 1)], fill=(70, 69, 74), width=2); d.text((L, CL // 2), str(i + 1), font=F("K", 64), fill=COLOR[p["corner"]], anchor="lm"); d.text((L + 78, CL // 2), one, font=F("B", fit(one, "B", 54, R - L - 78)), fill="white", anchor="lm"); s.col.append(np.asarray(im).astype(np.float32))
            z = min(fit(t, "K", 128, R - L) for t in p["head"]); im = Image.new("RGBA", (W, EX), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ys = [108, 108 + int(z * 1.15)]
            for t, y in zip(p["head"], ys): d.text((L - 4, y), t, font=F("K", z), fill=INK + (255,), anchor="lm")
            d.text((L, EX - 38), "자료 " + p["src"], font=F("S", fit("자료 " + p["src"], "S", 32, R - L, 24)), fill=SRCC + (255,), anchor="lm")
            q = np.asarray(im).astype(np.float32); al = q[..., 3:] / 255; s.exp.append((q[..., :3] * al, 1 - al)); m = p.get("mark"); k = None
            for t, y in zip(p["head"], ys):
                if m and m in t: x0 = L - 4 + tw(t[:t.index(m)], F("K", z)); k = (int(x0) - 6, int(x0 + tw(m, F("K", z))) + 6, int(y + z * .1), int(y + z * .5))
            s.mk.append(k); s.cap.append([s.text(c, INK) for c in p["cap"]]); s.fig.append(s.vs(p["vs"]) if "vs" in p else s.photo(p["photo"]))
        im = Image.new("RGB", (W, Y0), INK); d = ImageDraw.Draw(im); d.text((L, 230), "점심에 꺼낼 세 가지", font=F("K", 50), fill="white", anchor="lm"); d.text((R, 231), e["day"], font=F("B", 42), fill="white", anchor="rm"); s.top = np.asarray(im).astype(np.float32)
        q = e["end"]["quote"]; z = min(fit(t, "K", 138, R - L) for t in q); s.END = Y0 + EX + CL * 2 - (Y0 + CL * 3) - 36; im = Image.new("RGB", (W, EX), (250, 248, 244)); d = ImageDraw.Draw(im); d.text((L, 96), e["end"]["cap"][0][0], font=F("B", 56), fill=(96, 94, 100), anchor="lm"); y = 196 + z // 2; d.line([(L, s.END - 190), (R, s.END - 190)], fill=(206, 203, 198), width=2); d.text((L, s.END - 132), "이것만 봐도 안 뒤처집니다", font=F("K", 54), fill=INK, anchor="lm"); d.text((L, s.END - 66), "월, 수, 금 아침 7시 40분", font=F("B", 42), fill=(96, 94, 100), anchor="lm"); s.end0 = np.asarray(im).astype(np.float32)
        for t in q: d.text((L - 4, y), t, font=F("K", z), fill=INK, anchor="lm"); y += int(z * 1.2)
        s.end1 = np.asarray(im).astype(np.float32)
    def vs(s, v):
        """두 칸 비교. v = [[윗글, 큰 글], [윗글, 큰 글]]. 왼쪽은 검은 칸, 오른쪽은 흰 칸"""
        w = (R - L - 16) // 2; o = []; z = min(fit(x[1], "K", 236, w - 64) for x in v); y = min(fit(x[0], "B", 54, w - 64) for x in v)
        for j, x in enumerate(v):
            im = Image.new("RGB", (w, FH), INK if j == 0 else (255, 255, 255)); d = ImageDraw.Draw(im); c = (255, 255, 255) if j == 0 else INK; d.text((32, 66), x[0], font=F("B", y), fill=c, anchor="lm"); d.text((28, FH - 44), x[1], font=F("K", z), fill=c, anchor="ls"); o.append(np.asarray(im).astype(np.float32))
        return ("vs", o, w)
    def photo(s, p):
        q = cv2.cvtColor(cv2.imread(str(H / "ph" / f"{p['id']}.jpg")), cv2.COLOR_BGR2RGB); r = max(W * 1.1 / q.shape[1], FH * 1.1 / q.shape[0]) * p.get("zoom", 1); return ("photo", cv2.resize(q, None, fx=r, fy=r, interpolation=cv2.INTER_AREA if r < 1 else cv2.INTER_CUBIC), p)
    @staticmethod
    def text(c, col):
        im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 42 if len(c) == 1 else 41
        for l in c: d.text((L, y), l, font=F("B", 56), fill=col + (255,), anchor="lm"); y += 70
        a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, 1 - al
    def open(s, i, t):
        """i번째 칸이 펼쳐진 정도 0~1"""
        a = s.P[i][0] - .34 if i else -9; b = s.P[i + 1][0] - .34 if i < 3 else 1e9; g = lambda u: float(1 - (1 - np.clip(u, 0, 1)) ** 3); return g((t - a) / .42) - g((t - b) / .42)
    def frame(s, t):
        f = np.empty((HH, W, 3), np.float32); f[:] = np.array(INK, np.float32); f[:Y0] = s.top; y = Y0
        for i in range(3):
            u = s.open(i, t); h = int(round(CL + (EX - CL) * u)); b = np.empty((EX, W, 3), np.float32); b[:] = s.c[i]
            if u > .01:
                st, cu, en = s.P[i]; k, A, B = s.fig[i]
                if k == "photo":
                    z = 1 + .05 * np.clip((t - st + .3) / (en - st + .6), 0, 1); cw, ch = W / z, FH / z; x = np.clip(A.shape[1] * B.get("cx", .5) - cw / 2, 0, A.shape[1] - cw); yy = np.clip(A.shape[0] * B.get("cy", .5) - ch / 2, 0, A.shape[0] - ch); b[FY:FY + FH] = cv2.warpAffine(A, np.float32([[z, 0, -x * z], [0, z, -yy * z]]), (W, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                else:
                    on = [1.0, 1.0] if i == 0 else [float(ease((t - st - .04) / .26)), float(ease((t - st - .34) / .26))]
                    for j in (0, 1):
                        if on[j] > 0: x0 = L + j * (B + 16); dy = int(26 * (1 - on[j])); z = b[FY + dy:FY + dy + FH, x0:x0 + B]; z[:] = z * (1 - on[j]) + A[j] * on[j]
                        if i == 0 and len(cu) > 1 and s.e["items"][0].get("follow"):  # 첫 문장이 왼쪽, 오른쪽 차례로 말할 때만 말하는 쪽 칸만 또렷하게 두어 눈이 소리를 따라가게 한다
                            m0 = st + (cu[1] - st) * .52; w = float(ease((t - st - .55) / .2)) * (1 - float(ease((t - cu[1] + .1) / .2))); w *= (1 - float(ease((t - m0) / .18))) if j else float(ease((t - m0) / .18)); z = b[FY:FY + FH, L + j * (B + 16):L + j * (B + 16) + B]; z[:] = z * (1 - .72 * w) + s.c[i] * .72 * w
                if s.mk[i] and u > .5: x0, x1, a0, a1 = s.mk[i]; k = float(ease((t - st - .1) / .5)) if i else float(ease((t + .3) / .5)); b[a0:a1, x0:x0 + int((x1 - x0) * k)] = 255
                q, m = s.exp[i]; a = float(np.clip((u - .3) / .3, 0, 1)); b = b * (1 - a * (1 - m)) + q * a; j = max(0, sum(t >= c - .05 for c in cu) - 1); a = float(np.clip((t - cu[j] + .05) / .12, 0, 1)) if j or i else 1.0; q, m = s.cap[i][j]; b[CY:CY + 150] = b[CY:CY + 150] * (1 - a * (1 - m)) + q * a
            if u < .99: a = float(np.clip(1 - u * 4, 0, 1)); dim = .62 if t > s.P[i][2] and t < s.P[3][0] - .34 else 1; b[:CL] = b[:CL] * (1 - a) + (s.col[i] * dim + np.array(INK, np.float32) * (1 - dim)) * a
            f[y:y + h] = b[:h]; y += h
        u = s.open(3, t)
        if u > .01: h = int(s.END * u); c = s.P[3][1]; k = float(np.clip((t - c[1] + .05) / .15, 0, 1)) if len(c) > 1 else 1; f[y + 36:y + 36 + h] = (s.end0 * (1 - k) + s.end1 * k)[:h]
        return np.clip(f, 0, 255).astype(np.uint8)
def chain(x, sr, clear=.55):
    """말소리 다듬기: 낮은 울림을 덜고, 또렷한 데를 조금 올리고, 큰 소리와 작은 소리의 차이를 줄이고, 작은 방의 울림을 아주 조금 섞는다"""
    from scipy.signal import butter, sosfiltfilt, resample_poly, iirpeak, lfilter, fftconvolve
    from math import gcd
    g = gcd(SR, sr); x = resample_poly(x, SR // g, sr // g); x = sosfiltfilt(butter(2, 78, "hp", fs=SR, output="sos"), x); b, a = iirpeak(3200, 1.1, fs=SR); x = x + .28 * lfilter(b, a, x); b, a = iirpeak(260, 1.0, fs=SR); x = x - .14 * lfilter(b, a, x)
    w = int(.02 * SR); env = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same") + 1e-9); ref = np.sqrt((x[env > .01] ** 2).mean()) if (env > .01).any() else .1; gain = np.clip((env / ref) ** -.32, .55, 1.5); gain = np.convolve(gain, np.ones(w) / w, "same"); x = x * gain
    r = np.random.default_rng(4); ir = r.standard_normal(int(.22 * SR)) * np.exp(-np.arange(int(.22 * SR)) / SR * 26); ir = sosfiltfilt(butter(2, [300, 6500], "bp", fs=SR, output="sos"), ir); ir /= np.sqrt((ir ** 2).sum()); y = x + .09 * fftconvolve(x, ir)[:len(x)]
    if not clear: return y
    # 맑게: 웅웅대는 340Hz 언저리를 덜고 5.2kHz 위를 살린다. 치찰음이 튀는 순간만 눌러 준다
    b, a = iirpeak(340, .9, fs=SR); z = y - .30 * lfilter(b, a, y); hi = sosfiltfilt(butter(2, 5200, "hp", fs=SR, output="sos"), z); w = int(.006 * SR); e = np.sqrt(np.convolve(hi ** 2, np.ones(w) / w, "same") + 1e-10); g = np.convolve(np.minimum(1, (np.percentile(e, 96) / e) ** .6), np.ones(w) / w, "same"); return y * (1 - clear) + (z + .95 * hi * g) * clear
def tempo(f, k=TEMPO):
    g = pathlib.Path(f).with_name("tempo.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", f"atempo={k}", str(g)], check=True); return sf.read(g)
def audio(e, out):
    import pyloudnorm as pl
    P, T = timing(e); m = np.zeros(int(T * SR) + 1); v = np.zeros_like(m)
    for i in range(4): x, sr = tempo(vdir(e) / f"{i + 1}.wav"); x = chain(x, sr); a = int(P[i][0] * SR); k = min(len(x), len(v) - a); v[a:a + k] += x[:k]
    v *= 10 ** ((-16.5 - pl.Meter(SR).integrated_loudness(v)) / 20)
    for n, t, g in [("cue_a", P[1][0] - GAP + .02, .26), ("cue_b", P[2][0] - GAP + .02, .26), ("cue_a", P[3][0] - GAP + .02, .26), ("cue_end", P[3][2] + .02, .3)] + [q for i, p in enumerate(e["items"]) if "vs" in p for q in ((("cue_a", .02, .2), ("cue_b", P[0][0] + (P[0][1][1] - P[0][0]) * .52, .2)) if i == 0 else (("cue_b", P[i][0] + .34, .22),))]: x, _ = sf.read(H / "voice" / f"{n}.flac"); a = int(t * SR); k = min(len(x), len(m) - a); m[a:a + k] += x[:k] * g
    x = v + m; x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); x = np.tanh(x / .86) * .86; sf.write(out, np.stack([x, x], 1), SR, subtype="PCM_24"); X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); print("소리", round(T, 1), "초, 음량", round(pl.Meter(SR).integrated_loudness(x), 1), "최고", round(20 * np.log10(np.abs(x).max()), 1), "dB, 120Hz 아래", round(X[f < 120].sum() / X.sum() * 100, 1), "%")
if __name__ == "__main__":
    es = [json.loads(pathlib.Path(p).read_text()) for p in sys.argv[2:]]; bad = 0
    for e in es: c = check(e); bad += len(c); print(e["id"], "통과" if not c else c)
    if sys.argv[1] == "voice":
        for e in es: o = vdir(e); o.mkdir(parents=True, exist_ok=True); p = o / "say.json"; p.write_text(json.dumps([dict(id=str(i + 1), say=q["say"]) for i, q in enumerate(e["items"] + [e["end"]])], ensure_ascii=False)); subprocess.run([sys.executable, str(H / "voice.py"), str(p), str(o)] + [x for x in ("m", "n", "f") if x == e.get("who")], check=True)
    if sys.argv[1] == "still":
        o = Image.new("RGB", (6 * 370, len(es) * 652), "white")
        for r, e in enumerate(es):
            s = S(e); print(e["id"], "길이", round(s.T, 1)); ts = [.05, s.P[0][1][-1] + .6, s.P[1][0] - .2, s.P[1][1][-1] + .6, s.P[2][1][-1] + .6, s.P[3][1][-1] + .8]
            for j, t in enumerate(ts): o.paste(Image.fromarray(s.frame(t)).resize((364, 647), Image.LANCZOS), (j * 370, r * 652))
        o.save(H / "out.jpg", quality=92)
    if sys.argv[1] == "build":
        if bad: sys.exit("검사를 통과하지 못해 만들지 않음")
        for e in es:
            s = S(e); a = vdir(e) / "mix.wav"; audio(e, a); out = H / "pub" / f"{e['id']}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(round(s.N / FPS, 3)), "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
            for f in range(s.N): p.stdin.write(s.frame(f / FPS).tobytes())
            p.stdin.close(); p.wait(); Image.fromarray(s.frame(.6)).save(H / "pub" / f"{e['id']}.jpg", quality=92); print("만듦", out.name, out.stat().st_size // 1024, "KB")
    sys.exit(1 if bad else 0)
