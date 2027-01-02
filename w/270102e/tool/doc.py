import re
"""기념일 서류 영상. 실제로 찍은 빈 종이 사진에 인쇄, 손글씨, 도장을 얹는다. 사람 얼굴과 목소리 없음.
사용: python3 doc.py still ID... | build ID..."""
import sys, pathlib, subprocess, math, numpy as np, cv2, soundfile as sf, pyloudnorm as pl
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H0 = pathlib.Path(__file__).resolve().parent; W, H, FPS = 1080, 1920, 30
_fc = {}
def F(n, z):
    k = (n, int(z))
    if k not in _fc: _fc[k] = ImageFont.truetype(str(H0 / "font" / f"{n}.ttf"), int(z))
    return _fc[k]
SER, SERB, SONG, GO, GOB, COD = "NanumMyeongjo-Regular", "NanumMyeongjo-Bold", "SongMyung-Regular", "NanumGothic-Regular", "NanumGothic-Bold", "NanumGothicCoding-Regular"
DAD, MOM, GRAN, GIRL, NEAT = "gangbujangnimche", "eommasalang", "oehalmeonigeul-ssi", "uli-ttal-songeul-ssi", "baleunjeongsin"
INK, BLUE, RED, GR = (38, 38, 42), (28, 44, 112), (196, 30, 34), (112, 112, 116)
_d = ImageDraw.Draw(Image.new("L", (4, 4))); tw = lambda s, f: _d.textlength(s, font=f)
def spaced(d, xy, s, f, sp, fill, anchor="mm"):
    w = sum(tw(c, f) + sp for c in s) - sp; x = xy[0] - w / 2 if anchor[0] == "m" else xy[0]
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor="l" + anchor[1]); x += tw(c, f) + sp
    return w
def wrap(s, f, mw):
    out, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if tw(t, f) <= mw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
class Doc:
    """DW x DH 흰 종이. base: 처음부터 있는 인쇄. ev: (시각, 종류, 그림, 위치, 길이)"""
    def __init__(s, dh, seed=3, dw=1400, bg=None):
        s.w, s.h = dw, dh; s.base = Image.new("RGB", (dw, dh), bg or "white"); s.d = ImageDraw.Draw(s.base); s.ev = []; s.t = .4; s.pre = 0; s.fol = []; s.ty = 300; s.r = np.random.default_rng(seed); s.snd = []
    def ink(s, im):
        a = np.asarray(im).copy(); h, w = a.shape[:2]; n = [cv2.resize(s.r.normal(0, 1, (4, 4)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .5 for _ in 'xy']; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); al = cv2.remap(a[..., 3], gx + n[0], gy + n[1], cv2.INTER_LINEAR)
        d = cv2.resize(s.r.random((5, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g = cv2.GaussianBlur(s.r.random((h, w)).astype(np.float32), (0, 0), 1.1); g = (g - g.mean()) / (g.std() + 1e-6); a[..., 3] = np.clip(al * (.80 + .22 * d) * np.clip(1 + .07 * g, .6, 1.1), 0, 255).astype(np.uint8); return Image.fromarray(a)
    def hand(s, x, y, text, font=DAD, z=104, col=BLUE, dt=.08, sw=1, gap=.36, maxw=None, lh=1.12, t=None):
        if t is not None: s.t = t
        pre = s.pre > 0; s.pre -= 1; need = max(.85, len(text.replace(' ', '')) * .07 + .42); t0 = s.t; slope = s.r.normal(0, .006)
        lines = [text] if not maxw else wrap(text, F(font, z), maxw)
        for li, ln in enumerate(lines):
            cx = x; yy = y + li * z * lh
            for ch in ln:
                f = F(font, z * (1 + s.r.normal(0, .012))); w = tw(ch, f)
                if ch == " ": cx += w * .92; s.t += dt * .35; continue
                p = 14; im = Image.new("RGBA", (int(w) + 2 * p + 10, int(z * 1.5) + 2 * p), (*col, 0)); ImageDraw.Draw(im).text((p, p + z * .75), ch, font=f, fill=(*col, 238), anchor="lm", stroke_width=sw, stroke_fill=(*col, 225)); im = s.ink(im.rotate(s.r.normal(0, 1.2), Image.BICUBIC))
                pos = (int(cx - p), int(yy - z * .75 - p + s.r.normal(0, 2.2) + (cx - x) * slope)); cx += w + s.r.normal(0, 1.2)
                if pre: s.base.paste(im, pos, im); continue
                s.ev.append((s.t, "h", im, pos, dt)); s.snd.append((s.t, "pen", dt)); s.t += dt * (.85 + .5 * s.r.random())
            s.t += 0 if pre else .05
        if pre: s.t = t0; return y + (len(lines) - 1) * z * lh
        s.fol.append((t0, 'pen', s.t - t0 - .04, -25)); s.t = max(s.t + gap * .6, t0 + need)
        s.t += 0; return y + (len(lines) - 1) * z * lh
    def check(s, x, y, z=70, col=BLUE, gap=.12):
        im = Image.new("RGBA", (z + 40, z + 40), (*col, 0)); ImageDraw.Draw(im).line([(18, z * .55 + 10), (z * .42 + 10, z * .95 + 10), (z + 26, 12)], fill=(*col, 235), width=9, joint="curve"); s.fol.append((s.t, 'pen', .16, -22)); s.ev.append((s.t, "h", im, (int(x - 20), int(y - z / 2 - 20)), .14)); s.snd.append((s.t, "pen", .16)); s.t += .2 + gap
    def type(s, items, gap=.1):
        """한 줄이 프린터처럼 왼쪽에서 오른쪽으로 찍힌다. items: [(x, y, 글, 글꼴, 크기, 색, 기준)]"""
        x0 = 0; y = items[0][1]; h = int(max(i[4] for i in items) * 1.7); im = Image.new("RGBA", (s.w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for x, yy, t, f, z, c, a in items: d.text((x, h / 2 + yy - y), t, font=F(f, z), fill=(*c, 240), anchor=a)
        if s.pre > 0: s.pre -= 1; s.base.paste(im, (x0, int(y - h / 2)), im); return
        txt = ''.join(i[2] for i in items if not re.match(r'\d{4}\.', i[2])).replace(' ', ''); need = max(.9, len(txt) * .07 + .42); s.ev.append((s.t, "p", im, (x0, int(y - h / 2)), .26)); s.snd.append((s.t, "print", .26)); s.fol.append((s.t, s.prn if hasattr(s, 'prn') else 'rcp', .3, -25)); s.t += max(need, .26 + gap)
    def stamp(s, cx, cy, lines, shape="rect", z=150, rot=-9, col=RED, gap=.3, sub=None, pad=46, font=GOB, a=.9, subz=.3):
        f = F(font, z); ws = max(tw(l, f) for l in lines); hh = z * 1.12 * len(lines); w = int(ws + pad * 2); h = int(hh + pad * 1.35)
        if shape == "round": w = h = int(max(ws, hh) + pad * 2.2)
        h += int(z * .42) if sub else 0; M = 40; im = Image.new("L", (w + 2 * M, h + 2 * M), 0); d = ImageDraw.Draw(im); b = max(7, z // 15)
        if shape == "round": d.ellipse((M, M, M + w, M + h), outline=255, width=b); d.ellipse((M + b * 2, M + b * 2, M + w - b * 2, M + h - b * 2), outline=255, width=max(3, b // 3))
        else: d.rounded_rectangle((M, M, M + w, M + h), 16, outline=255, width=b); d.rounded_rectangle((M + b * 1.9, M + b * 1.9, M + w - b * 1.9, M + h - b * 1.9), 9, outline=255, width=max(3, b // 3))
        y0 = M + (h - (z * .42 if sub else 0)) / 2 - hh / 2 + z * .56
        for i, l in enumerate(lines): d.text((M + w / 2, y0 + i * z * 1.12), l, font=f, fill=255, anchor="mm")
        if sub: d.text((M + w / 2, M + h - z * .36), sub, font=F(GOB, z * subz), fill=255, anchor="mm")
        m = np.asarray(im).astype(np.float32) / 255; n = cv2.GaussianBlur(s.r.random(m.shape).astype(np.float32), (0, 0), 1.6); n = (n - n.min()) / (n.max() - n.min()); big = cv2.GaussianBlur(s.r.random(m.shape).astype(np.float32), (0, 0), 30); big = (big - big.min()) / (big.max() - big.min()); m = cv2.GaussianBlur(m, (0, 0), 1.1) * np.clip((n - .22) * 5.5, .12, 1) * (.72 + .28 * big)
        al = Image.fromarray((m * 255 * a).astype(np.uint8)); o = Image.new("RGBA", al.size, (*col, 0)); o.putalpha(al); o = o.rotate(rot, Image.BICUBIC, expand=True); s.ev.append((s.t, "s", o, (int(cx - o.width / 2), int(cy - o.height / 2)), .1)); s.snd.append((s.t + .06, "stamp", 0)); s.fol.append((s.t + .02, 'stamp', 0, -10.0)); s.t += .16 + gap + .15
    def seal(s, cx, cy, z=54):
        """처음부터 찍혀 있는 작은 홍책사 도장"""
        f = F(SERB, z); im = Image.new("RGBA", (int(z * 2.1), int(z * 2.1)), (*RED, 0)); d = ImageDraw.Draw(im); k = im.width; d.rectangle((3, 3, k - 4, k - 4), outline=(*RED, 225), width=5)
        for i, c in enumerate("홍책사인"): d.text((k * (.28 if i % 2 == 0 else .72), k * (.28 if i < 2 else .72)), c, font=f, fill=(*RED, 225), anchor="mm")
        im = im.rotate(-3, Image.BICUBIC, expand=True); s.base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)
    def cover(s): return s.cov if hasattr(s, 'cov') else max(a for a, k, g, p, l in s.ev if k in 'sp') + .2
    def render(s, t):
        """t 시각의 종이(글자만 있는 흰 판)와 바뀌었는지"""
        im = s.cache.copy() if hasattr(s, "cache") else s.base.copy(); act = False
        for i, (a, k, g, p, l) in enumerate(s.ev):
            if i < getattr(s, "done", 0): continue
            if t < a: break
            u = (t - a) / l
            if u >= 1:
                im.paste(g, p, g)
                if i == getattr(s, "done", 0): s.cache = im.copy(); s.done = i + 1
                act = True; continue
            act = True
            if k == "s":
                z = 1.34 - .34 * u; q = g.resize((int(g.width * z), int(g.height * z)), Image.BILINEAR); q.putalpha(q.getchannel("A").point(lambda v, u=u: int(v * (.35 + .5 * u)))); im.paste(q, (p[0] - (q.width - g.width) // 2, p[1] - (q.height - g.height) // 2), q)
            else:
                c = g.crop((0, 0, max(1, int(g.width * min(1, u + .12))), g.height)); im.paste(c, p, c)
        return im, act
# ---------------------------------------------------------------- 장면
def head(D, title, no, z=112, y=170, sp=10, sub=None, font=SERB):
    while sum(tw(c, F(font, z)) + sp for c in title) > D.w - 190: z -= 2
    D.d.text((84, 62), f"홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(D.d, (D.w / 2, y), title, F(font, z), sp, INK); D.d.line((84, y + 92, D.w - 84, y + 92), fill=INK, width=5); D.d.line((84, y + 102, D.w - 84, y + 102), fill=INK, width=2)
    if sub: D.d.text((D.w / 2, y + 142), sub, font=F(GO, 38), fill=GR, anchor="mm")
    return y + 102
def table(D, y, rows, lw=330, x1=None, z=46, line=(70, 70, 74)):
    """rows: [(이름, 높이)] 이름 칸을 회색으로 칠한 표. 돌려주는 값은 줄마다 가운데 y"""
    x0, x1 = 84, x1 or D.w - 84; out = []; D.d.line((x0, y, x1, y), fill=line, width=3)
    for l, h in rows:
        D.d.rectangle((x0, y + 2, x0 + lw, y + h), fill=(238, 238, 236)); ls = l.split("|")
        for i, q in enumerate(ls): D.d.text((x0 + lw / 2, y + h / 2 + (i - (len(ls) - 1) / 2) * z * 1.25), q, font=F(GOB, z), fill=INK, anchor="mm")
        out.append(y + h / 2); y += h; D.d.line((x0, y, x1, y), fill=line, width=3)
    D.d.line((x0 + lw, out[0] - rows[0][1] / 2, x0 + lw, y), fill=line, width=2); return out, y
def path(D, pts, col, wd=9, dur=.45, gap=.2):
    pts = np.array(pts, np.float32); n = len(pts) - 1; D.fol.append((D.t, 'pen', dur, -22)); k = max(1, n // 12)
    for i in range(0, n, k):
        q = pts[i:i + k + 1]; x0, y0 = q.min(0) - 14; x1, y1 = q.max(0) + 14; im = Image.new("RGBA", (int(x1 - x0), int(y1 - y0)), (*col, 0)); ImageDraw.Draw(im).line([tuple(p - (x0, y0)) for p in q], fill=(*col, 232), width=wd, joint="curve"); D.ev.append((D.t, "h", im, (int(x0), int(y0)), dur / (n / k))); D.t += dur / (n / k)
    D.t += gap
def d14():
    D = Doc(1900, 33); d = D.d; RD = (200, 44, 40); BK = (30, 30, 34); d.text((110, 168), "2", font=F(SERB, 250), fill=BK, anchor="lm"); d.text((300, 130), "2027년", font=F(SER, 62), fill=BK, anchor="lm"); d.text((300, 212), "2월", font=F(SERB, 74), fill=BK, anchor="lm"); d.text((1316, 212), "우리동네 방앗간", font=F(GOB, 46), fill=(70, 110, 84), anchor="rm"); d.line((84, 300, 1316, 300), fill=BK, width=6); ys = {}
    for i, (n, w, red) in enumerate(((2, "화", 0), (3, "수", 0), (4, "목", 0), (5, "금", 0), (6, "토", 1), (7, "일", 1), (8, "월", 1), (9, "화", 1), (10, "수", 0))):
        y = 388 + i * 164; ys[n] = y; c = RD if red else BK; d.text((190, y), str(n), font=F(SERB, 106), fill=c, anchor="mm"); d.text((318, y + 6), w, font=F(GO, 50), fill=c, anchor="mm"); d.line((84, y + 82, 1316, y + 82), fill=(196, 196, 198), width=3)
    d.text((318, ys[7] + 52), "설날", font=F(GO, 30), fill=RD, anchor="mm"); d.text((318, ys[9] + 52), "대체", font=F(GO, 30), fill=RD, anchor="mm"); K = dict(font=MOM, z=118, col=(34, 38, 52), sw=2)
    D.hand(430, ys[2], "병원 10시", **K); D.hand(430, ys[3], "큰 냄비 꺼내기", **K); D.hand(430, ys[4], "장보기", **K); D.hand(430, ys[5], "전 부치기", **K); D.hand(430, ys[6], "애들 옴", **K)
    a = np.linspace(-2.6, 3.95, 40); path(D, [(590 + 205 * math.cos(u) * (1 + .02 * i / 40), ys[6] + 74 * math.sin(u) + 5 * math.sin(u * 2)) for i, u in enumerate(a)], (206, 42, 38), 9, .5, .25); path(D, [(415 + 42 * i, ys[2] + 4 + 9 * math.sin(i * .9)) for i in range(12)], (34, 38, 52), 9, .4, .5); D.hand(430, ys[7], "떡국", **K); D.hand(430, ys[8], "애들 감", **K); D.t += .75; D.cov = D.t - .2
    D.hand(430, ys[10], "병원 10시", **K); return D
def d01():
    D = Doc(2090, 5); y = head(D, "작심삼일 연장 신청서", 1); c, y = table(D, y + 46, [("신청인", 170), ("결심", 170), ("지금까지", 300), ("멈춘 까닭", 170), ("연장 기간", 170)], x1=1216); x = 448
    D.hand(x, c[0], "작년에도 냈던 사람"); D.hand(x, c[1], "운동, 야식 끊기"); D.hand(x, c[2] - 66, "1일 잘함   2일 하긴 함", z=98); D.hand(x, c[2] + 66, "3일 오늘", z=98); D.hand(x, c[3], "추웠음"); D.hand(x, c[4], "3일 더", gap=.25)
    D.d.text((84, 2000), "2027년 1월 3일 일요일   발급  홍책사", font=F(SERB, 50), fill=INK, anchor="lm"); D.seal(1040, 1996)
    D.stamp(690, y + 196, ["연장 승인"], z=150, sub="횟수 제한 없음", rot=-6); D.hand(84, y + 444, "3일씩 122번이면 1년", z=130, sw=2, gap=0); return D
def d02():
    D = Doc(1995, 8); D.d.text((84, 62), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(D.d, (700, 330), "추위 퇴거 통보서", F(SERB, 120), 12, INK); D.d.line((84, 420, 1316, 420), fill=INK, width=5)
    c, y = table(D, 466, [("받는 이", 165), ("머문 곳", 165), ("통보 사유", 300), ("나갈 날", 165), ("보증금", 150)]); x = 448
    D.hand(x, c[0], "추위 귀하"); D.hand(x, c[1], "욕실 바닥, 운전대"); D.hand(x, c[2] - 66, "난방비를 한 번도 안 냄", z=98); D.hand(x, c[2] + 66, "새벽마다 발을 만짐", z=98); D.hand(x, c[3], "2월 4일 입춘까지"); D.hand(x, c[4], "없음", gap=.2)
    D.d.text((84, y + 84), "나갈 때 원래대로 해 놓을 것", font=F(SERB, 52), fill=INK, anchor="lm"); D.stamp(1120, c[4] + 24, ["퇴거"], z=124, rot=-9); D.hand(84, y + 215, "꽃 피워 놓고 가세요.", z=150, sw=2, gap=0); D.d.text((84, 1910), "보내는 이  겨울 버틴 사람", font=F(SERB, 50), fill=INK, anchor="lm"); return D
def d03():
    D = Doc(2105, 11); D.d.text((84, 250), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(D.d, (700, 370), "월급 경유 확인증", F(SERB, 124), 12, INK); D.d.line((84, 462, 1316, 462), fill=INK, width=5); y = 560
    D.d.text((84, y), "2027년 1월 25일 월요일", font=F(SER, 50), fill=INK, anchor="lm"); y += 62; D.d.line((84, y, 1316, y), fill=INK, width=2); y += 78
    for a, b in (("09:00", "통장 도착"), ("09:01", "카드값으로 출발"), ("09:02", "대출 이자로 출발"), ("09:04", "보험료로 출발"), ("09:07", "관리비로 출발"), ("09:11", "잔액 없음")): D.type([(84, y, a, COD, 78, INK, "lm"), (400, y, b, COD, 78, INK, "lm")], gap=.5); y += 118
    D.d.line((84, y - 26, 1316, y - 26), fill=INK, width=2); D.d.text((84, y + 62), "머문 시간", font=F(SERB, 58), fill=INK, anchor="lm"); D.type([(400, y + 62, "11분", COD, 92, INK, "lm")], gap=.25); D.stamp(960, y + 90, ["경유 확인"], z=128, rot=-8); D.hand(84, y + 262, "그래도 얼굴은 봤습니다", z=118, sw=2, gap=0, maxw=1200); D.d.text((84, 2030), "다음 경유 예정  2월 25일", font=F(SER, 48), fill=GR, anchor="lm"); return D
def d04():
    D = Doc(2000, 14); D.ty = 196; D.d.rectangle((0, 0, 1400, 330), fill=(222, 92, 46)); D.d.text((84, 74), "홍책사 서식", font=F(GO, 32), fill=(255, 236, 226), anchor="lm"); spaced(D.d, (700, 196), "방문 안내", F(GOB, 150), 26, (255, 255, 255)); x = 84; y = 440
    for k, v in (("보낸 이", "봄"), ("받는 분", "겨울을 버틴 분"), ("방문 시각", "2월 4일 오전 10시 46분")): D.d.text((x, y), k, font=F(GOB, 50), fill=INK, anchor="lm"); D.hand(370, y, v, font=DAD, z=106, gap=.34); y += 146; D.d.line((84, y - 72, 1316, y - 72), fill=(120, 120, 120), width=2)
    D.d.text((84, y + 14), "못 만난 까닭", font=F(GOB, 50), fill=INK, anchor="lm"); y += 112
    for i, q in enumerate(("집에 안 계심", "바쁘셔서 못 보심", "아직 패딩 입고 계심")):
        D.d.rectangle((92, y - 30, 152, y + 30), outline=INK, width=5); D.d.text((192, y), q, font=F(GO, 62), fill=INK, anchor="lm")
        if i: D.check(92, y)
        y += 106
    D.cov = D.t + .05; D.t += .1; D.d.line((84, y - 20, 1316, y - 20), fill=(120, 120, 120), width=2); D.hand(84, y + 90, "아직 춥죠.", z=150, sw=2, gap=.35); D.hand(84, y + 260, "내일 또 올게요.", z=150, sw=2, gap=0); return D
def d05():
    D = Doc(2000, 17, bg=(255, 255, 255)); d = D.d; d.rectangle((110, 130, 1290, 1120), fill=(255, 255, 255)); D.label = (110, 130, 1290, 1120); d.text((170, 200), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(d, (700, 300), "2026년이 보낸 등기", F(SERB, 96), 8, INK); d.line((170, 372, 1230, 372), fill=INK, width=4); y = 480
    for k, v in (("받는 곳", "우리 집"), ("든 것", "액운 한 상자"), ("무게", "걱정 3킬로"), ("부친 날", "12월 31일 밤")): d.text((170, y), k, font=F(GOB, 50), fill=INK, anchor="lm"); D.hand(450, y, v, z=116, gap=.34); y += 158; d.line((170, y - 78, 1230, y - 78), fill=(130, 130, 130), width=2)
    D.t += .2; D.stamp(700, 1346, ["반 송"], z=300, rot=-10, gap=.5, sub="받는 사람이 거절함", pad=70, subz=.21); D.hand(130, 1716, "이 집은 내일부터", font=DAD, z=136, col=(30, 28, 30), sw=2, gap=.1); D.hand(130, 1866, "복만 받습니다.", font=DAD, z=136, col=(30, 28, 30), sw=2, gap=0); return D
def d06():
    D = Doc(2030, 20, bg=(233, 241, 236)); D.ty = 200; d = D.d
    for i in range(0, 2030, 26): d.line([(x, i + 7 * math.sin(x / 46 + i * .6)) for x in range(0, 1401, 20)], fill=(212, 228, 220), width=2)
    d.rectangle((0, 0, 1400, 176), fill=(46, 104, 88)); d.text((84, 92), "엄마은행", font=F(SONG, 104), fill=(255, 255, 255), anchor="lm"); d.text((1316, 78), "세뱃돈 통장", font=F(GOB, 48), fill=(226, 240, 234), anchor="rm"); d.text((1316, 134), "안방 지점", font=F(GO, 36), fill=(200, 222, 212), anchor="rm"); y = 236
    for x, t, a in ((84, "날짜", "lm"), (420, "내용", "lm"), (1316, "금액", "rm")): d.text((x, y), t, font=F(GOB, 42), fill=(46, 104, 88), anchor=a)
    d.line((84, 276, 1316, 276), fill=(46, 104, 88), width=4); y = 346; R = [("1991.02.15", "세뱃돈 맡김", 12000), ("1993.01.23", "세뱃돈 맡김", 25000), ("1996.02.19", "세뱃돈 맡김", 41000), None, ("1999.02.26", "교복", -145000), ("2001.05.14", "수학여행", -98000), ("2005.02.21", "대학 등록금", -2870000), ("2013.10.19", "결혼식", -8500000), ("2026.12.24", "김장 택배", 0)]; tot = 0
    for r in R:
        if not r: D.t += .45; D.d.line((84, y - 30, 1316, y - 30), fill=(150, 176, 166), width=2); y += 42; continue
        a, b, n = r; tot += n; D.type([(84, y, a, COD, 60, INK, "lm"), (420, y, b, COD, 72, INK, "lm"), (1316, y, "안 받음" if n == 0 else f"{n:,}", COD, 72, INK if n >= 0 else (176, 32, 36), "rm")], gap=.2 if n > 0 else .3); y += 106
    d.line((84, y - 28, 1316, y - 28), fill=(46, 104, 88), width=4); y += 58; d.text((84, y), "남은 돈", font=F(GOB, 60), fill=INK, anchor="lm"); D.t += .15; D.type([(1316, y, f"{tot:,}", COD, 104, (176, 32, 36), "rm")], gap=.3); y += 128; d.text((84, y), "이자", font=F(GOB, 60), fill=INK, anchor="lm"); D.type([(1316, y, "안 받음", COD, 78, INK, "rm")], gap=.45)
    D.tot = tot; d.text((1316, 1985), "홍책사 서식", font=F(GO, 32), fill=(96, 130, 118), anchor="rm"); D.hand(84, y + 190, "안 갚아도 된다.", font=MOM, z=170, col=(30, 40, 92), sw=3, gap=.4); D.hand(84, y + 380, "밥은 먹었니.", font=MOM, z=170, col=(30, 40, 92), sw=3, gap=0); return D
def d07():
    D = Doc(2100, 23); D.d.text((84, 236), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(D.d, (700, 350), "과적 단속 확인서", F(SERB, 124), 12, INK); D.d.line((84, 442, 1316, 442), fill=INK, width=5)
    c, y = table(D, 484, [("차", 150), ("내려갈 때", 150), ("올라갈 때", 150), ("나온 것", 400), ("실은 사람", 150), ("운전자", 150)], lw=300); x = 418
    D.hand(x, c[0], "설 쇠고 올라가는 차"); D.hand(x, c[1], "짐 두 개"); D.hand(x, c[2], "짐 스물세 개"); D.hand(x, c[3] - 120, "김치 세 통, 참기름 두 병", z=94); D.hand(x, c[3], "쌀 한 포대, 무 여섯 개", z=94); D.hand(x, c[3] + 120, "검은 봉지 열한 개(모름)", z=94); D.hand(x, c[4], "엄마"); D.hand(x, c[5], "그만 넣으라고 세 번 말함", z=94, gap=.2)
    D.d.text((84, y + 82), "처분", font=F(SERB, 60), fill=INK, anchor="lm"); D.stamp(1110, y + 130, ["통과"], z=150, rot=-10); D.hand(84, y + 220, "다 먹을 것.", z=128, sw=2, gap=.2); D.hand(84, y + 365, "도착하면 전화할 것.", z=128, sw=2, gap=0); return D
def d08():
    D = Doc(1960, 26); d = D.d; d.rectangle((52, 52, 1348, 1908), outline=(156, 122, 58), width=9); d.rectangle((74, 74, 1326, 1886), outline=(156, 122, 58), width=3); d.text((130, 140), "제 1 호", font=F(SER, 46), fill=INK, anchor="lm"); d.text((1250, 140), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="rm"); spaced(d, (700, 300), "졸업장", F(SONG, 190), 70, INK); d.text((1250, 490), "학부모 과정  12년", font=F(SER, 50), fill=INK, anchor="rm"); d.text((1250, 570), "성명   엄마", font=F(SERB, 64), fill=INK, anchor="rm"); y = 720
    for l in ("위 사람은 열두 해 동안", "아침마다 이름을 세 번 불러 깨웠고", "준비물을 밤 열 시에 들은 날에도", "어떻게든 구해 왔으며", "한 번도 결석하지 않았으므로", "이 졸업장을 드립니다."): D.type([(700, y, l, SERB, 70, INK, "mm")], gap=.52); y += 112
    d.text((700, y + 50), "2027년 2월", font=F(SER, 54), fill=INK, anchor="mm"); d.text((640, y + 160), "자식 일동", font=F(SONG, 92), fill=INK, anchor="mm"); D.stamp(960, y + 160, ["자식", "일동"], z=64, rot=-4, pad=20, font=SERB, gap=.5); D.hand(150, 1742, "내일은 늦잠 주무세요.", font=GIRL, z=128, sw=2, gap=0); return D
def d09():
    D = Doc(1900, 29); d = D.d; G = (34, 118, 84); d.rectangle((0, 0, 1400, 30), fill=G); d.text((84, 90), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(d, (700, 220), "내복약", F(GOB, 170), 60, G); d.line((84, 340, 1316, 340), fill=G, width=6); y = 440
    for k, v, z in (("이름", "결혼 27년차 남편", 108), ("약", "고맙다는 말", 124), ("먹는 법", "하루 한 번, 저녁 먹고", 108), ("주의", "몰아서 하면 안 들음", 108), ("부작용", "듣는 사람이 놀람", 108)): d.text((84, y), k, font=F(GOB, 54), fill=G, anchor="lm"); D.hand(340, y, v, font=NEAT, z=z, sw=2, gap=.34); y += 158; d.line((84, y - 79, 1316, y - 79), fill=(150, 190, 172), width=3)
    d.text((84, y + 30), "2월 14일   지은 사람  아내", font=F(GOB, 54), fill=INK, anchor="lm"); D.stamp(1120, y + 60, ["조제", "완료"], shape="round", z=84, rot=-8, gap=.45); D.hand(84, y + 230, "초콜릿은", font=NEAT, z=158, sw=3, gap=.1); D.hand(84, y + 400, "약 다 먹으면 줄게요.", font=NEAT, z=158, sw=3, gap=0); return D
def d10():
    D = Doc(2010, 32); D.d.text((700, 70), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="mm"); spaced(D.d, (700, 200), "더위 매매 계약서", F(SERB, 120), 12, INK); D.d.line((84, 292, 1316, 292), fill=INK, width=5)
    c, y = table(D, 336, [("파는 사람", 170), ("사는 사람", 170), ("물건", 300), ("값", 160)]); x = 448; D.hand(x, c[0], "이걸 보낸 사람"); D.hand(x, c[1], "방금 이걸 연 사람"); D.hand(x, c[2] - 66, "2027년 여름 더위 전부", z=98); D.hand(x, c[2] + 66, "(열대야 포함)", z=98); D.hand(x, c[3], "0원", gap=.2)
    D.d.text((84, y + 90), "특약", font=F(SERB, 60), fill=INK, anchor="lm"); D.hand(84, y + 210, "1. 읽었으면 산 것으로 본다.", z=112, sw=2); D.hand(84, y + 346, "2. 무르기 없음.", z=112, sw=2, gap=.3); D.stamp(1100, y + 410, ["계약", "성립"], shape="round", z=100, rot=-8, gap=.45); D.hand(84, y + 510, "억울하면", z=132, sw=2, gap=.12); D.hand(84, y + 660, "다른 사람에게 파세요.", z=132, sw=2, gap=0); D.d.text((84, 1930), "2027년 2월 21일 정월대보름, 더위팔기 풍속에 따름", font=F(SER, 50), fill=INK, anchor="lm"); return D
def d11():
    D = Doc(2000, 35); y = head(D, "1학년 인수인계서", 8, z=118); c, y = table(D, y + 46, [("넘기는 사람", 160), ("받는 곳", 160), ("물건", 160), ("쓰는 법", 420), ("돌려받는 때", 160)], lw=320); x = 436
    D.hand(x, c[0], "엄마"); D.hand(x, c[1], "1학년 3반"); D.hand(x, c[2], "아이 한 명"); D.hand(x, c[3] - 126, "이름은 두 번 불러야 대답함", z=92); D.hand(x, c[3], "당근은 절대 안 먹음", z=92); D.hand(x, c[3] + 126, "졸리면 귀를 만짐", z=92); D.hand(x, c[4], "오늘 오후 한 시", gap=.3)
    D.d.text((84, y + 86), "넘긴 사람 상태", font=F(SERB, 56), fill=INK, anchor="lm"); D.hand(84, y + 220, "교문 앞에서", z=134, sw=2, gap=.1); D.hand(84, y + 370, "40분째 서 있음", z=134, sw=2, gap=0); D.stamp(1090, y + 300, ["인계", "완료"], z=92, rot=-8, gap=0, pad=34); return D
def d12():
    D = Doc(1960, 38); D.d.text((84, 214), "홍책사 서식", font=F(GO, 32), fill=GR, anchor="lm"); spaced(D.d, (700, 330), "일요일 연장 신청서", F(SERB, 118), 10, INK); D.d.line((84, 422, 1316, 422), fill=INK, width=5)
    c, y = table(D, 466, [("신청인", 165), ("내는 곳", 165), ("까닭", 290), ("더 쓸 시간", 165)]); x = 448; D.hand(x, c[0], "내일 출근하는 사람"); D.hand(x, c[1], "월요일 귀하"); D.hand(x, c[2] - 64, "누워만 있다 끝남", z=98); D.hand(x, c[2] + 64, "토요일은 기억이 안 남", z=98); D.hand(x, c[3], "딱 하루만", gap=.35)
    D.stamp(700, y + 176, ["반려"], z=170, rot=-8, gap=.5); D.hand(84, y + 372, "벌써 출발했어요.", font=NEAT, z=144, col=(150, 26, 30), sw=2, gap=.15); D.hand(84, y + 524, "먼저 주무세요.", font=NEAT, z=144, col=(150, 26, 30), sw=2, gap=.25); D.hand(860, y + 640, "월요일 드림", font=NEAT, z=104, col=(150, 26, 30), sw=2, gap=0); return D
def d13():
    D = Doc(1965, 41); y = head(D, "분실 신고서", 7, z=116, sp=20, y=182); c, y = table(D, y + 46, [("잃어버린 것", 170), ("있던 곳", 170), ("마지막으로|본 때", 290), ("피해", 170)], lw=350); x = 466; D.hand(x, c[0], "2월 29일, 30일"); D.hand(x, c[1], "달력 맨 아랫줄"); D.hand(x, c[2] - 64, "29일은 2024년", z=98); D.hand(x, c[2] + 64, "30일은 본 적 없음", z=98); D.hand(x, c[3], "카드값이 이틀 먼저 옴", z=98, gap=.35)
    D.stamp(1000, y + 180, ["신고 취하"], z=124, rot=-7, gap=.5); D.d.text((84, y + 110), "취하 사유", font=F(SERB, 58), fill=INK, anchor="lm"); D.hand(84, y + 390, "이틀 덜 일하고", z=140, sw=2, gap=.12); D.hand(84, y + 546, "월급은 그대로였음.", z=140, sw=2, gap=0); D.d.text((84, 1880), "2027년 2월 28일   신고인  한 달 버틴 사람", font=F(SER, 46), fill=INK, anchor="lm"); return D
# 사진, 종이 네 모서리(%: 왼위, 오른위, 오른아래, 왼아래), 화면 가운데와 폭(%), 기울기, 그림자 영상, 위아래 늘림(px), 음악
S = dict(
 D01=dict(f=d01, ph="7019320", q=((.6, 37.2), (58.8, 36.7), (60.4, 92), (1.9, 92.9)), c=(36, 58), w=72, sh=("v8516628", .14, 3), m="A"),
 D02=dict(f=d02, ph="8534046", q=((6.3, 15.4), (90.8, 17.3), (90.4, 96), (4.2, 95.4)), c=(47.8, 47.5), w=91, ext=260, m="C"),
 D03=dict(f=d03, ph="8489930", q=((26.6, 29.9), (72.7, 30.2), (72.6, 76.3), (26.5, 76.2)), c=(49, 53), w=59, sh=("v8516628", .2, 0), m="A"),
 D04=dict(f=d04, ph="7965167", q=((9.8, 10.2), (89.6, 10.2), (90, 88.3), (10.6, 88.2)), c=(50, 50), w=83.4, ext=60, m="C"),
 D05=dict(f=d05, ph="7966689", q=((17.5, 19.9), (80.5, 20.2), (80.7, 80.2), (17.6, 80.1)), c=(49.5, 54), w=73, sh=("v8516628", .15, 4), m="B", kraft=1),
 D06=dict(f=d06, ph="4207707", q=((23.4, 30.2), (89.4, 29.9), (90.4, 92.9), (22.6, 92.8)), c=(56.5, 56), w=74, sh=("v8516628", .22, 2), m="C"),
 D07=dict(f=d07, ph="8489923", q=((26.6, 24.2), (74.8, 24.2), (75.3, 74), (27, 74.5)), c=(51, 53.5), w=60, sh=("v8516628", .15, 6), m="A"),
 D08=dict(f=d08, ph="8532969", q=((27.8, 16.6), (78.4, 16.5), (79.4, 64.6), (25.9, 64.8)), c=(52.7, 43), w=64, sh=("v8516628", .18, 1), m="C"),
 D09=dict(f=d09, ph="6203553", q=((23.8, 22), (78.2, 22.3), (78.8, 73.8), (23.7, 73.8)), c=(51, 48), w=64, m="B"),
 D10=dict(f=d10, ph="7965049", q=((30.8, 21.3), (83.6, 26.8), (70.6, 80), (16.6, 75.1)), c=(50, 53), w=74, rot=-7.2, m="A"),
 D12=dict(f=d12, ph="6192334", q=((47.2, 17.5), (78.6, 17.5), (78.9, 84.5), (46.9, 84.5)), c=(62.9, 50), w=37, m="C"),
 D13=dict(f=d13, ph="4207708", q=((9.9, 45.5), (54, 31.8), (86, 73.3), (39.3, 88.5)), c=(47, 62), w=66, rot=19, ext=260, m="A"),
 D14=dict(f=d14, ph="6203553", q=((23.8, 22), (78.2, 22.3), (78.8, 73.8), (23.7, 73.8)), c=(51, 47), w=62, m="B", cap="엄마 부엌에 걸려 있던 달력", hold=2.1),
 D11=dict(f=d11, ph="5905613", q=((38.3, 25.4), (88.6, 25.4), (88.6, 75.3), (37.9, 75.3)), c=(60.5, 51), w=66, sh=("v9350521", .22, 0), m="B"))
PRE, MU, PRN = {'D02': 1, 'D03': 3, 'D05': 1, 'D06': 5, 'D07': 3, 'D11': 1, 'D12': 1, 'D13': 1, 'D14': 3}, {'D12': None, 'D02': None, 'D03': 'still', 'D05': None, 'D06': 'warm', 'D07': 'warm', 'D13': 'still', 'D11': 'warm', 'D14': 'still'}, {'D06': 'dot', 'D03': 'rcp'}
_init = Doc.__init__
def scene(k):
    c = S[k]; Doc.__init__ = lambda s, *a, **kw: (_init(s, *a, **kw), setattr(s, 'pre', PRE.get(k, 0)), setattr(s, 'prn', PRN.get(k, 'rcp')))[0]; b = cv2.cvtColor(cv2.imread(str(H0 / f"ph/{c['ph']}.jpg")), cv2.COLOR_BGR2RGB).astype(np.float32); ph, pw = b.shape[:2]; e = c.get("ext", 0)
    if e: b = cv2.copyMakeBorder(b, e, e, 0, 0, cv2.BORDER_REFLECT_101)
    D = c["f"](); D.T = math.ceil((D.t + c.get("hold", 1.9)) * FPS) / FPS; cw = c["w"] / 100 * pw; sc = W / cw; cx, cy = c["c"][0] / 100 * pw, c["c"][1] / 100 * ph + e; ww, wh = int(W * 1.1), int(H * 1.1); a = math.radians(c.get("rot", 0)); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) * sc; A = np.zeros((2, 3)); A[:, :2] = R; A[:, 2] = np.array([ww / 2, wh / 2]) - R @ np.array([cx, cy]); A3 = np.vstack([A, [0, 0, 1]])
    bg = cv2.warpAffine(b, A, (ww, wh), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); q = np.float32([[x / 100 * pw, y / 100 * ph + e] for x, y in c["q"]]); q = cv2.perspectiveTransform(q[None], A3)[0]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [D.w, 0], [D.w, D.h], [0, D.h]]), q.astype(np.float32)); return c, D, np.clip(bg, 0, 255), M, (ww, wh)
def comp(c, D, bg, M, sz, im):
    a = np.asarray(im).astype(np.float32) / 255; p = cv2.warpPerspective(a, M, sz, flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); p = cv2.GaussianBlur(p, (0, 0), .55)
    if c.get("kraft"):
        m = np.zeros((D.h, D.w), np.float32); x0, y0, x1, y1 = D.label; m[y0:y1, x0:x1] = 1; m = cv2.warpPerspective(m, M, sz, flags=cv2.INTER_AREA)[..., None]; sd = cv2.GaussianBlur(cv2.warpAffine(m[..., 0], np.float32([[1, 0, 4], [0, 1, 7]]), sz), (0, 0), 7)[..., None]; t = cv2.GaussianBlur(bg, (0, 0), 1).mean(2, keepdims=True); pap = 236 + (t - cv2.GaussianBlur(t, (0, 0), 40)[..., None]) * .35; return (bg * (1 - sd * .38 * (1 - m))) * (1 - m) * p + pap * m * p * np.array([1, .99, .965], np.float32)
    return bg * p
def frames(k, ts=None):
    c, D, bg, M, sz = scene(k); ww, wh = sz; r = np.random.default_rng(4); ph = r.random(6) * 6.28; cur = None; sh = None
    if c.get("sh"):
        v, st, off = c["sh"]; cap = cv2.VideoCapture(str(H0 / f"ph/{v}.mp4")); fr = []; n = 0
        while True:
            ok, f = cap.read()
            if not ok: break
            n += 1; fr.append(cv2.GaussianBlur(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (135, 240), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 3.2))
        fr = np.stack(fr); hi = np.percentile(fr, 92); lo = np.percentile(fr, 5); fr = np.clip((fr - lo) / (hi - lo), 0, 1); sh = (1 - st) + st * fr; sh = np.concatenate([sh, sh[::-1]])
    TP = cv2.perspectiveTransform(np.float32([[[D.w / 2, D.ty]]]), M)[0][0]
    QP = cv2.perspectiveTransform(np.float32([[[84, 300], [D.w - 84, 300]]]), M)[0]; zi = min(.30, .965 * W / np.linalg.norm(QP[1] - QP[0]) - 1)  # 첫 장면에서 글자가 잘리지 않을 만큼만 당긴다
    top = wh / 2 - c['c'][1] / 100 * cv2.imread(str(H0 / f"ph/{c['ph']}.jpg")).shape[0] * W / (c['w'] / 100 * cv2.imread(str(H0 / f"ph/{c['ph']}.jpg")).shape[1]); lim = -1e9 if c.get('rot') else min(0, max(top, wh / 2 - H / 2 / 1.03) - wh / 2 + H / 2 / (1 + zi) / .985)  # 사진 위쪽 밖은 비추지 않는다
    stamps = [a for a, k2, _ in D.snd if k2 == "stamp"]; noise = [r.normal(0, 2.1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    for i, t in (enumerate(np.arange(int(D.T * FPS)) / FPS) if ts is None else enumerate(ts)):
        t = D.T if t < 0 else t; im, act = D.render(t)
        if cur is None or act: cur = comp(c, D, bg, M, sz, im)
        z = .985 + .045 * (t / D.T); dx = 3.2 * math.sin(t * .9 + ph[0]) + 2 * math.sin(t * 2.1 + ph[1]); dy = 3 * math.sin(t * .8 + ph[2]) + 1.8 * math.sin(t * 1.9 + ph[3]); ro = .12 * math.sin(t * .7 + ph[4])
        u = min(1, t / 1.15); u = 1 - (1 - u) ** 3; zo = 1 + zi * (1 - u); z *= zo; tx, ty = TP; fx, fy = (tx - ww / 2) * .9, max((ty - wh / 2) * .55, lim); dx -= fx * (1 - u) * zo; dy -= fy * (1 - u) * zo
        for s in stamps:
            if 0 <= t - s < .28: dy += 9 * math.exp(-(t - s) * 16) * math.cos((t - s) * 70); z += .006 * math.exp(-(t - s) * 14)
        A = cv2.getRotationMatrix2D((ww / 2, wh / 2), ro, z); A[:, 2] += np.array([W / 2 - ww / 2 + dx, H / 2 - wh / 2 + dy]); f = cv2.warpAffine(cur, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        if sh is not None: g = cv2.resize(sh[int(i + c["sh"][2] * 30) % len(sh)], (W, H), interpolation=cv2.INTER_CUBIC); f = f * g[..., None]
        f = f + cv2.resize(noise[i % 6], (W, H))[..., None]; f = np.clip(f, 0, 255).astype(np.uint8)
        if c.get('cap'): q = Image.fromarray(f); dd = ImageDraw.Draw(q); ft = ImageFont.truetype('/home/claude/wk3/font/Pretendard-SemiBold.otf', 58); dd.text((W / 2, 178), c['cap'], font=ft, fill=(44, 42, 40), anchor='mm'); f = np.asarray(q)
        yield t, D, f
def sound(k, D):
    import sys as _s; _s.path.insert(0, '/home/claude/wk5'); import aud
    st = [t for t, kd, _, _ in D.fol if kd == 'stamp']; pens = [t for t, kd, _, _ in D.fol if kd == 'pen']; P = (st[0] if st else (pens[0] if k == 'D06' else pens[-1])); p = H0 / f"tmp/{k}.wav"; aud.mix(D.T, [(0.0, 'paper', .6, -27)] + D.fol, aud.cue(MU[k], D.T, P) if MU[k] else None, mdb=-32, room=-52 if MU[k] is None else -58, lufs=-18 if MU[k] is None else -16, out=p); return p
if __name__ == "__main__":
    ks = sys.argv[2:] or list(S)
    if sys.argv[1] == "still":
        o = Image.new("RGB", (len(ks) * 548, 974), "white")
        for i, k in enumerate(ks):
            for t, D, f in frames(k, [-1]): o.paste(Image.fromarray(f).resize((540, 960), Image.LANCZOS), (i * 548, 7)); print(k, "길이", round(D.T, 1), getattr(D, "tot", ""))
        o.save(H0 / "still.jpg", quality=93)
    else:
        for k in ks:
            D = scene(k)[1]; w = sound(k, D); out = H0 / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(w), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE); last = None
            for t, D, f in frames(k): p.stdin.write(f.tobytes()); last = f
            p.stdin.close(); p.wait(); D2 = scene(k)[1]; [Image.fromarray(f).save(H0 / f"pub/{k}.jpg", quality=93) for _, _, f in frames(k, [D2.cover()])]; Image.fromarray(last).save(H0 / f"tmp/{k}_end.jpg", quality=93); print("OK", k, D.T, flush=True)
