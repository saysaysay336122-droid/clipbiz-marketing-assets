"""점심 얘깃거리: 한 장짜리 10초 릴스(클립비즈 인스타, 페이스북). 첫 화면에 내용이 다 보이고, 흰 띠가 줄을 따라 내려가며 읽는 순서를 잡아 준다.
사용: python3 lunch.py check 파일.json...   글자와 기호, 길이 검사
      python3 lunch.py still 파일.json...   첫 화면과 6초 화면을 out.jpg 한 장으로
      python3 lunch.py build 파일.json...   pub/번호.mp4, pub/번호.jpg
자료 형식은 data/270104.json을 본다. 사진은 ph/번호.jpg(Pexels). 소리는 tone.flac(직접 적은 10초 이어지는 곡, 실제로 녹음한 기타 음원 CC0)."""
import sys, json, pathlib, subprocess, re, unicodedata, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS, TOT = 1080, 1920, 30, 10.0
L, R, RR = 70, 1010, 960  # 왼쪽, 오른쪽(위쪽 글), 오른쪽(아래 표. 릴스 단추를 피한다)
INK, SUB = (22, 22, 24), (62, 60, 64)
COLOR = {"생활": (147, 214, 180), "회사": (150, 198, 245), "AI": (196, 182, 245), "유행": (250, 176, 197), "먹거리": (255, 190, 128), "사업": (250, 212, 84)}
BAD = "\u00b7\u30fb\u2027\u2219\u2022\u2026\u2014\u2013\u203b!~→←★☆✓✔■□▶※"
WORDS = "결론부터|핵심은|단순히|특히 주목|종합적으로|이러한 관점|시사점|매우 중요|효과적으로|혁신|획기적|새로운 차원|최적|강력한|한 단계|라고 볼 수|솔루션|시너지|인사이트|완벽|총정리|놓치지 마|지금 바로|꿀팁|최고|유일|압도|HD현대|트렌드 코리아|취업지원|취업추천|취업상담|안전결제|반드시|무조건|대박|확실히|충격|경악|소름|역대급".split("|")
def F(n, s): return ImageFont.truetype(str(H / "font" / f"Pretendard-{dict(K='Black', E='ExtraBold', B='Bold', S='SemiBold')[n]}.otf"), s)
_D = ImageDraw.Draw(Image.new("L", (8, 8))); tw = lambda s, f: _D.textlength(s, font=f)
def fit(s, n, z, mw, lo=30):
    while z > lo and tw(s, F(n, z)) > mw: z -= 2
    return z
ease = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3
def check(e):
    """틀리면 까닭 목록을 돌려준다. 빈 목록이면 통과"""
    o = []; txt = [*e["title"], *[x for r in e["rows"] for x in r], *e["src"], e.get("ig", ""), e.get("fb", ""), e.get("threads", ""), e.get("fbtitle", ""), e.get("alt", "")]; a = "\n".join(txt)
    b = sorted({c for c in a if c in BAD or unicodedata.category(c) == "So"}); o += [f"기호 {b}"] if b else []
    w = [x for x in WORDS if x in a]; o += [f"표현 {w}"] if w else []
    if e["corner"] not in COLOR: o.append("코너 이름")
    if not 4 <= len(e["rows"]) <= 6: o.append("줄은 4~6개")
    for t in e["title"]:
        if fit(t, "K", 122, R - L) < 84: o.append(f"제목이 길다: {t}")
    for l, v in e["rows"]:
        if row_size(e, v) < 42: o.append(f"줄이 길다: {v}")
    for s in e["src"]:
        if fit(s, "S", 32, RR - L, 20) < 28: o.append(f"출처 줄이 길다: {s}")
    n = len(re.sub(r"\s", "", "".join([*e["title"], *[x for r in e["rows"] for x in r]]))); sec = n * .07 + .42
    if sec > TOT - .6: o.append(f"읽는 데 {sec:.1f}초. 글자를 줄인다")
    if e.get("threads") and len(e["threads"]) > 150: o.append("스레드 글 150자 넘음")
    if len(e.get("sources", [])) < 2: o.append("출처 주소 두 곳 이상")
    return o
def lab_w(e): z = 40; return max(150, int(max(tw(l, F("B", z)) for l, _ in e["rows"])) + 40)
def row_size(e, v):
    if e.get("kind") == "quiz": return fit(v, "B", 46, RR - L - quiz_w(e) - 16)
    return fit(v, "E", 54, RR - L - lab_w(e) - 16)
def quiz_w(e): return int(max(tw(l, F("K", 58)) for l, _ in e["rows"])) + 44
class S:
    def __init__(s, e):
        s.e = e; C = COLOR[e["corner"]]; s.quiz = e.get("kind") == "quiz"; im = Image.new("RGB", (W, HH), C); d = ImageDraw.Draw(im)
        d.text((L, 296), "점심 얘깃거리", font=F("K", 42), fill=INK, anchor="lm"); d.text((L + tw("점심 얘깃거리", F("K", 42)) + 18, 297), "평일마다 하나씩", font=F("S", 34), fill=SUB, anchor="lm"); d.text((R, 296), e["day"], font=F("B", 38), fill=INK, anchor="rm"); d.rectangle((L, 330, R, 333), fill=INK)
        z = min(fit(t, "K", 122, R - L) for t in e["title"]); s.ty = [408, 408 + int(z * 1.18)]; s.tz = z
        s.head = []  # 제목은 형광펜이 아래로 지나가므로 따로 얹는다
        n = len(e["rows"]); s.py = s.ty[1] + int(z * .5) + 44; s.ph = 1010 - s.py; s.y0 = 1040; s.rh = {4: 118, 5: 98, 6: 84}[n]; s.base = np.asarray(im).astype(np.float32)
        h = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(h)
        for t, y in zip(e["title"], s.ty): d.text((L - 4, y), t, font=F("K", z), fill=INK + (255,), anchor="lm")
        lw = quiz_w(e) if s.quiz else lab_w(e); s.vals = []
        for i, (l, v) in enumerate(e["rows"]):
            y = s.y0 + s.rh * i; c = y + s.rh // 2 + 1
            d.text((L + 12, c), l, font=F("K", 58) if s.quiz else F("B", 40), fill=INK + (255,) if s.quiz else SUB + (255,), anchor="lm"); g = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); ImageDraw.Draw(g).text((L + 12 + lw, c), v, font=F("B" if s.quiz else "E", row_size(e, v)), fill=INK + (255,), anchor="lm"); s.vals.append(s.pre(g))
            if i < n - 1: d.rectangle((L, y + s.rh - 1, RR, y + s.rh), fill=INK + (70,))
        yy = s.y0 + s.rh * n + 34
        for t in e["src"]: d.text((L, yy), t, font=F("S", fit(t, "S", 32, RR - L, 20)), fill=SUB + (255,), anchor="lm"); yy += 42
        s.end = yy; s.top = s.pre(h); p = cv2.cvtColor(cv2.imread(str(H / "ph" / f"{e['photo']['id']}.jpg")), cv2.COLOR_BGR2RGB); q = max((R - L) * 1.12 / p.shape[1], s.ph * 1.12 / p.shape[0]) * e["photo"].get("zoom", 1); s.p = cv2.resize(p, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
        m = e.get("mark"); s.mk = None
        if m:
            for t, y in zip(e["title"], s.ty):
                if m in t: x0 = L - 4 + tw(t[:t.index(m)], F("K", z)); s.mk = (int(x0) - 8, int(x0 + tw(m, F("K", z))) + 8, y)
    @staticmethod
    def pre(im): a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, 1 - al
    def frame(s, t):
        f = s.base.copy(); w, h = R - L, s.ph; z = 1 + .07 * (1 - abs(2 * t / TOT - 1)); cw, ch = w / z * 1.0, h / z; P = s.p; x = np.clip(P.shape[1] * s.e["photo"].get("cx", .5) - cw / 2, 0, P.shape[1] - cw); y = np.clip(P.shape[0] * s.e["photo"].get("cy", .5) - ch / 2, 0, P.shape[0] - ch)
        f[s.py:s.py + h, L:R] = cv2.warpAffine(P, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if s.mk: x0, x1, yy = s.mk; k = 1.0 if t > TOT - .01 else float(ease((t + .25) / .55)); f[yy + int(s.tz * .08):yy + int(s.tz * .52), x0:x0 + int((x1 - x0) * k)] = (255, 255, 255)
        n = len(s.e["rows"]); a0, a1 = 1.0, TOT - .5; u = (t - a0) / (a1 - a0) * n
        if 0 <= u < n:
            i = int(u); v = u - i; pos = i + (float(ease((v - .82) / .18)) if v > .82 and i < n - 1 else 0); y = int(s.y0 + s.rh * pos); al = min(1, (t - a0) / .2, (a1 - t) / .25) * .78; f[y + 4:y + s.rh - 4, L:RR] = f[y + 4:y + s.rh - 4, L:RR] * (1 - al) + 255 * al
        p, q = s.top; f = f * q + p
        for i, (p, q) in enumerate(s.vals):
            a = 1.0 if not s.quiz else float(np.clip((t - a0 - (a1 - a0) / n * i - .18) / .2, 0, 1)) if t < a1 else 1.0
            if a > 0: y = s.y0 + s.rh * i; r = slice(y, y + s.rh); f[r] = f[r] * (1 - a * (1 - q[r])) + p[r] * a
        return np.clip(f, 0, 255).astype(np.uint8)
def load(ps): return [json.loads(pathlib.Path(p).read_text()) for p in ps]
if __name__ == "__main__":
    es = load(sys.argv[2:]); bad = 0
    for e in es:
        c = check(e); bad += len(c); print(e["id"], "통과" if not c else c)
    if sys.argv[1] == "still":
        o = Image.new("RGB", (len(es) * 370, 2 * 652), "white")
        for i, e in enumerate(es):
            s = S(e); print(e["id"], "끝 y", s.end, "사진 높이", s.ph, "제목", s.tz)
            for j, t in enumerate((0, 6)): o.paste(Image.fromarray(s.frame(t)).resize((364, 647), Image.LANCZOS), (i * 370, j * 652))
        o.save(H / "out.jpg", quality=92)
    if sys.argv[1] == "build":
        if bad: sys.exit("검사를 통과하지 못해 만들지 않음")
        for e in es:
            s = S(e); out = H / "pub" / f"{e['id']}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(H / "tone.flac"), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(TOT), "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
            for f in range(int(TOT * FPS)): p.stdin.write(s.frame(f / FPS).tobytes())
            p.stdin.close(); p.wait(); Image.fromarray(s.frame(.35 if s.quiz else TOT - .2)).save(H / "pub" / f"{e['id']}.jpg", quality=92); print("만듦", out.name, out.stat().st_size // 1024, "KB")
    sys.exit(1 if bad else 0)
