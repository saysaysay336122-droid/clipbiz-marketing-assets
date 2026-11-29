# 홍책사 쇼츠 v3(2026-11-29): 가족 생년표, 공개형, 직언 실사 도입.
# 사용: python3 v3.py [id ...]  (없으면 전부)
# 벤치마크: 7~12초 한 화면 생년표(가족 생년 찾기), 상자 공개형, 팩폭 한 줄. 처음 3초에 주소 없음, AI 표기 처음부터 끝까지.
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "w/261127/cards"))
import hcs_music  # noqa: E402
import sfx  # noqa: E402
from spec import TTI, MONTH  # noqa: E402

W, H, FPS = 1080, 1920, 30
BG = (22, 32, 28)
FG = (242, 239, 230)
SUB = (201, 207, 201)
MUTE = (150, 160, 154)
GOLD = (222, 184, 108)
FD = "/usr/share/fonts/opentype/noto/"
SERIF = FD + "NotoSerifCJK-Bold.ttc"
SANS_B = FD + "NotoSansCJK-Bold.ttc"
SANS = FD + "NotoSansCJK-Regular.ttc"
X0, XMAX = 80, W - 150
STILLS = ROOT / "w/261127/cards/tmp/stills"
STOCK = ROOT / "stock"
VOICE = HERE / "voice"
OUT = HERE / "out"
TMP = HERE / "tmp"
OUT.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)
URL = "hongchaksa.kr/2027"
NOTE = "재미와 자기 성찰을 위한 풀이예요."

_F = {}


def font(path, size):
    k = (path, size)
    if k not in _F:
        _F[k] = ImageFont.truetype(path, size, index=1)
    return _F[k]


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def fit(d, lines, path, size, maxw, minsize=36):
    while size > minsize:
        f = font(path, size)
        if max(tw(d, s, f) for s in lines) <= maxw:
            return f
        size -= 2
    return font(path, minsize)


def mixc(c, a):
    """먹색 판 위에 a(0~255)만큼 섞인 불투명 색. 글판 아래 사진이 비치지 않게 한다."""
    k = max(0, min(255, a)) / 255
    return tuple(int(BG[i] + (c[i] - BG[i]) * k) for i in range(3)) + (255,)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


# 띠 정보(만세력 근거는 w/261127/cards/spec.py)
NAME = {t[0]: t for t in TTI}
YEARS = {"쥐": "60 72 84 96", "소": "61 73 85 97", "호랑이": "62 74 86 98", "토끼": "63 75 87 99",
         "용": "64 76 88 00", "뱀": "65 77 89 01", "말": "66 78 90 02", "양": "67 79 91 03",
         "원숭이": "68 80 92 04", "닭": "69 81 93 05", "개": "70 82 94 06", "돼지": "71 83 95 07"}
ORDER = ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]


def goods(n):
    g = sorted(NAME[n][7], key=lambda b: MONTH[b])
    return [MONTH[b] for b in g]


def rest(n):
    return MONTH[NAME[n][8]]


# ---------------------------------------------------------------- 영상 목록
FIX = {"토끼": "미뤄 둔 일, 내년엔 꺼내요.", "호랑이": "크게 튀지 않아요. 꾸준한 쪽이 이겨요."}


def tip_row(n, line=None):
    return dict(name=f"{n}띠", years=YEARS[n], line=line or FIX.get(n) or NAME[n][5])


TABLES = [
    dict(id="t01", date="2026-12-01", still="calm", tag="홍책사 직언", title=["2027년,", "같은 편이 많아지는 생년"],
         rows=[tip_row("토끼"), tip_row("돼지"), tip_row("말"), tip_row("양"), tip_row("뱀")], kind="tips",
         ask="가족 생년, 이 표에서 찾아보세요", key="F"),
    dict(id="t02", date="2026-12-03", still="smirk", tag="홍책사 직언", title=["2027년,", "계획은 연필로 써야 하는 생년"],
         rows=[dict(name="소띠", years=YEARS["소"], line="판이 자주 바뀌어요. 계획은 연필로.", why="2027년 글자와 정면으로 부딪혀요"),
               dict(name="개띠", years=YEARS["개"], line="맞는 말도 반만 해요.", why="2027년 글자와 서로 걸려요"),
               dict(name="쥐띠", years=YEARS["쥐"], line="보내기 전에 한 번 더 읽어요.", why="2027년 글자와 서로 꺼려요")],
         kind="tips", ask="가족 생년, 이 표에서 찾아보세요", key="D"),
    dict(id="t03", date="2026-12-05", still="read", tag="홍책사 직언", title=["2027년,", "꾸준한 쪽이 이기는 생년"],
         rows=[tip_row("호랑이", "크게 튀지 않아요. 꾸준한 쪽이 이겨요."), tip_row("용", "남 일에 힘 새기 쉬워요. 내 일부터."),
               tip_row("원숭이"), tip_row("닭")], kind="tips", ask="가족 생년, 이 표에서 찾아보세요", key="Bb"),
    dict(id="t04", date="2026-12-08", still="mid", tag="2027 좋은 달", title=["2027년 좋은 달,", "쥐띠부터 뱀띠까지"],
         rows=[dict(name=f"{n}띠", years=YEARS[n], right=f"{goods(n)[0]}월, {goods(n)[1]}월") for n in ORDER[:6]],
         kind="months", ask="가족 띠, 달력에 적어 두세요", key="C"),
    dict(id="t05", date="2026-12-10", still="mid2", tag="2027 좋은 달", title=["2027년 좋은 달,", "말띠부터 돼지띠까지"],
         rows=[dict(name=f"{n}띠", years=YEARS[n], right=f"{goods(n)[0]}월, {goods(n)[1]}월") for n in ORDER[6:]],
         kind="months", ask="가족 띠, 달력에 적어 두세요", key="G"),
    dict(id="t06", date="2026-12-12", still="talk", tag="홍책사 직언", title=["2027년 큰 결정은", "이 달만 피해요"],
         rows=[dict(name=f"{n}띠", years=YEARS[n], right=f"{rest(n)}월") for n in ORDER], kind="grid",
         ask="가족 띠, 이 달만 기억해요", key="Eb"),
    dict(id="t07", date="2026-12-15", still="coin", tag="알고 보면 쉬운 사주", title=["1월생, 2월 초생이면", "띠가 다를 수 있어요"],
         lead="사주는 1월 1일이 아니라 입춘(2월 4일 무렵)에 해가 바뀌어요.",
         rows=[dict(name="87년 1월생", years="", line="토끼띠 말고 호랑이띠로 봐요"),
               dict(name="97년 1월생", years="", line="소띠 말고 쥐띠로 봐요"),
               dict(name="00년 1월생", years="", line="용띠 말고 토끼띠로 봐요")],
         kind="tips", ask="가족 중 1월생, 띠부터 다시 봐요", key="F"),
    dict(id="t08", date="2026-12-17", still="smile", tag="띠별 2027 한 수", title=["2027 한 수,", "쥐띠부터 뱀띠까지"],
         rows=[tip_row(n) for n in ORDER[:6]], kind="tips6", ask="가족 생년, 이 표에서 찾아보세요", key="D"),
    dict(id="t09", date="2026-12-19", still="warm", tag="띠별 2027 한 수", title=["2027 한 수,", "말띠부터 돼지띠까지"],
         rows=[tip_row(n) for n in ORDER[6:]], kind="tips6", ask="가족 생년, 이 표에서 찾아보세요", key="Bb"),
    dict(id="t10", date="2026-12-22", still="fan", tag="홍책사 직언", title=["2027년,", "같은 편이 붙는 띠 넷"],
         rows=[tip_row("뱀", "같은 방향 글자. 혼자 끙끙대지 말고 같이."), tip_row("토끼", "같은 편 글자. 미뤄 둔 일, 꺼내요."),
               tip_row("돼지", "같은 편 글자. 사람 모이는 자리에 가요."), tip_row("말", "짝이 맞는 글자. 둘이 하면 빨라요.")],
         kind="reveal", ask="가족 중에 있으면 이 띠예요", key="C"),
    dict(id="t11", date="2026-12-24", still="calm", tag="2027 한 장 정리", title=["2027 우리 가족,", "좋은 달 한 장 정리"],
         rows=[dict(name=f"{n}띠", years=YEARS[n], right=f"{goods(n)[0]}, {goods(n)[1]}월") for n in ORDER], kind="grid",
         ask="가족 띠, 이 표 한 장이면 돼요", key="G"),
]

JIKS = [
    dict(id="j02", date="2026-11-30", src="jik02", broll="pexels_6941383.mp4", bstart=4.0,
         hook=["휴대폰 열 번 본다고", "답장 빨리 안 와요"],
         b_big=["연락 기다리는 거,"], b_acc="운 아니고 성격이에요", b_body="답장 속도는 마음보다\n그 사람 하루를 닮았어요.",
         c_big=["할 말은 오전에"], c_body="밤에 보낸 장문은\n아침에 후회해요.",
         d_big=["밤마다 장문 쓰는 친구,"], stills=["calm", "smirk", "warm"], key="D"),
    dict(id="j03", date="2026-12-02", src="jik03", broll="pexels_6614775.mp4", bstart=3.0,
         hook=["퇴사 얘기만", "1년째인 사람"],
         b_big=["그건 고민 아니고,"], b_acc="습관이에요", b_body="2027 정미년은\n정리하는 쪽이 웃는 해예요.",
         c_big=["이력서부터", "고쳐 둬요"], c_body="가든 남든, 고친 이력서가 있으면\n마음이 편해요.",
         d_big=["'이번 달까지만'이", "입버릇인 동기,"], stills=["mid2", "talk", "warm"], key="Bb"),
    dict(id="j04", date="2026-12-04", src="jik04", broll="pexels_35332817.mp4", bstart=0.3,
         hook=["새해 계획", "벌써 열 개 썼어요?"],
         b_big=["계획이 열 개면,"], b_acc="하나도 못 해요", b_body="2027년은 한곳을 오래 데워야\n익는 해예요.",
         c_big=["계획은 세 줄만"], c_body="하고 싶은 것, 버릴 것,\n지킬 것 하나씩.",
         d_big=["작년 계획표", "그대로인 친구,"], stills=["smile", "coin", "fan"], key="C"),
    dict(id="j01", date="2026-12-06", src="jik01", broll="pexels_6353331.mp4", bstart=0.5,
         hook=["월급날 다음 주,", "통장이 텅 비었다면"],
         b_big=["운 탓 아니에요,"], b_acc="새는 구멍이에요", b_body="사주도 재물은 들어오는 문과\n나가는 문을 같이 봐요.",
         c_big=["통장은 두 개로"], c_body="쓸 돈과 안 쓸 돈,\n그것부터 나눠요.",
         d_big=["배달 앱이", "제일 친한 친구,"], stills=["smirk", "read", "warm"], key="F"),
]


# ---------------------------------------------------------------- 그리기 공통
def ai_label(d, s="AI로 만든 가상인물", y=236):
    lf = font(SANS, 30)
    w = tw(d, s, lf)
    d.rounded_rectangle((35, y, 35 + w + 36, y + 51), radius=10, fill=(20, 18, 16, 180))
    d.text((53, y + 4), s, font=lf, fill=(240, 236, 228))


def small_label(d, right, y, s="가상인물"):
    """공정위 추천·보증 심사지침(2026-06-01): 가상인물이 나오는 동안 인물 가까이에 '가상인물'. 크기는 읽히는 최소로."""
    f = font(SANS, 28)
    w = tw(d, s, f)
    d.text((right - w, y), s, font=f, fill=(245, 242, 235, 210), stroke_width=2, stroke_fill=(0, 0, 0, 150))


def pill(d, x, y, s, size=36, fill=GOLD, color=BG):
    f = font(SANS_B, size)
    w = tw(d, s, f)
    d.rounded_rectangle((x, y, x + w + 44, y + size + 28), radius=(size + 28) // 2, fill=fill)
    d.text((x + 22, y + 6), s, font=f, fill=color)
    return w + 44


def coin(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD)
    d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), outline=(160, 120, 50), width=max(2, r // 10))
    h = r * 0.32
    d.rectangle((cx - h, cy - h, cx + h, cy + h), fill=BG)


def still_img(name):
    return Image.open(STILLS / f"{name}.png").convert("RGB")


def still_frame(im, t, total, shift=0, zin=True):
    z = 1 + 0.06 * (t / total if zin else 1 - t / total)
    w, h = im.size
    cw, ch = w / z, h / z
    cx, cy = w / 2, h * 0.36
    box = (cx - cw / 2, max(0, cy - ch * 0.36), cx + cw / 2, max(0, cy - ch * 0.36) + ch)
    fr = im.resize((W, H), Image.BILINEAR, box=box)
    if shift:
        c = Image.new("RGB", (W, H), BG)
        c.paste(fr, (0, -shift))
        fr = c
    return fr


def fade_panel(d, top, length=200):
    for y in range(top - length, top):
        a = int(255 * ((y - (top - length)) / length) ** 1.5)
        d.line([(0, y), (W, y)], fill=BG + (a,))
    d.rectangle((0, top, W, H), fill=BG + (255,))


# ---------------------------------------------------------------- 생년표
def table_layout(v):
    k = v["kind"]
    n = len(v["rows"])
    base = dict(top=640, title_y=650, row_y=944)
    if k == "grid":
        return dict(base, rh=88, total=12.0)
    if k in ("tips6", "months"):
        return dict(base, rh=88, total=11.0)
    if v.get("lead"):
        base["row_y"] = 1010
    rh = {3: 150, 4: 128, 5: 104}[n]
    return dict(base, rh=rh, total=9.5 if n <= 4 else 10.5)


def row_times(v, L):
    n = len(v["rows"])
    if v["kind"] == "reveal":
        return [1.4 + 2.4 * i for i in range(n)]
    return [0.25 + 0.14 * i for i in range(n)]


def draw_row(d, v, L, i, r, x_off, alpha, hi):
    k = v["kind"]
    a = alpha
    if k == "grid":
        col, rr = i // 6, i % 6
        x = X0 + col * 440 + x_off
        y = L["row_y"] + rr * L["rh"]
        d.text((x, y), r["name"], font=font(SANS_B, 44), fill=mixc(GOLD, a))
        nf = font(SANS_B, 44)
        rw = tw(d, r["right"], nf)
        d.text((x + 400 - rw, y), r["right"], font=nf, fill=mixc(FG, a))
        d.text((x, y + 52), r["years"] + "년생", font=font(SANS, 26), fill=mixc(SUB, a))
        return
    y = L["row_y"] + i * L["rh"]
    x = X0 + x_off
    if k == "months":
        d.text((x, y + 4), r["name"], font=font(SANS_B, 50), fill=mixc(GOLD, a))
        d.text((x + 200, y + 16), r["years"] + "년생", font=font(SANS, 32), fill=mixc(SUB, a))
        nf = font(SANS_B, 52)
        rw = tw(d, r["right"], nf)
        d.text((XMAX + 10 - rw, y + 2), r["right"], font=nf, fill=mixc(FG, a))
        return
    small = k == "tips6" or len(v["rows"]) >= 5
    big = 44 if k == "tips6" else (50 if small else 54)
    nf = font(SANS_B, big)
    d.text((x, y), r["name"], font=nf, fill=mixc(GOLD, a))
    if r["years"]:
        nw = tw(d, r["name"], nf)
        d.text((x + max(nw + 26, 180 if k == "tips6" else 190), y + 2), r["years"],
               font=font(SANS_B, big - 4), fill=mixc(FG, a))
    lf = fit(d, [r["line"]], SANS, 32 if k == "tips6" else (36 if small else 40), XMAX - X0 + 20, 28)
    d.text((x, y + big + 8), r["line"], font=lf, fill=mixc(SUB, a))
    if r.get("why"):
        d.text((x, y + big + 58), r["why"], font=font(SANS, 30), fill=mixc(MUTE, a))


def draw_hi(d, v, L, i):
    if v["kind"] == "grid":
        col, rr = i // 6, i % 6
        x = X0 + col * 440
        y = L["row_y"] + rr * L["rh"]
        d.rounded_rectangle((x - 18, y - 4, x + 420, y + L["rh"] - 6), radius=16, fill=mixc(GOLD, 46))
        return
    y = L["row_y"] + i * L["rh"]
    d.rounded_rectangle((X0 - 22, y - 6, XMAX + 30, y + L["rh"] - 4), radius=18, fill=mixc(GOLD, 46))


def draw_box(d, v, L, i):
    y = L["row_y"] + i * L["rh"]
    d.rounded_rectangle((X0 - 10, y - 4, XMAX + 20, y + L["rh"] - 14), radius=18, outline=mixc(GOLD, 150), width=3,
                        fill=(30, 44, 38, 255))
    qf = font(SERIF, 64)
    d.text(((X0 + XMAX) // 2 - 20, y + 4), "?", font=qf, fill=mixc(GOLD, 230))


def table_overlay(v, L, t, total):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fade_panel(d, L["top"], 200)
    small_label(d, 1036, 588)
    pill(d, X0, L["title_y"], v["tag"])
    y = L["title_y"] + 84
    t1 = font(SERIF, 58)
    d.text((X0, y), v["title"][0], font=t1, fill=FG)
    y += 74
    t2 = fit(d, [v["title"][1]], SERIF, 84, XMAX - X0 + 40, 56)
    d.text((X0, y), v["title"][1], font=t2, fill=GOLD)
    if v.get("lead"):
        lf = fit(d, [v["lead"]], SANS, 36, XMAX - X0 + 40, 28)
        d.text((X0, y + 112), v["lead"], font=lf, fill=SUB)
    times = row_times(v, L)
    n = len(v["rows"])
    shown = [i for i, t0 in enumerate(times) if t >= t0]
    hi = -1
    if v["kind"] != "reveal" and t >= 3.0:
        hi = int((t - 3.0) / 0.55) % n
    if v["kind"] == "reveal" and shown:
        hi = shown[-1]
    if hi >= 0 and hi in shown:
        draw_hi(d, v, L, hi)
    for i, r in enumerate(v["rows"]):
        if i not in shown:
            if v["kind"] == "reveal":
                draw_box(d, v, L, i)
            continue
        p = ease((t - times[i]) / 0.28)
        draw_row(d, v, L, i, r, int(60 * (1 - p)), int(255 * p), i == hi)
    # 아래: 묻기 문구(처음 4.4초), 그다음 주소
    by = 1488
    t_url = total - 4.6 if v["kind"] == "reveal" else 4.4
    if t < t_url:
        af = font(SANS_B, 40)
        d.text((X0, by), v["ask"], font=af, fill=FG)
    else:
        p = int(255 * ease((t - t_url) / 0.3))
        coin(d, X0 + 28, by + 36, 28)
        uf = font(SANS_B, 44)
        uw = tw(d, URL, uf)
        x = X0 + 70
        d.rounded_rectangle((x, by, x + uw + 52, by + 74), radius=37, fill=mixc(GOLD, p))
        d.text((x + 26, by + 8), URL, font=uf, fill=BG)
        d.text((x + uw + 74, by + 18), "무료로 먼저", font=font(SANS, 32), fill=mixc(SUB, p))
    d.text((X0, 1578), NOTE, font=font(SANS, 28), fill=MUTE)
    return im


def render_table(v):
    L = table_layout(v)
    total = L["total"] + (2.5 if v["kind"] == "reveal" else 0)
    if v["kind"] == "reveal":
        total = 13.5
    st = still_img(v["still"])
    n = int(round(total * FPS))
    out = TMP / f"{v['id']}_v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)],
                         stdin=subprocess.PIPE)
    cache = {}
    for f in range(n):
        t = f / FPS
        bg = still_frame(st, t, total, shift=300)
        key = (round(t * 10) / 10) if t > 3.2 else t  # 3.2초 뒤 글판은 0.1초 단위로 다시 그린다
        ov = cache.get(key)
        if ov is None:
            ov = table_overlay(v, L, t, total)
            if t > 3.2:
                cache = {key: ov}
        bg.paste(ov, (0, 0), ov)
        p.stdin.write(bg.tobytes())
    p.stdin.close()
    p.wait()
    ev = [(0.0, "coin", 0.8)]
    for i, t0 in enumerate(row_times(v, L)):
        ev.append((t0, "pop" if v["kind"] != "reveal" else ("boom" if i == len(v["rows"]) - 1 else "ding"), 0.5))
    t_url = total - 4.6 if v["kind"] == "reveal" else 4.4
    ev.append((t_url, "coin", 0.7))
    if v["kind"] == "reveal":
        ev.append((1.0, "riser", 0.35))
    voices = [("kunggeum", t_url + 0.15), ("deureowa", t_url + 0.95)]
    return out, total, ev, voices, ("theme", v["key"])


# ---------------------------------------------------------------- 직언 실사 도입
def broll_frames(path, start, n):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(STOCK / path), "-vf",
           f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}", "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            yield last
            continue
        last = Image.frombytes("RGB", (W, H), b)
        yield last
    p.stdout.close()
    p.wait()


def hook_overlay(j):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(0, 0, 0, 92))
    for y in range(520, 1180):
        a = int(120 * (1 - abs(y - 850) / 330))
        d.line([(0, y), (W, y)], fill=(0, 0, 0, max(0, a)))
    pill(d, X0, 600, "홍책사 직언")  # 실사 구간에는 가상인물이 없어 표기하지 않는다
    hf = fit(d, j["hook"], SERIF, 96, XMAX - X0 + 50, 64)
    y = 700
    for k, s in enumerate(j["hook"]):
        d.text((X0, y), s, font=hf, fill=FG if k == 0 else GOLD, stroke_width=4, stroke_fill=(0, 0, 0))
        y += int(hf.size * 1.25)
    return im


def panel_overlay(tag, big, acc=None, body=None, end=False, url_alpha=255):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fade_panel(d, 1100, 170)
    small_label(d, 1036, 1010)
    y = 1070
    pill(d, X0, y, tag)
    y += 100
    bf = fit(d, big, SERIF, 92, XMAX - X0 + 30, 60)
    for s in big:
        d.text((X0, y), s, font=bf, fill=FG)
        y += int(bf.size * 1.22)
    if acc:
        af = fit(d, [acc], SERIF, 96, XMAX - X0 + 30, 56)
        d.text((X0, y), acc, font=af, fill=GOLD)
        y += int(af.size * 1.3)
    if body:
        lines = body.split("\n")
        f = fit(d, lines, SANS, 46, XMAX - X0, 34)
        y += 8
        for s in lines:
            d.text((X0, y), s, font=f, fill=SUB)
            y += int(f.size * 1.45)
    if end:
        y = max(y + 16, 1450)
        coin(d, X0 + 28, y + 37, 28)
        uf = font(SANS_B, 46)
        uw = tw(d, URL, uf)
        x = X0 + 70
        d.rounded_rectangle((x, y, x + uw + 56, y + 78), radius=39, fill=GOLD)
        d.text((x + 28, y + 8), URL, font=uf, fill=BG)
        d.text((x + uw + 78, y + 20), "무료로 먼저", font=font(SANS, 32), fill=SUB)
    d.text((X0, 1578), NOTE, font=font(SANS, 28), fill=MUTE)
    assert y < 1560, (tag, y)
    return im


def render_jik(j):
    segs = [("A", 2.3), ("B", 4.0), ("C", 3.4), ("D", 3.4)]
    total = sum(s for _, s in segs)
    out = TMP / f"{j['id']}_v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)],
                         stdin=subprocess.PIPE)
    ovA = hook_overlay(j)
    ovB = panel_overlay("홍책사 직언", j["b_big"], j["b_acc"], j["b_body"])
    ovC = panel_overlay("2027 한 수", j["c_big"], None, j["c_body"])
    ovD = panel_overlay("이 말 들어야 할 사람", j["d_big"], "딱 생각나죠", None, end=True)
    st = [still_img(s) for s in j["stills"]]
    nA = int(round(segs[0][1] * FPS))
    for k, fr in enumerate(broll_frames(j["broll"], j["bstart"], nA)):
        t = k / FPS
        z = 1 + 0.04 * t / segs[0][1]
        fr = fr.resize((int(W * z), int(H * z)), Image.BILINEAR).crop(
            (int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))
        fr.paste(ovA, (0, 0), ovA)
        p.stdin.write(fr.tobytes())
    for si, (ov, (name, dur)) in enumerate(zip([ovB, ovC, ovD], segs[1:])):
        n = int(round(dur * FPS))
        for k in range(n):
            t = k / FPS
            bg = still_frame(st[si], t, dur, zin=si % 2 == 0)
            if k < 4:  # 장면 바뀔 때 짧은 흰 번쩍임
                bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 250, 240)), 0.35 * (1 - k / 4))
            bg.paste(ov, (0, 0), ov)
            p.stdin.write(bg.tobytes())
    p.stdin.close()
    p.wait()
    tB, tC, tD = segs[0][1], segs[0][1] + segs[1][1], segs[0][1] + segs[1][1] + segs[2][1]
    ev = [(0.0, "whoosh", 0.6), (tB, "boom", 0.75), (tC, "whoosh", 0.5), (tD, "coin", 0.8), (total - 0.6, "logo", 0.6)]
    voices = [("hansu", tC + 0.1), ("kunggeum", tD + 1.0), ("deureowa", tD + 1.75)]
    return out, total, ev, voices, ("comedy", j["key"])


# ---------------------------------------------------------------- 소리와 마무리
def finish(vid, silent, total, ev, voices, music):
    mw = TMP / f"{vid}_music.wav"
    hcs_music.make(total, [(0, total, music[0], music[1])], str(mw))
    cuts = [(t - 0.05, t + 0.85) for _, t in voices]
    aw = TMP / f"{vid}_fx.wav"
    sfx.mix(total, str(aw), music=str(mw), music_gain=0.5, events=ev, cuts=cuts)
    inputs = ["-i", str(silent), "-i", str(aw)]
    fl = []
    labels = ["[1:a]"]
    for k, (name, t) in enumerate(voices):
        inputs += ["-i", str(VOICE / f"{name}.wav")]
        ms = int(t * 1000)
        fl.append(f"[{k + 2}:a]aresample=44100,pan=mono|c0=0.5*c0+0.5*c1,volume=1.9,adelay={ms}[v{k}]")
        labels.append(f"[v{k}]")
    fl.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,aresample=48000[a]")
    mux = TMP / f"{vid}_mux.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fl), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "pcm_s16le", "-t", f"{total:.3f}", str(mux).replace(".mp4", ".mov")], check=True)
    src = str(mux).replace(".mp4", ".mov")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", "loudnorm=I=-14:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1]
    m = json.loads(js)
    af = (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    out = OUT / f"hcs_v3b_{vid}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "libx264", "-preset", "veryfast", "-b:v", "5000k",
                    "-maxrate", "6500k", "-bufsize", "10000k", "-pix_fmt", "yuv420p", "-af", af, "-ac", "2", "-c:a", "aac",
                    "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    return out


def main(ids):
    for v in TABLES:
        if ids and v["id"] not in ids:
            continue
        out = finish(v["id"], *render_table(v))
        print("ok", out.name)
    for j in JIKS:
        if ids and j["id"] not in ids:
            continue
        out = finish(j["id"], *render_jik(j))
        print("ok", out.name)


if __name__ == "__main__":
    main(sys.argv[1:])
