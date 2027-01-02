"""AI와 유행 소식을 실제 촬영 영상 위에 읽어 주는 릴스. 꼴은 둘이다. kind "셋"은 소식 세 가지를 18~28초에, kind "하나"는 한 가지 이야기를 네댓 대목으로 나눠 28~55초에 읽는다.
공식 발표 화면 캡처(제목 한 줄), 순위 줄, 길이가 수에 비례하는 막대를 쓴다.
사용: python3 news.py check|voice|still|build 파일.json [n|f|o|m]     n 기자 목소리(기본), f 차분한 여자 목소리(돈 소식), o 앞에 쓰던 낮은 목소리, m 대표 목소리를 본뜬 것
자료 형식은 data/n270102.json을 본다. 배경은 bg/번호.mp4(Pexels, 1188x2112, 소리 없음), 캡처는 cap/이름.png(공식 발표 화면에서 제목만 자른 것).
읽어야 하는 글자는 세로 11~76% 안에 둔다(페이스북은 78% 아래를 제목과 소개글이 덮는다).
남의 뉴스 화면과 유튜브 영상은 쓰지 않는다. 순위와 숫자는 출처를 밝히고 우리 표로 다시 그린다."""
import sys, json, pathlib, subprocess, re, unicodedata, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw
from lunch import F, tw, fit, BAD, WORDS, ease, W, HH, FPS
from three import chain, SR
H = pathlib.Path(__file__).resolve().parent; L, R = 64, 984; GAP, LEAD, TAIL = .15, .10, 1.1; TEMPO = dict(n=1.2, o=1.24, m=1.2, f=1.12); RED, YEL, WH, GR = (212, 30, 38), (255, 214, 51), (255, 255, 255), (206, 208, 214); PY = 690; PAP, INK, RULE = (247, 245, 239), (26, 22, 42), (208, 202, 216)  # 돈 소식은 통장 꼴 종이에 검은 글자
COL = {"돈": (98, 62, 190), "AI": (212, 30, 38), "유행": (206, 32, 104), "제도": (24, 92, 196), "사업": (10, 124, 82)}  # 왼쪽 위 표와 강조 줄의 색. 자료의 corner로 고른다
def check(e):
    o = []; P = e["items"] + [e["end"]]; t = []
    def walk(x): [walk(y) for y in (x.values() if isinstance(x, dict) else x)] if isinstance(x, (dict, list)) else t.append(str(x))
    walk({k: v for k, v in e.items() if k != "sources"}); a = "\n".join(t); b = sorted({c for c in a if c in BAD or unicodedata.category(c) == "So"}); o += [f"기호 {b}"] if b else []; w = [x for x in WORDS if x in a]; o += [f"표현 {w}"] if w else []
    for p in P:
        if len(p["say"]) != len(p["cap"]): o.append("say와 cap의 문장 수가 다르다")
        if re.search(r"[0-9%]", "".join(p["say"])): o.append(f"say의 숫자는 한글로: {p['say']}")
        o += [f"자막이 길다: {l}" for c in p["cap"] for l in c if tw(l, F("B", 54)) > R - L - 48 or len(c) > 2]; o += [f"제목이 길다: {l}" for l in p["head"] if fit(l, "K", 132, R - L) < 100]
    for p in e["items"]:
        if not p.get("src"): o.append("소식마다 출처")
    if e.get("corner", "AI") not in COL: o.append("corner는 AI, 유행, 제도, 사업, 돈 가운데 하나")
    if "팔로우" not in e["end"]["say"][-1] or "구독" not in e["end"]["say"][-1]: o.append("마지막 문장에 구독, 팔로우 안내 멘트가 없다")
    if len(e.get("sources", [])) < 4: o.append("출처 주소 네 곳 이상")
    if e.get("kind", "셋") not in ("셋", "하나") or len(e["items"]) not in ((3,) if e.get("kind", "셋") == "셋" else (4, 5)): o.append("kind 셋은 items 세 개, 하나는 네댓 개")
    return o
def vdir(e, who): return H / "voice" / "take" / f"{e['id']}_{who}"
def timing(e, who):
    T = json.loads((vdir(e, who) / "timing.json").read_text()); k = TEMPO[who]; t = LEAD; P = []
    for i in range(len(e["items"]) + 1): q = T[str(i + 1)]; P.append((t, [t] + [t + c / k for c in q["cut"]], t + q["len"] / k)); t += q["len"] / k + GAP
    return P, t - GAP + TAIL
def tight(d, mx=.27, to=.22):
    """문장 안팎의 긴 쉼을 줄여 뉴스처럼 이어 읽게 한다. 문장이 바뀌는 시각도 함께 옮긴다. 여러 번 돌려도 같다"""
    T = json.loads((d / "timing.json").read_text())
    for k, q in T.items():
        x, sr = sf.read(d / f"{k}.wav"); w = int(.02 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) < .012; cuts = []; i = 0
        while i < len(e):
            if e[i]:
                j = i
                while j < len(e) and e[j]: j += 1
                if (j - i) / sr > mx and i > 0 and j < len(e): c = (i + j) // 2; h = int(((j - i) - to * sr) / 2); cuts.append((c - h, c + h))
                i = j
            else: i += 1
        n = int(.008 * sr)
        for a, b in cuts[::-1]: y = x[:a].copy(); z = x[b:].copy(); y[-n:] *= np.linspace(1, 0, n); z[:n] *= np.linspace(0, 1, n); x = np.concatenate([y, z]); q["cut"] = [round(c - (b - a) / sr, 2) if c * sr >= b else round(min(c, a / sr), 2) for c in q["cut"]]
        sf.write(d / f"{k}.wav", x, sr); q["len"] = len(x) / sr
    (d / "timing.json").write_text(json.dumps(T, ensure_ascii=False, indent=1))
def layer(h=HH): im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def pre(im): a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, al
class S:
    def __init__(s, e, who):
        global RED; RED = COL[e.get("corner", "AI")]; s.e = e; s.pp = e.get("corner") == "돈"; s.P, s.T = timing(e, who); s.N = int(s.T * FPS); s.I = e["items"] + [e["end"]]; s.vc = {}; s.head = []; s.cap = []; s.pan = []
        y = np.arange(HH, dtype=np.float32)[:, None, None]; s.g = (.60 - .22 * np.clip((720 - y) / 720, 0, 1) - .26 * np.clip((y - 1150) / 500, 0, 1)); s.tint = np.array((.92, .97, 1.06), np.float32)
        im, d = layer(140); z = F("K", 46); w = tw(e["tag"], z); d.rectangle((L, 18, L + w + 44, 90), fill=PAP if s.pp else RED); d.text((L + 22, 54), e["tag"], font=z, fill=(72, 44, 158) if s.pp else WH, anchor="lm"); d.text((L + w + 70, 55), e["day"], font=F("B", 42), fill=WH, anchor="lm"); s.top = pre(im)
        for i, p in enumerate(s.I):
            im, d = layer(330); z = min(fit(t, "K", 132, R - L) for t in p["head"]); yy = z // 2 + 8
            for t in p["head"]:
                m = p.get("mark", ""); x = L - 4
                for k, part in enumerate(t.split(m) if m and m in t else [t]):
                    if k: d.text((x, yy), m, font=F("K", z), fill=YEL, anchor="lm"); x += tw(m, F("K", z))
                    d.text((x, yy), part, font=F("K", z), fill=WH, anchor="lm"); x += tw(part, F("K", z))
                yy += int(z * 1.17)
            s.head.append(pre(im)); C = []
            for c in p["cap"]:
                im, d = layer(200); w = max(tw(l, F("B", 54)) for l in c); h = 70 * len(c) + 30; d.rectangle((L, 8, L + w + 48, 8 + h), fill=PAP + (246,) if s.pp else (10, 12, 18, 232)); d.rectangle((L, 8, L + 9, 8 + h), fill=RED)
                for k, l in enumerate(c): d.text((L + 30, 8 + 50 + 70 * k), l, font=F("B", 54), fill=INK if s.pp else WH, anchor="lm")
                C.append(pre(im))
            s.cap.append(C); im, d = layer(170)
            for k, x in enumerate(p.get("foot", [])): d.text((L, 38 + 84 * k), x, font=F("B", 58 if k == 0 else 46), fill=YEL if k == 0 else WH, anchor="lm")
            s.pan.append(([s.panel(q) for q in p.get("panel", [])], [pre(im)] if not p.get("src") else [s.line("자료 " + x) for x in p["src"]]))
    def line(s, t): im, d = layer(60); d.text((L, 30), t, font=F("S", fit(t, "S", 32, R - L, 24)), fill=GR, anchor="lm"); return pre(im)
    def panel(s, q):
        """한 문장 동안 보이는 그림. cap: 공식 화면 캡처, rows: 순위 줄, bars: 길이가 수에 비례하는 막대"""
        if "cap" in q:
            a = cv2.cvtColor(cv2.imread(str(H / "cap" / q["cap"])), cv2.COLOR_BGR2RGB); w = R - L; h = int(a.shape[0] * w / a.shape[1]); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); im, d = layer(h + 120); im.paste(Image.fromarray(a), (L, 0)); d.rectangle((L, 0, R - 1, h - 1), outline=(255, 255, 255), width=6); return [(0, pre(im))]
        if s.pp: return s.paper(q)
        o = []; n = len(q.get("rows") or q["bars"]); im, d = layer(70); d.text((L, 34), q["title"], font=F("B", 42), fill=GR, anchor="lm"); o.append((0, pre(im))); top = max((r[2] for r in q.get("bars", [])), default=1)
        for k, r in enumerate(q.get("rows") or q["bars"]):
            hot = r[-1] == "hot"; im, d = layer(118); d.rectangle((L, 0, R, 106), fill=(RED + (238,)) if hot else (14, 17, 25, 214))
            if "rows" in q: x0 = L + 96 if str(r[0]) else L + 28; d.text((L + 46, 53), str(r[0]), font=F("K", 62), fill=YEL if k == 0 else WH, anchor="mm"); d.text((x0, 53), r[1], font=F("B", 56), fill=WH, anchor="lm"); d.text((x0 + tw(r[1], F("B", 56)) + 20, 56), r[2], font=F("S", 38), fill=WH if hot else GR, anchor="lm"); d.text((R - 28, 53), r[3], font=F("K", 62), fill=YEL if k == 0 and str(r[0]) else WH, anchor="rm")
            else: o.append((74 + 118 * k, dict(f=s.bar(r, k, top)))); continue
            o.append((74 + 118 * k, pre(im)))
        return o
    def paper(s, q):
        """돈 소식의 표. 통장에 한 줄씩 찍히는 거래 내역처럼 만든다. 막대는 줄 안쪽에 옅게 깔린다"""
        g = q.get("rows") or q["bars"]; H1 = 116 if len(g) < 4 else 102; im, d = layer(78); d.rectangle((L, 0, R, 78), fill=PAP + (250,)); d.text((L + 28, 41), q["title"], font=F("B", fit(q["title"], "B", 40, R - L - 56)), fill=(112, 104, 128), anchor="lm"); o = [(12, pre(im))]; top = max((r[2] for r in q.get("bars", [])), default=1)
        for k, r in enumerate(g):
            last = k == len(g) - 1; mem = {}
            def f(u, r=r, k=k, last=last, mem=mem):
                u = round(u * 24) / 24
                if u in mem: return mem[u]
                im, d = layer(132); h = H1 + 12 * last; m = H1 // 2 + 1; d.rectangle((L, 0, R, h), fill=PAP + (250,)); d.line((L + 22, 1, R - 22, 1), fill=RULE, width=3); hot = (r[3] == "hot" if len(r) > 3 else k == 0) if "bars" in q else r[-1] == "hot"
                if "bars" in q: d.rectangle((L + 14, 14, L + 14 + max(6, int((R - L - 28) * r[2] / top * u)), H1 - 12), fill=(204, 188, 250) if hot else (224, 221, 228)); a, b, v = r[0], "", r[1] if u >= 1 else (f"{r[2] * u:.1f}" if "." in r[1] else f"{int(r[2] * u):,}") + re.sub(r"[0-9,.]", "", r[1])
                else: a, b, v = r[1], r[2], r[3]; d.rectangle((L + 14, 14, R - 14, H1 - 12), fill=(204, 188, 250)) if hot else None
                d.text((L + 30, m), a, font=F("B", 56), fill=INK, anchor="lm"); d.text((L + 30 + tw(a, F("B", 56)) + 20, m + 3), b, font=F("S", 38), fill=(112, 104, 128), anchor="lm"); d.text((R - 30, m), v, font=F("K", 62), fill=(72, 44, 158) if hot else INK, anchor="rm"); mem[u] = pre(im); return mem[u]
            o.append((90 + H1 * k, dict(f=f)))
        return o
    def bar(s, r, k, top):
        """막대가 자라면서 숫자가 따라 올라간다. 마지막 값은 자료에 적은 글자 그대로"""
        mem = {}
        def f(u):
            u = round(u * 24) / 24
            if u not in mem:
                im, d = layer(118); d.rectangle((L, 0, R, 106), fill=(14, 17, 25, 214)); d.rectangle((L, 0, L + max(4, int((R - L) * r[2] / top * u)), 106), fill=(RED if (r[3] == "hot" if len(r) > 3 else k == 0) else (70, 84, 112)) + (240,)); d.text((L + 28, 53), r[0], font=F("B", 56), fill=WH, anchor="lm"); d.text((R - 28, 53), r[1] if u >= 1 else (f"{r[2] * u:.1f}" if "." in r[1] else f"{int(r[2] * u):,}") + re.sub(r"[0-9,.]", "", r[1]), font=F("K", 60), fill=WH, anchor="rm"); mem[u] = pre(im)
            return mem[u]
        return f
    def bg(s, v, t, z):
        v, *o = v if isinstance(v, list) else [v, 1, .5, .5]
        """촬영 영상 한 칸. 앞에서부터 차례로 읽는다"""
        if v not in s.vc: s.vc[v] = [cv2.VideoCapture(str(H / "bg" / f"{v}.mp4")), -1, None, 0]
        c = s.vc[v]; k = int(t * FPS); n = int(c[0].get(7)) - 1; k = k % (2 * n); k = 2 * n - k if k > n else k
        if k < c[1] or k > c[1] + 40: c[0].set(1, k); c[1] = k - 1
        while c[1] < k: ok, f = c[0].read(); c[1] += 1; c[2] = f if ok else c[2]
        f = c[2]; z = z * o[0]; cw, ch = W * 1.1 / z, HH * 1.1 / z; x, y = np.clip(f.shape[1] * o[1] - cw / 2, 0, f.shape[1] - cw), np.clip(f.shape[0] * o[2] - ch / 2, 0, f.shape[0] - ch); m = np.float32([[W / cw, 0, -x * W / cw], [0, HH / ch, -y * HH / ch]]); return cv2.warpAffine(f, m, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., ::-1].astype(np.float32)
    @staticmethod
    def put(f, q, y, a=1.0, dx=0):
        c, al = q; h = c.shape[0]; y = int(round(y)); z = f[y:y + h]; c, al = c[:z.shape[0]], al[:z.shape[0]]
        if dx: c, al = np.roll(c, dx, 1), np.roll(al, dx, 1)
        z[:] = z * (1 - al * a) + c * a
    def cuts(s, i):
        """한 소식 안에서 배경이 바뀌는 시각"""
        st, _, en = s.P[i]; n = len(s.I[i]["bg"]); a = st - GAP * .6 if i else 0; b = s.P[i + 1][0] - GAP * .6 if i + 1 < len(s.P) else s.T; return [a + (b - a) * k / n for k in range(n)]
    def frame(s, t):
        i = max(0, sum(t >= p[0] - GAP * .6 for p in s.P) - 1); st, cu, en = s.P[i]; p = s.I[i]; j = max(0, sum(t >= c - .04 for c in cu) - 1); C = s.cuts(i); b = max(0, sum(t >= c for c in C) - 1); u = t - C[b]; z = 1.0 + .03 * u + .10 * (1 - float(ease(u / .22))) * (t > .3); f = s.bg(p["bg"][b], u + .3, z) * s.g * s.tint * p.get("lum", 1)
        if i and t - C[0] < .1: f += 150 * (1 - (t - C[0]) / .1)
        s.put(f, s.top, 236); w = R - L; f[330:336, L:R] = f[330:336, L:R] * .6 + 40; f[330:336, L:L + int(w * min(1, t / (s.P[-1][2])))] = YEL
        k = 1.0 if i == 0 else float(ease((t - C[0]) / .14)); s.put(f, s.head[i], 372, min(1, k * 1.5), int(-60 * (1 - k))); pn, sr = s.pan[i]
        if pn:
            g = min(j, len(pn) - 1); a0 = (st if g == 0 else cu[g]) - .06
            for m, (y, q) in enumerate(pn[g]):
                a = float(ease((t - a0 - .055 * m) / .15)) if (i or g) else 1.0
                if isinstance(q, dict): q = q["f"](float(ease((t - a0 - .055 * m) / .5)) if (i or g) else 1.0)
                if a > 0: s.put(f, q, PY + y, a, 0 if s.pp else int(70 * (1 - a)))
        a = 1.0 if (i == 0 and j == 0) else float(np.clip((t - cu[j] + .04) / .07, 0, 1)); s.put(f, s.cap[i][j], 1280, a); s.put(f, sr[min(j, len(sr) - 1)], 1224 if p.get("src") else 730); return np.clip(f, 0, 255).astype(np.uint8)
def audio(e, who, out):
    import pyloudnorm as pl
    P, T = timing(e, who); m = np.zeros(int(T * SR) + 1); v = np.zeros_like(m)
    for i in range(len(P)): g = vdir(e, who) / "tempo.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vdir(e, who) / f"{i + 1}.wav"), "-af", f"atempo={TEMPO[who]}" + (",treble=g=5:f=2600:w=.6,bass=g=-2.5:f=230" if who == "f" else ""), str(g)], check=True); x, sr = sf.read(g); x = chain(x, sr); a = int(P[i][0] * SR); k = min(len(x), len(v) - a); v[a:a + k] += x[:k]
    v *= 10 ** ((-16.3 - pl.Meter(SR).integrated_loudness(v)) / 20)
    Z, _ = sf.read(H / "voice" / "stac.flac"); st = lambda k: Z[int(k * .5 * SR):int(k * .5 * SR) + int(.24 * SR)]; q = 60 / (116 if e.get("corner") == "돈" else 138) / 2; end = P[-1][0] - .05; t = 0.0; n = 0; rot = [(0, 3, 0, 3, 0, 3, 5, 3), (1, 4, 1, 4, 1, 4, 6, 4), (2, 5, 2, 5, 2, 5, 7, 5)]
    while t < end - .1:
        i = min(2, sum(t >= p[0] - GAP for p in P) - 1) if t > .1 else 0; x = st(rot[max(0, i)][n % 8]); a = int(t * SR); k = min(len(x), len(m) - a); m[a:a + k] += x[:k] * (.27 if n % 8 in (0, 6) else .16); t += q; n += 1
    for n, t, g in [("cue_a", .0, .2)] + [("cue_b" if i % 2 else "cue_a", P[i][0] - GAP + .02, .24) for i in range(1, len(P))] + [("cue_end", P[-1][2] + .05, .32)]: x, _ = sf.read(H / "voice" / f"{n}.flac"); a = int(t * SR); k = min(len(x), len(m) - a); m[a:a + k] += x[:k] * g
    print("깔린 음", round(pl.Meter(SR).integrated_loudness(m), 1), "말소리", round(pl.Meter(SR).integrated_loudness(v), 1)); x = v + m; x[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR)); lim = .78 if who == "f" else .86; x = np.tanh(x / lim) * lim; sf.write(out, np.stack([x, x], 1), SR, subtype="PCM_24"); X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); print("소리", round(T, 1), "초, 음량", round(pl.Meter(SR).integrated_loudness(x), 1), "최고", round(20 * np.log10(np.abs(x).max()), 1), "dB, 120Hz 아래", round(X[f < 120].sum() / X.sum() * 100, 1), "%")
if __name__ == "__main__":
    e = json.loads(pathlib.Path(sys.argv[2]).read_text()); who = sys.argv[3] if len(sys.argv) > 3 else e.get("who", "n"); c = check(e); print(e["id"], who, "통과" if not c else c)
    if sys.argv[1] == "voice": o = vdir(e, who); o.mkdir(parents=True, exist_ok=True); p = o / "say.json"; p.write_text(json.dumps([dict(id=str(i + 1), say=q["say"]) for i, q in enumerate(e["items"] + [e["end"]])], ensure_ascii=False)); subprocess.run([sys.executable, str(H / "voice.py"), str(p), str(o), who], check=True); tight(o)
    if sys.argv[1] == "still":
        s = S(e, who); ts = [.0, 1.2] + [x for p in s.P[:-1] for x in (p[1][0] + .9, p[1][-1] + 1.1)][1:] + [s.P[-1][2]]; print("길이", round(s.T, 1)); o = Image.new("RGB", (len(ts) * 370, 652), "white"); [o.paste(Image.fromarray(s.frame(t)).resize((364, 647), Image.LANCZOS), (k * 370, 0)) for k, t in enumerate(ts)]; o.save(H / "out.jpg", quality=92)
    if sys.argv[1] == "build":
        if c: sys.exit("검사를 통과하지 못해 만들지 않음")
        s = S(e, who); a = vdir(e, who) / "mix.wav"; audio(e, who, a); out = H / "pub" / f"{e['id']}{'' if who == e.get('who', 'n') else '_' + who}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(a), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(round(s.N / FPS, 3)), "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        for f in range(s.N): p.stdin.write(s.frame(f / FPS).tobytes())
        p.stdin.close(); p.wait(); Image.fromarray(s.frame(.8)).save(out.with_suffix(".jpg"), quality=92); print("만듦", out.name, out.stat().st_size // 1024, "KB")
    sys.exit(1 if c else 0)
