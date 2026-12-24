# 긴 영상 1편 화면과 소리(1920x1080, 30fps). python3 render_L1.py still 초 ... | video | audio | mux | cover
import sys, json, subprocess
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "w/261213"), str(ROOT / "tools")]
from tbl import F, tw, fit, SERIF, SANS_B, SANS, GOLD, FG, MUTE
from script_L1 import SECS
W, H, FPS = 1920, 1080, 30
LX, LW = 90, 1130
PX, PY, PW, PH = 1322, 56, 540, 968
T = {o["id"]: o for o in json.load(open(HERE / "time_L1.json"))}
TOTAL = max(o["end"] for o in T.values())
TINT = np.array((9, 20, 17), np.float32)
KEY = {"소": "자리를 옮길 일이 생기기 쉬운 해", "개": "바른말이 조금 날카롭게 들리는 해", "쥐": "보내기 전에 한 번 더 읽는 해", "용": "키우기보다 다지는 해",
       "닭": "꼼꼼함을 찾는 사람이 느는 해", "원숭이": "남 좋은 일이 내 이름으로 남는 해", "호랑이": "하던 걸 꾸준히 하면 남는 해", "뱀": "움직일 일이 느는 해",
       "양": "좋은 일도 할 일도 모이는 본인의 해", "돼지": "들어오고 나가는 게 잘 보이는 해", "토끼": "미뤄 둔 일을 꺼내는 해", "말": "짐을 나눠 들 사람이 오는 해"}
R = {s["rank"]: s for s in SECS if "rank" in s}


def photo(p):
    f = ROOT / "w/refs_backup_261213" / p[4:] if p.startswith("ref:") else ROOT / f"w/261221/pic/{p}.png"
    im = cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]
    s = max(PW * 1.12 / w, PH * 1.12 / h)
    return cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)


def backdrop(im):
    h, w = im.shape[:2]
    c = im[int(h * .2):int(h * .2) + int(w * H / W), :]
    q = cv2.GaussianBlur(cv2.resize(c, (W // 4, H // 4)), (0, 0), 14)
    q = (q.astype(np.float32) * .20 + TINT * .95).clip(0, 255).astype(np.uint8)
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)


def wrap(d, s, f, mw):
    if tw(d, s, f) <= mw: return [s]
    ws = s.split(" "); best = None
    for i in range(1, len(ws)):
        a, b = " ".join(ws[:i]), " ".join(ws[i:]); m = max(tw(d, a, f), tw(d, b, f)) - (150 if a[-1] in ".,?" and len(a) > 6 else 0)
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]


def sub(d, s, x=LX, w=LW, y=872, size=54):
    f = F(SANS_B, size); L = wrap(d, s, f, w)
    if len(L) == 1: y += 36
    for l in L:
        d.text((x + 3, y + 3), l, font=f, fill=(0, 0, 0)); d.text((x, y), l, font=f, fill=(255, 255, 255)); y += int(size * 1.36)


def progress(d, cur, shown):
    cw = LW / 12
    for i, r in enumerate(range(12, 0, -1)):
        x = LX + i * cw; on = r == cur; done = r > cur or (on and shown)
        if on: d.rectangle((x + 2, 52, x + cw - 4, 148), outline=GOLD, width=3)
        a = f"{r}위"; f = F(SANS, 26); d.text((x + (cw - tw(d, a, f)) / 2 - 1, 58), a, font=f, fill=GOLD if on else MUTE)
        b = R[r]["tti"] if done else "?"; f = F(SANS_B, 38 if len(b) < 3 else 29)
        d.text((x + (cw - tw(d, b, f)) / 2 - 1, 92 if len(b) < 3 else 98), b, font=f, fill=FG if done else (96, 106, 98))
    d.line((LX, 152, LX + LW - 4, 152), fill=(92, 84, 60), width=2)


def left_rank(im, s, li, shown):
    d = ImageDraw.Draw(im); n = len(s["lines"]); r = s["rank"]
    progress(d, r, shown)
    f = F(SERIF, 190); a = f"{r}위"; d.text((LX - 4, 168), a, font=f, fill=GOLD); x = LX + tw(d, a, f) + 56
    if shown:
        d.text((x, 168), s["tti"] + "띠", font=fit(d, s["tti"] + "띠", SERIF, 190, LX + LW - x), fill=FG)
    if li >= 1:
        d.text((LX, 446), "   ".join(s["years"]) + "년생", font=F(SANS_B, 72), fill=FG)
    if li >= 2:
        d.text((LX, 566), KEY[s["tti"]], font=fit(d, KEY[s["tti"]], SERIF, 66, LW), fill=(236, 214, 164))
    if li >= n - 2:
        d.line((LX, 676, LX + LW, 676), fill=(92, 84, 60), width=2)
        y = 698; g = F(SANS, 44); b = F(SANS_B, 64)
        d.text((LX, y + 16), "편한 달", font=g, fill=MUTE); x = LX + 158; d.text((x, y - 2), s["good"], font=b, fill=GOLD); x += tw(d, s["good"], b) + 90
        d.text((x, y + 16), "쉬어 갈 달", font=g, fill=MUTE); d.text((x + 218, y - 2), s["rest"], font=b, fill=FG)
    if li == n - 1:
        d.rectangle((LX, 838, LX + LW, 1022), fill=(22, 40, 34), outline=GOLD, width=2)
        d.text((LX + 30, 850), "홍책사 한 수", font=F(SANS_B, 38), fill=GOLD)
        f = F(SANS_B, 48); L = wrap(d, s["hansu"], f, LW - 60)
        if len(L) == 2: f = F(SANS_B, 42); L = wrap(d, s["hansu"], f, LW - 60)
        y = 926 if len(L) == 1 else 904
        for l in L: d.text((LX + 30, y), l, font=f, fill=(255, 255, 255)); y += 54
    elif 2 <= li < n - 2:
        sub(d, s["lines"][li])


def left_intro(im, s, li, shown):
    d = ImageDraw.Draw(im)
    d.text((LX, 92), "2027년 정미년, 양의 해", font=F(SANS_B, 52), fill=GOLD)
    d.text((LX - 4, 168), "열두 띠 순위", font=F(SERIF, 170), fill=FG)
    d.text((LX, 420), "12위부터 1위까지", font=F(SERIF, 92), fill=(236, 214, 164))
    if li >= 2: d.text((LX, 560), "1위는 맨 끝에 있어요", font=F(SANS_B, 64), fill=FG)
    if li >= 6:
        d.rectangle((LX, 676, LX + LW, 800), fill=(22, 40, 34), outline=GOLD, width=2)
        t = "1월생과 입춘(2월 4일) 전 2월생은 앞 해 띠"; d.text((LX + 30, 706), t, font=fit(d, t, SANS_B, 50, LW - 60), fill=FG)
    sub(d, s["lines"][li])


def left_outro(im, s, li, shown):
    d = ImageDraw.Draw(im)
    d.text((LX, 92), "띠 다음은 생일이에요", font=F(SANS_B, 52), fill=GOLD)
    d.text((LX - 4, 168), "내 생일로 보는", font=F(SERIF, 130), fill=FG); d.text((LX - 4, 326), "2027년", font=F(SERIF, 170), fill=FG)
    if li >= 3:
        d.rectangle((LX, 580, LX + LW, 784), fill=(22, 40, 34), outline=GOLD, width=3)
        d.text((LX + 36, 594), "hongchaksa.kr/2027", font=F(SANS_B, 78), fill=GOLD); d.text((LX + 38, 706), "영상 아래 설명 첫 줄, 결과부터 무료", font=F(SANS, 40), fill=FG)
    if shown: sub(d, "재미와 자기 성찰을 위한 풀이예요", size=44)
    else: sub(d, s["lines"][li])


def table(im, s, li, shown):
    d = ImageDraw.Draw(im); t = "2027년 운이 좋은 띠 순위"; f = F(SERIF, 72)
    d.text(((W - tw(d, t, f)) / 2, 30), t, font=f, fill=GOLD)
    for r in range(1, 13):
        c, k = divmod(r - 1, 6); x = 80 + c * 900; y = 150 + k * 128
        if r <= 3: d.rectangle((x, y + 4, x + 860, y + 122), fill=(34, 54, 42))
        d.line((x, y + 126, x + 860, y + 126), fill=(92, 84, 60), width=2)
        d.text((x + 16, y + 24), f"{r}위", font=F(SERIF, 56), fill=GOLD); d.text((x + 172, y + 20 if len(R[r]["tti"]) < 3 else y + 26), R[r]["tti"], font=F(SERIF, 62 if len(R[r]["tti"]) < 3 else 54), fill=FG)
        d.text((x + 384, y + 28), "  ".join(R[r]["years"]), font=F(SANS_B, 54), fill=FG)
    L = s["lines"][li] if not shown else "1월생과 입춘 전 2월생은 앞 해 띠로 봐요"; f = F(SANS_B, 46)
    d.text(((W - tw(d, L, f)) / 2, 962), L, font=f, fill=(255, 255, 255))


class Scene:
    def __init__(s, sec):
        s.s = sec; s.t = T[sec["id"]]; s.full = sec["id"] == "table"
        s.ph = photo(sec["pic"] or SECS[0]["pic"]); s.bg = backdrop(s.ph)
        fn = left_rank if "rank" in sec else {"intro": left_intro, "outro": left_outro, "table": table}[sec["id"]]
        s.st = []; ln = s.t["lines"]; n = len(ln)
        def add(t, li, sh):
            im = Image.fromarray(s.bg); fn(im, sec, li, sh); s.st.append((t, np.asarray(im).copy()))
        if "rank" in sec:
            add(-1, 0, False); a, b = ln[0]; add(a + (b - a) * .45, 0, True)
        else: add(-1, 0, False)
        for i in range(1, n): add(ln[i][0] - .08, i, "rank" in sec)
        if sec["id"] in ("table", "outro"): add(ln[-1][1] + .35, n - 1, True)
        lab = Image.new("RGB", (156, 50), (9, 20, 17)); ImageDraw.Draw(lab).text((14, 5), "가상인물", font=F(SANS_B, 32), fill=FG); s.lab = np.asarray(lab)

    def frame(s, t):
        k = max(i for i, (a, _) in enumerate(s.st) if t >= a or i == 0)
        a, im = s.st[k]; u = (t - a) / .22
        if k and u < 1: f = cv2.addWeighted(im, u, s.st[k - 1][1], 1 - u, 0)
        else: f = im.copy()
        if not s.full:
            p = min(1, max(0, (t - s.t["start"] + .4) / (s.t["end"] - s.t["start"] + .4))); z = 1.0 + .085 * p
            h, w = s.ph.shape[:2]; k0 = max(PW / w, PH / h) * z
            M = np.float32([[k0, 0, PW / 2 - k0 * w / 2], [0, k0, PH / 2 - k0 * h / 2]])
            f[PY:PY + PH, PX:PX + PW] = cv2.warpAffine(s.ph, M, (PW, PH), flags=cv2.INTER_LINEAR)
            f[PY + 22:PY + 72, PX + 22:PX + 178] = cv2.addWeighted(f[PY + 22:PY + 72, PX + 22:PX + 178], .28, s.lab, .72, 0)
        return f


def at(t):
    for i, s in enumerate(SECS):
        if t < T[s["id"]]["end"] - .25 or i == len(SECS) - 1: return i
XF = .3
_c = {}
def scene(i):
    if i not in _c:
        for k in [k for k in _c if k < i - 1]: del _c[k]
        _c[i] = Scene(SECS[i])
    return _c[i]
def render(t):
    i = at(t); f = scene(i).frame(t)
    if i:
        a = T[SECS[i - 1]["id"]]["end"] - .25
        if t < a + XF: u = (t - a) / XF; f = cv2.addWeighted(f, u, scene(i - 1).frame(t), 1 - u, 0)
    return f


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "still":
        for t in map(float, sys.argv[2:]): Image.fromarray(render(t)).save(f"/tmp/L_{t:.0f}.jpg", quality=88)
    if m == "video":
        n = int(TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "19", "-pix_fmt", "yuv420p", "-g", "60", str(HERE / "v_L1.mp4")], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(render(k / FPS).tobytes())
            if k % 1500 == 0: print(k, n, flush=True)
        p.stdin.close(); p.wait()
