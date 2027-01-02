"""돈 소식('내 돈에 생긴 일') 화면. 경제 신문처럼 보이게 한다. news.py가 corner "돈"이면 이것을 쓴다.
배경: 촬영 영상을 남색 한 색조로 눌러 편마다 같은 결을 낸다. 마지막 대목은 계정 대문과 같은 그림(brand_money/ridge.jpg)이다.
글: 제목은 명조(NotoSerifKR-Black), 나머지는 Pretendard. 강조는 금색 하나.
표: 종이 위에 굵은 머리줄 하나. 꼴은 넷이다.
  bars  길이가 수에 비례하는 막대   [이름, 적을 값, 수, "hot" 또는 ""]
  rows  줄 글                        [번호 또는 "", 이름, 덧말, 값, "hot" 또는 ""]
  line  실제 값으로 그린 선          {"title", "line": series 이름, "span": [처음, 끝], "par": 본전 값(없어도 됨), "dots": [[날짜, 적을 말], ...]}   값은 series/이름.csv. 어림한 점은 넣지 않는다
  big   숫자 하나를 크게             {"title", "big": "+22.9%", "note": "아래 한 줄"}
수가 하나뿐이면 막대 하나로 그리지 말고 big을 쓴다. 오르내린 모양이 이야기면 line을 쓴다."""
import datetime as D, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import news
from news import H, L, R, W, HH, FPS, PY, F, tw, fit, ease, layer, pre, timing, gap, GR, WH
from series import load
PAP, INK, RULE, NV, GO, TINT, SUB = (246, 242, 232), (20, 24, 50), (205, 201, 194), (40, 54, 138), (244, 192, 72), (208, 214, 240), (104, 106, 126)
def SF(z): return ImageFont.truetype(str(H / "font" / "NotoSerifKR-Black.ttf"), z)
def sfit(s, z, mw, lo=60):
    while z > lo and tw(s, SF(z)) > mw: z -= 2
    return z
# 밝기를 남색 먹, 남색, 안개색으로 옮기는 표
_x = np.arange(256) / 255.0; _k = np.clip((_x - .04) / .92, 0, 1) ** 1.12
GRADE = np.stack([np.interp(_k, [0, .32, .70, 1], c) for c in ([7, 34, 112, 226], [9, 42, 124, 224], [26, 92, 186, 236])], 1).astype(np.float32)
def shade(im, y0, y1, pad=26, a=.42):
    """종이 아래에 옅은 그늘을 깔아 배경에서 떼어 낸다"""
    m = np.zeros((HH, W), np.float32); m[y0 + 10:y1 + 14, L - 2:R + 2] = a; return cv2.GaussianBlur(m, (0, 0), pad)[..., None]
LOW = np.interp(np.arange(HH), [1110, 1205, 1450, 1600], [1, .46, .46, .86]).astype(np.float32)[:, None, None]
class Won(news.S):
    def __init__(s, e, who):
        s.e = e; s.P, s.T = timing(e, who); s.N = int(s.T * FPS); s.I = e["items"] + [e["end"]]; s.vc = {}; s.head = []; s.cap = []; s.pan = []; s.sh = []
        y = np.arange(HH, dtype=np.float32)[:, None, None]; x = np.arange(W, dtype=np.float32)[None, :, None]
        s.g = .96 - .50 * np.clip((760 - y) / 480, 0, 1) - .46 * np.clip((y - 1130) / 420, 0, 1) - .16 * ((x - W / 2) / (W / 2)) ** 2
        rng = np.random.default_rng(5); s.gr = [cv2.resize(rng.normal(0, 1.8, (HH // 2, W // 2)).astype(np.float32), (W, HH))[..., None] for _ in range(4)]
        sym = Image.open(H / "brand_money" / "symbol.png").crop((60, 130, 560, 440)); sym = sym.resize((88, int(88 * sym.height / sym.width)), Image.LANCZOS)
        im, d = layer(140); im.paste(sym, (L - 4, 54 - sym.height // 2), sym); d.text((L + 100, 55), e["tag"], font=F("E", 42), fill=PAP, anchor="lm"); w = tw(e["tag"], F("E", 42)); d.rectangle((L + 100 + w + 20, 36, L + 100 + w + 22, 74), fill=(150, 158, 196)); d.text((L + 100 + w + 42, 55), e["day"], font=F("S", 38), fill=(198, 204, 228), anchor="lm"); s.top = pre(im)
        for i, p in enumerate(s.I):
            im, d = layer(330); z = min(sfit(t, 122, R - L) for t in p["head"]); yy = z // 2 + 10
            for t in p["head"]:
                m = p.get("mark", ""); xx = L - 2
                for k, part in enumerate(t.split(m) if m and m in t else [t]):
                    if k: d.text((xx, yy), m, font=SF(z), fill=GO, anchor="lm"); xx += tw(m, SF(z))
                    d.text((xx, yy), part, font=SF(z), fill=PAP, anchor="lm"); xx += tw(part, SF(z))
                yy += int(z * 1.27)
            s.head.append(pre(im)); C = []
            for c in p["cap"]:
                im, d = layer(200); d.rectangle((L, 20, L + 7, 20 + 74 * len(c) - 10), fill=GO)
                for k, l in enumerate(c): d.text((L + 32, 54 + 74 * k), l, font=F("B", 56), fill=WH, anchor="lm")
                C.append(pre(im))
            s.cap.append(C); pn = [s.panel(q) for q in p.get("panel", [])]; s.pan.append((pn, [pre(Image.new("RGBA", (W, 60)))] if not p.get("src") else [s.line("자료 " + q) for q in p["src"]])); s.sh.append([shade(None, PY, PY + q.h) for q in pn]);
            if p.get("foot"):
                im, d = layer(190)
                for k, q in enumerate(p["foot"]): d.text((L, 40 + 84 * k), q, font=F("B", 56 if k == 0 else 42), fill=GO if k == 0 else (206, 211, 232), anchor="lm")
                s.foot = pre(im)
        rd = cv2.cvtColor(cv2.imread(str(H / "brand_money" / "ridge.jpg")), cv2.COLOR_BGR2RGB); s.rd = rd
    def panel(s, q):
        if "cap" in q: o = Cap(s, q)
        else: o = dict(line=Line, big=Big, rows=Rows, bars=Rows)[next(k for k in ("line", "big", "rows", "bars") if k in q)](q)
        return o
    def line(s, t): im, d = layer(60); d.text((L, 30), t, font=F("S", fit(t, "S", 32, R - L, 24)), fill=(196, 201, 222), anchor="lm"); return pre(im)
    def bg(s, v, t, z):
        f = news.S.bg(s, v, t, z).astype(np.uint8); g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); return GRADE[g] * .80 + f.astype(np.float32) * .20
    def ridge(s, t):
        """대문 그림을 천천히 밀고 당긴다"""
        z = 1.0 + .012 * t; cw, ch = W / z, HH / z; x = (s.rd.shape[1] - cw) * min(1, .15 + .09 * t); y = (s.rd.shape[0] - ch) * .5; m = np.float32([[z, 0, -x * z], [0, z, -y * z]]); return cv2.warpAffine(s.rd, m, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    def frame(s, t):
        G = gap(s.e); i = max(0, sum(t >= p[0] - G * .6 for p in s.P) - 1); st, cu, en = s.P[i]; p = s.I[i]; j = max(0, sum(t >= c - .04 for c in cu) - 1); C = s.cuts(i); b = max(0, sum(t >= c for c in C) - 1); u = t - C[b]; last = i == len(s.I) - 1
        def back(ii, bb, tt):
            if ii == len(s.I) - 1: return s.ridge(tt - s.cuts(ii)[0]) * (.94 - .30 * np.clip((620 - np.arange(HH, dtype=np.float32)[:, None, None]) / 620, 0, 1))
            q = s.I[ii]; uu = tt - s.cuts(ii)[bb]; return s.bg(q["bg"][bb], uu + .3, 1.02 + .028 * uu) * s.g * q.get("lum", 1)
        f = back(i, b, t)
        if t > .3 and u < .28:  # 앞 장면에서 부드럽게 넘어온다
            a = float(ease(u / .28)); ii, bb = (i, b - 1) if b else (i - 1, len(s.cuts(i - 1)) - 1)
            if ii >= 0: f = back(ii, bb, t) * (1 - a) + f * a
        if not last: f = f * LOW  # 자료 줄과 자막 뒤를 눌러 밝은 배경에서도 읽히게 한다
        f = f + s.gr[int(t * FPS) % 4]; s.put(f, s.top, 222); w = R - L; f[322:325, L:R] = f[322:325, L:R] * .55 + 60; f[321:326, L:L + int(w * min(1, t / s.P[-1][2]))] = GO
        k = 1.0 if i == 0 else float(ease((t - C[0]) / .30)); s.put(f, s.head[i], 360 + 14 * (1 - k), k); pn, sr = s.pan[i]
        if pn:
            g = min(j, len(pn) - 1); a0 = (st if g == 0 else cu[g]) - .06; same = g > 0 and s.e["items"][i]["panel"][g].get("title") == s.e["items"][i]["panel"][g - 1].get("title"); v = 1.0 if (i == 0 and g == 0) or same else float(ease((t - a0) / .26)); pv = pn[g]
            if v < 1 and g: f[:] = f * (1 - s.sh[i][g - 1] * (1 - v)); pn[g - 1].put(s, f, PY, 9, 1 - v)
            f[:] = f * (1 - s.sh[i][g] * v); pv.put(s, f, PY + 10 * (1 - v), 9 if (same or not (i or g)) and pv.kind != "line" else (t - a0 + (.0 if i or g else .5)), v)
        if last: s.put(f, s.foot, 730, k)
        a = 1.0 if (i == 0 and j == 0) else float(np.clip((t - cu[j] + .04) / .12, 0, 1)); s.put(f, s.cap[i][j], 1284, a); s.put(f, sr[min(j, len(sr) - 1)], 1222); return np.clip(f, 0, 255).astype(np.uint8)
def sheet(h, title):
    """종이 한 장. 위에 굵은 머리줄, 그 아래 흐린 제목"""
    im, d = layer(h); d.rectangle((L, 0, R, h), fill=PAP + (255,)); d.rectangle((L, 0, R, 7), fill=NV); d.text((L + 30, 50), title, font=F("B", fit(title, "B", 40, R - L - 60)), fill=SUB, anchor="lm"); return im, d
def two(im, xy, t, z, x1):
    """막대 위에 걸친 글자는 막대 안쪽만 밝게 한다"""
    ImageDraw.Draw(im).text(xy, t, font=z, fill=INK, anchor="lm")
    if x1 > xy[0]: m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, t, font=z, fill=255, anchor="lm"); m.paste(0, (x1, 0, im.width, im.height)); im.paste(PAP + (255,), (0, 0, im.width, im.height), m)
def grow(t, u):
    """수가 올라가다가 마지막에는 자료에 적은 글자 그대로"""
    m = re.search(r"\d[\d,]*\.?\d*", t)
    if u >= 1 or not m: return t
    n = m.group(); v = float(n.replace(",", "")) * u; return t[:m.start()] + (f"{v:,.{len(n.split('.')[1])}f}" if "." in n else f"{int(v):,}") + t[m.end():]
class Cap:
    kind = "cap"
    def __init__(s, S_, q): s.o = news.S.panel(S_, q); s.h = s.o[0][1][0].shape[0] - 120
    def put(s, S_, f, y, t, a): S_.put(f, s.o[0][1], y, a)
class Rows:
    kind = "rows"
    def __init__(s, q):
        s.q = q; s.g = q.get("rows") or q["bars"]; s.bar = "bars" in q; n = len(s.g); s.r = 120 if n < 4 else 104; s.h = 88 + s.r * n + 10; im, d = sheet(s.h, q["title"]); s.top = max((r[2] for r in s.g), default=1) if s.bar else 1
        for k in range(1, n): d.line((L + 30, 88 + s.r * k, R - 30, 88 + s.r * k), fill=RULE, width=2)
        s.base = pre(im); s.mem = {}
    def put(s, S_, f, y, t, a):
        u = tuple(round(float(ease((t - .10 * k) / .55)) * 20) / 20 for k in range(len(s.g)))
        if u not in s.mem:
            if len(s.mem) > 60: s.mem.clear()
            im, d = layer(s.h)
            for k, r in enumerate(s.g):
                y0 = 88 + s.r * k; m = y0 + s.r // 2; hot = r[-1] == "hot" or (s.bar and len(r) == 3 and k == 0)
                if s.bar:
                    d.rectangle((L + 30, y0 + 15, L + 30 + max(6, int((R - L - 60) * r[2] / s.top * u[k])), y0 + s.r - 15), fill=NV if hot else (222, 220, 214)); x1 = L + 30 + int((R - L - 60) * r[2] / s.top * u[k]); v = grow(r[1], u[k]); two(im, (L + 54, m), r[0], F("B", 54), x1 if hot else 0); vin = hot and x1 > R - 52 - tw(r[1], F("K", 60)) * .35; d.text((R - 52, m), v, font=F("K", 60), fill=PAP if vin else (NV if hot else INK), anchor="rm")
                else:
                    al = u[k]
                    if hot: d.rectangle((L + 30, y0 + 13, L + 30 + int((R - L - 60) * al), y0 + s.r - 13), fill=TINT)
                    c = lambda q_: tuple(int(PAP[z] * (1 - al) + q_[z] * al) for z in range(3)) if not hot else q_
                    x = L + 54
                    if str(r[0]): d.text((L + 44, m), str(r[0]), font=SF(62), fill=c(NV), anchor="lm"); x = L + 112
                    fz = fit(r[1], "B", 54, R - 54 - x - (tw(r[3], F("K", 60)) + 30 if r[3] else 0) - (tw(r[2], F("S", 38)) + 20 if r[2] else 0), 40); d.text((x, m), r[1], font=F("B", fz), fill=c(INK), anchor="lm"); d.text((x + tw(r[1], F("B", fz)) + 18, m + 3), r[2], font=F("S", 38), fill=c(SUB), anchor="lm"); d.text((R - 52, m), r[3], font=F("K", 60), fill=c(NV if hot else INK), anchor="rm")
            s.mem[u] = pre(im)
        S_.put(f, s.base, y, a); S_.put(f, s.mem[u], y, a)
class Big:
    kind = "big"
    def __init__(s, q): s.q = q; s.h = 430; s.base = pre(sheet(s.h, q["title"])[0]); s.mem = {}; s.z = fit(q["big"], "K", 218, R - L - 90)
    def put(s, S_, f, y, t, a):
        u = round(float(ease(t / .9)) * 40) / 40
        if u not in s.mem: im, d = layer(s.h); d.text((L + 42, 216), grow(s.q["big"], u), font=F("K", s.z), fill=NV, anchor="lm"); d.text((L + 48, 364), s.q.get("note", ""), font=F("B", fit(s.q.get("note", ""), "B", 50, R - L - 96)), fill=INK, anchor="lm"); s.mem[u] = pre(im)
        S_.put(f, s.base, y, a); S_.put(f, s.mem[u], y, a)
class Line:
    kind = "line"
    def __init__(s, q):
        s.h = 500; o = lambda a: D.date.fromisoformat(a).toordinal(); d = [(o(a), v) for a, v in load(q["line"]) if q["span"][0] <= a <= q["span"][1]]; X = np.array([a for a, _ in d], float); Y = np.array([v for _, v in d]); hi = max(Y.max(), q.get("par", 0)); lo = 0 if Y.min() < hi * .4 else Y.min() - (hi - Y.min()) * .18
        x0, x1, y0, y1 = L + 40, R - 46, 158, s.h - 74; s.px = lambda v: x0 + (v - X[0]) / (X[-1] - X[0]) * (x1 - x0); s.py = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0); im, dr = sheet(s.h, q["title"]); dr.line((x0, y1, x1, y1), fill=(150, 150, 164), width=3)
        for k in (0, 1): t_ = str(D.date.fromordinal(int(X[-k])).year) + "년"; dr.text((x0 if k == 0 else x1, s.h - 40), t_, font=F("S", 34), fill=SUB, anchor="lm" if k == 0 else "rm")
        if q.get("par"):
            yy = s.py(q["par"]); [dr.line((x, yy, min(x + 16, x1), yy), fill=(170, 166, 160), width=3) for x in range(int(x0), int(x1), 28)]; dr.text(((x0 + x1) / 2, yy - 26), "본전", font=F("S", 34), fill=SUB, anchor="mm")
        s.base = pre(im); Q = 3; gx = np.linspace(X[0], X[-1], int((x1 - x0) * Q)); gy = np.interp(gx, X, Y); big = np.zeros((s.h * Q, W * Q), np.uint8); pts = np.stack([np.array([s.px(v) for v in gx]) * Q, np.array([s.py(v) for v in gy]) * Q], 1); cv2.polylines(big, [np.int32(pts)], False, 255, 6 * Q, cv2.LINE_AA); ln = cv2.resize(big, (W, s.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        fl = np.zeros((s.h * Q, W * Q), np.uint8); cv2.fillPoly(fl, [np.int32(np.vstack([pts, [[x1 * Q, y1 * Q], [x0 * Q, y1 * Q]]]))], 255); fa = cv2.resize(fl, (W, s.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * .55; al = ln + fa * (1 - ln); col = (np.array(NV, np.float32) * ln[..., None] + np.array(TINT, np.float32) * (fa * (1 - ln))[..., None]); s.ln = (col, al[..., None]); s.x0, s.x1 = x0, x1; s.gx, s.gy = gx, gy; s.D = []
        for a, t_ in q.get("dots", []):
            v = float(np.interp(o(a), X, Y)); cx, cy = s.px(o(a)), s.py(v); m, dd = layer(s.h); S4 = 4; b = Image.new("RGBA", (64 * S4,) * 2, (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.ellipse((8 * S4, 8 * S4, 56 * S4, 56 * S4), fill=PAP + (255,)); bd.ellipse((15 * S4, 15 * S4, 49 * S4, 49 * S4), fill=GO + (255,)); b = b.resize((64, 64), Image.LANCZOS); m.paste(b, (int(cx) - 32, int(cy) - 32), b); wt = tw(t_, F("K", 46)); low = cy > (y0 + y1) / 2; right = cx + 40 + wt < R - 20; tx = cx + 36 if right else cx - 36; ty = cy + 4 if low else cy - 30; tx = tx - 8 if not low and not right else tx; dd.text((tx, min(ty, y1 - 34)), t_, font=F("K", 46), fill=INK, anchor="lm" if right else "rm"); s.D.append((cx, pre(m)))
    def put(s, S_, f, y, t, a):
        u = float(np.clip(t / 1.7, 0, 1)); u = u * u * (3 - 2 * u); cut = int(s.x0 + (s.x1 - s.x0) * u) + 4; S_.put(f, s.base, y, a); c, al = s.ln; c, al = c[:, :cut], al[:, :cut]; yy = int(round(y)); z = f[yy:yy + s.h, :cut]; z[:] = z * (1 - al * a) + c * a
        for cx, q in s.D:
            k = max(float(ease((cut - cx) / 60)) if cut >= cx else 0, float(ease((t - 1.7) / .2)) if t > 1.7 else 0)
            if k > 0: S_.put(f, q, y, a * k)
