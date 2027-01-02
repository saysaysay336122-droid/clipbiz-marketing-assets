"""기록 영상. 검색, 문자, 통화 화면만으로 이야기한다. 사용: python3 rec.py still ID... | build ID..."""
import sys, pathlib, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/wk5'); import aud
H0 = pathlib.Path(__file__).resolve().parent; W, H, FPS = 1080, 1920, 30
PD = '/home/claude/wk3/font/Pretendard-%s.otf'; _f = {}
def F(w, z):
    if (w, z) not in _f: _f[(w, z)] = ImageFont.truetype(PD % w, z)
    return _f[(w, z)]
_m = {}
def mk_(w, h, r):
    """가장자리가 매끈한 둥근 네모 본"""
    k = (w, h, round(r, 1))
    if k not in _m: q = Image.new('L', (w * 4, h * 4), 0); ImageDraw.Draw(q).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, fill=255); _m[k] = q.resize((w, h), Image.LANCZOS)
    return _m[k]
class AD:
    def __init__(s, im): s.im = im; s.d = ImageDraw.Draw(im)
    def __getattr__(s, n): return getattr(s.d, n)
    def rounded_rectangle(s, b, r, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(round(v)) for v in b]; w, h = x1 - x0 + 1, y1 - y0 + 1
        if w < 3 or h < 3: return
        r = min(r, w / 2, h / 2)
        if outline is None: s.im.paste(fill, (x0, y0), mk_(w, h, r)); return
        inn = Image.new('L', (w, h), 0); inn.paste(mk_(w - 2 * width, h - 2 * width, max(1, r - width)), (width, width)); from PIL import ImageChops; s.im.paste(outline, (x0, y0), ImageChops.subtract(mk_(w, h, r), inn))
        if fill is not None: s.im.paste(fill, (x0, y0), inn)
    def ellipse(s, b, fill=None, outline=None, width=1): s.rounded_rectangle(b, 9999, fill, outline, width)
    def polygon(s, p, outline=None, width=4):
        x0 = int(min(a for a, _ in p)) - 6; y0 = int(min(b for _, b in p)) - 6; w = int(max(a for a, _ in p)) + 7 - x0; h = int(max(b for _, b in p)) + 7 - y0; k = tuple((round(a - x0, 1), round(b - y0, 1)) for a, b in p) + (width,)
        if k not in _m: q = Image.new('L', (w * 4, h * 4), 0); c = [((a - x0) * 4, (b - y0) * 4) for a, b in p]; ImageDraw.Draw(q).line(c + c[:2], fill=255, width=width * 4, joint='curve'); _m[k] = q.resize((w, h), Image.LANCZOS)
        s.im.paste(outline, (x0, y0), _m[k])
LT = dict(bg=(248, 248, 249), card=(255, 255, 255), ink=(22, 24, 28), sub=(132, 137, 146), line=(228, 230, 234), kb=(209, 212, 219), key=(255, 255, 255), key2=(174, 179, 189), hit=(150, 156, 168), cur=(38, 104, 232), me=(38, 42, 50), meink=(255, 255, 255), you=(233, 235, 239))
DK = dict(bg=(17, 18, 21), card=(36, 38, 43), ink=(240, 241, 244), sub=(142, 147, 157), line=(44, 46, 52), kb=(30, 31, 35), key=(74, 77, 84), key2=(50, 52, 58), hit=(120, 125, 136), cur=(112, 160, 255), me=(232, 234, 238), meink=(20, 21, 24), you=(44, 47, 53))
# ---------------------------------------------------------------- 두벌식 조합
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; JONG = ['', *'ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ']
V2 = {'ㅘ': 'ㅗㅏ', 'ㅙ': 'ㅗㅐ', 'ㅚ': 'ㅗㅣ', 'ㅝ': 'ㅜㅓ', 'ㅞ': 'ㅜㅔ', 'ㅟ': 'ㅜㅣ', 'ㅢ': 'ㅡㅣ'}; C2 = {'ㄳ': 'ㄱㅅ', 'ㄵ': 'ㄴㅈ', 'ㄶ': 'ㄴㅎ', 'ㄺ': 'ㄹㄱ', 'ㄻ': 'ㄹㅁ', 'ㄼ': 'ㄹㅂ', 'ㄽ': 'ㄹㅅ', 'ㄾ': 'ㄹㅌ', 'ㄿ': 'ㄹㅍ', 'ㅀ': 'ㄹㅎ', 'ㅄ': 'ㅂㅅ'}
RV, RC = {v: k for k, v in V2.items()}, {v: k for k, v in C2.items()}
def keys(t):
    o = []
    for c in t:
        n = ord(c) - 0xAC00
        if 0 <= n < 11172: a, b, d = CHO[n // 588], JUNG[n % 588 // 28], JONG[n % 28]; o += [a, *V2.get(b, b), *(C2.get(d, d))]
        else: o.append(c)
    return o
def syl(c, v, j): return (chr(0xAC00 + CHO.index(c) * 588 + JUNG.index(v) * 28 + JONG.index(j)) if c and v else (c or v or ''))
def ime(ks):
    """자판을 누를 때마다 화면에 보이는 글"""
    done, c, v, j, out = '', '', '', '', []
    for k in ks:
        if k in CHO and not (k in JUNG):
            if c and v:
                if not j and k in JONG: j = k
                elif j and j + k in RC: j = RC[j + k]
                else: done += syl(c, v, j); c, v, j = k, '', ''
            else: done += syl(c, v, j); c, v, j = k, '', ''
        elif k in JUNG:
            if j:
                if j in C2: a, b = C2[j]; done += syl(c, v, a); c, v, j = b, k, ''
                else: done += syl(c, v, ''); c, v, j = j, k, ''
            elif v and v + k in RV: v = RV[v + k]
            elif v: done += syl(c, v, ''); c, v, j = '', k, ''
            else: v = k
        else: done += syl(c, v, j) + k; c, v, j = '', '', ''
        out.append(done + syl(c, v, j))
    return out
# ---------------------------------------------------------------- 자판
ROWS = ['1234567890', 'ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔ', 'ㅁㄴㅇㄹㅎㅗㅓㅏㅣ', 'ㅋㅌㅊㅍㅠㅜㅡ']; SH = dict(zip('ㅃㅉㄸㄲㅆㅒㅖ', 'ㅂㅈㄷㄱㅅㅐㅔ')); KY = 1262; KH, GY = 92, 14
def kpos():
    p = {}; kw = (W - 24 - 9 * 11) / 10
    for r, row in enumerate(ROWS):
        y = KY + 18 + r * (KH + GY); x = 12 + (W - 24 - len(row) * kw - (len(row) - 1) * 11) / 2
        for c in row: p[c] = (x, y, x + kw, y + KH); x += kw + 11
    y = KY + 18 + 3 * (KH + GY); p['shift'] = (12, y, 12 + kw * 1.35, y + KH); p['back'] = (W - 12 - kw * 1.35, y, W - 12, y + KH); y += KH + GY; p['123'] = (12, y, 12 + kw * 1.9, y + KH); p['enter'] = (W - 12 - kw * 1.9, y, W - 12, y + KH); p[' '] = (12 + kw * 1.9 + 11, y, W - 12 - kw * 1.9 - 11, y + KH); return p
KP = kpos()
def kbd(d, C, hit=None, enter='검색', bot=H):
    d.rectangle((0, KY, W, bot), fill=C['kb']); sh = hit in SH; hk = SH.get(hit, hit)
    for k, b in KP.items():
        sp = k in ('shift', 'back', '123', 'enter'); col = C['key2'] if sp else C['key']
        if k == hk or (k == 'shift' and sh): col = C['hit']
        d.rounded_rectangle((b[0], b[1] + 3, b[2], b[3] + 3), 13, fill=tuple(int(c * .72) for c in C['kb'])); d.rounded_rectangle(b, 13, fill=col); m = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        if k == 'shift': x, y = m; d.polygon([(x, y - 22), (x - 22, y + 2), (x - 11, y + 2), (x - 11, y + 20), (x + 11, y + 20), (x + 11, y + 2), (x + 22, y + 2)], outline=C['ink'], width=4)
        elif k == 'back': x, y = m; d.polygon([(x - 30, y), (x - 12, y - 19), (x + 28, y - 19), (x + 28, y + 19), (x - 12, y + 19)], outline=C['ink'], width=4); d.line((x - 2, y - 8, x + 14, y + 8), fill=C['ink'], width=4); d.line((x + 14, y - 8, x - 2, y + 8), fill=C['ink'], width=4)
        elif k == '123': d.text(m, '!#1', font=F('Medium', 36), fill=C['ink'], anchor='mm')
        elif k == 'enter': d.text(m, enter, font=F('SemiBold', 38), fill=C['ink'], anchor='mm')
        elif k != ' ': d.text(m, k, font=F('Medium', 46), fill=C['ink'], anchor='mm')
def bar(d, C, tm, dark):
    d.text((70, 78), tm, font=F('SemiBold', 40), fill=C['ink'], anchor='lm'); d.text((W - 150, 78), '홍책사', font=F('Medium', 32), fill=C['sub'], anchor='rm'); x = W - 130; d.rounded_rectangle((x, 62, x + 56, 92), 8, outline=C['ink'], width=3); d.rounded_rectangle((x + 6, 68, x + 38, 86), 4, fill=C['ink']); d.rounded_rectangle((x + 58, 71, x + 62, 83), 2, fill=C['ink'])
def head(d, C, big, sub):
    d.text((70, 212), sub, font=F('Medium', 42), fill=C['sub'], anchor='lm'); z = 78
    while F('Bold', z).getlength(big) > W - 140: z -= 2
    d.text((68, 292), big, font=F('Bold', z), fill=C['ink'], anchor='lm')
def glass(d, x, y, col): d.ellipse((x - 17, y - 19, x + 13, y + 11), outline=col, width=5); d.line((x + 9, y + 7, x + 21, y + 19), fill=col, width=6)
# ---------------------------------------------------------------- 검색 화면
LY, RH = 420, 112
class Search:
    def __init__(s, big, sub, qs, dark=False, old=(), rowz=54, half=.55, clk=None): s.clk = clk; s.big, s.sub, s.qs, s.C, s.dark, s.z, s.old, s.half = big, sub, qs, DK if dark else LT, dark, rowz, list(old), half
    def plan(s, t, R, snd):
        """첫 검색어는 이미 적혀 있고 바로 누른다. 돌려주는 값: 상태표, 끝난 시각"""
        st = []; rows = list(s.old)
        if s.half == 0: st.append((t, s.clk[0] if s.clk else s.old[-1][0], '', None, list(rows), 0)); t += 1.15
        for i, q in enumerate(s.qs):
            day, tx = q[0], q[1]; tm = s.clk[i] if s.clk else day; sp = q[2] if len(q) > 2 else 15; ks = keys(tx); seq = ime(ks); last = i == len(s.qs) - 1
            if sp == 0:
                t += .0 if i else 0; st.append((t, tm, tx, None, list(rows), 0)); t += (q[3] if len(q) > 3 else max(.85, len(tx.replace(' ', '')) * .07 + .42)) + (.25 if i == 0 else 0)
            elif i == 0:   # 첫 화면부터 치는 중이다
                c0 = int(len(ks) * s.half); st.append((t, tm, seq[c0 - 1], None, list(rows), 0)); t += .28
                for k, v in zip(ks[c0:], seq[c0:]): st.append((t, tm, v, k, list(rows), 0)); snd.append((t, 'tap', 0, -15)); t += (1 / sp) * (.75 + .5 * R.random()) * (1.5 if k == ' ' else 1)
                st.append((t, tm, tx, None, list(rows), 0)); t += .34
            else:
                t += q[3] if len(q) > 3 else .1
                pv = s.qs[i - 1][1]; a = 0; b = 0
                while a < min(len(pv), len(tx)) and pv[a] == tx[a]: a += 1
                while b < min(len(pv), len(tx)) - a and pv[-1 - b] == tx[-1 - b]: b += 1
                if a + b >= 5:   # 앞 검색어를 불러와 가운데만 고친다
                    A, B = tx[:a], tx[len(tx) - b:] if b else ''; mid, old = tx[a:len(tx) - b], pv[a:len(pv) - b]; st.append((t, tm, (pv, B), None, list(rows), 0)); t += .3
                    for n in range(len(old) - 1, -1, -1): st.append((t, tm, (A + old[:n] + B, B), 'back', list(rows), 0)); snd.append((t, 'tap', 0, -16)); t += .055
                    t += .05; ks = keys(mid)
                    for k, v in zip(ks, ime(ks)): st.append((t, tm, (A + v + B, B), k, list(rows), 0)); snd.append((t, 'tap', 0, -15)); t += (1 / sp) * (.85 + .5 * R.random())
                else:
                    for k, v in zip(ks, seq): st.append((t, tm, v, k, list(rows), 0)); snd.append((t, 'tap', 0, -15)); t += (1 / sp) * (.75 + .5 * R.random()) * (1.5 if k == ' ' else 1)
                st.append((t, tm, tx, None, list(rows), 0)); t += max(.32, len(tx.replace(' ', '')) * .07 + .40 - len(ks) / sp)
            if last and not s.qs[i][0].endswith('!'): s.end = t
            st.append((t, tm, tx, 'enter', list(rows), 0)); snd.append((t, 'tap', 0, -15)); t += .1; rows.append((day, tx)); st.append((t, tm, '', None, list(rows), t)); t += .08
        return st, t
    def draw(s, st, t):
        RH = min(112, int((KY - 160 - LY) / max(len(s.qs) + len(s.old), 6))); C = s.C; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); cur = [x for x in st if x[0] <= t + 1e-6][-1] if t >= st[0][0] else st[0]; _, tm, tx, k, rows, born = cur; bar(d, C, tm, s.dark); head(d, C, s.big, s.sub)
        for i, (a, q) in enumerate(rows):
            y = LY + i * RH + RH / 2; f = 1.
            if born and i == len(rows) - 1: f = min(1, (t - born) / .16); y += (1 - f) * 26
            mixc = lambda c: tuple(int(c[j] * f + C['bg'][j] * (1 - f)) for j in range(3)); d.text((70, y), a, font=F('Medium', 38), fill=mixc(C['sub']), anchor='lm'); z = s.z
            while F('SemiBold', z).getlength(q) > W - 212 - 60: z -= 1
            d.text((212, y), q, font=F('SemiBold', z), fill=mixc(C['ink']), anchor='lm'); d.line((212, LY + (i + 1) * RH, W - 60, LY + (i + 1) * RH), fill=C['line'], width=2)
        suf = ''
        if isinstance(tx, tuple): tx, suf = tx
        y0 = KY - 146; d.rounded_rectangle((40, y0, W - 40, y0 + 116), 58, fill=C['card'], outline=C['line'], width=3); glass(d, 100, y0 + 60, C['sub']); z = 56
        while F('Medium', z).getlength(tx) > W - 250: z -= 1
        d.text((140, y0 + 58), tx, font=F('Medium', z), fill=C['ink'], anchor='lm'); cx = 140 + F('Medium', z).getlength(tx[:len(tx) - len(suf)]) + (6 if not suf else 1)
        if k or (t * 1.7) % 1 < .6: d.rectangle((cx, y0 + 26, cx + 4, y0 + 90), fill=C['cur'])
        kbd(d, C, k); d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
# ---------------------------------------------------------------- 문자 화면
class Chat:
    """ms: (누구, 글, 기다림, 날짜). 누구 me/you, 날짜가 있으면 위에 적는다"""
    def __init__(s, name, ms, dark=False, tm='', hold=0, type_me=True, pre=0): s.name, s.ms, s.C, s.dark, s.tm, s.type_me, s.pre = name, ms, DK if dark else LT, dark, tm, type_me, pre
    def plan(s, t, R, snd):
        st = []; n = s.pre; st.append((t, n, '', None, 0, s.tm)); s.marks = []
        for i, m in enumerate(s.ms):
            if i < s.pre: continue
            if m[0] == 'ban': t += m[3]; s.bt = t; snd.append((t, 'pop', 0, -12)); t += m[4]; n += 1; st.append((t - m[4], n, '', None, 0, s.tm)); continue
            who, tx, wait, *rest = m; sp = rest[1] if len(rest) > 1 else 15; tm = rest[2] if len(rest) > 2 else s.tm; t += wait
            if who == 'me' and s.type_me and sp:
                ks = keys(tx)
                for k, v in zip(ks, ime(ks)): st.append((t, n, v, k, 0, tm)); snd.append((t, 'tap', 0, -15)); t += (1 / sp) * (.75 + .5 * R.random()) * (1.5 if k == ' ' else 1)
                st.append((t, n, tx, None, 0, tm)); t += .28; st.append((t, n, tx, 'enter', 0, tm)); snd.append((t, 'tap', 0, -11)); t += .08
            n += 1; st.append((t, n, '', None, t, tm)); s.marks.append(t)
            if who == 'you': snd.append((t, 'pop', 0, -15))
            t += max(.5, len(tx.replace(' ', '')) * .07 + .30)
        return st, t
    def draw(s, st, t):
        C = s.C; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); _, n, tx, k, born, tm = [x for x in st if x[0] <= t + 1e-6][-1] if t >= st[0][0] else st[0]; z = 56; f = F('Medium', z); items = []; h = 0
        for i, m in enumerate(s.ms[:n]):
            if m[0] == 'ban': continue
            dt = m[3] if len(m) > 3 else None
            if dt: items.append(('d', dt, 92)); h += 92
            lines = []; cur = ''
            for w in m[1].split(' '):
                if f.getlength((cur + ' ' + w).strip()) > 660: lines.append(cur); cur = w
                else: cur = (cur + ' ' + w).strip()
            lines.append(cur); bh = 46 + len(lines) * 72; items.append((m[0], lines, bh + 22)); h += bh + 22
        y1 = KY - 170; y = max(330, y1 - h) if h > y1 - 330 else 348; y = min(348, y1 - h); u = 1.
        if born: u = min(1, (t - born) / .2); u = 1 - (1 - u) ** 3
        for i, (kd, v, hh) in enumerate(items):
            lastb = born and i == len(items) - 1; off = (1 - u) * 40 if lastb else 0
            if kd == 'd': d.text((W / 2, y + hh / 2 + 6), v, font=F('Medium', 38), fill=C['sub'], anchor='mm')
            else:
                bw = max(f.getlength(l) for l in v) + 76; x = 60 if kd == 'you' else W - 60 - bw; a = u if lastb else 1.; bc = C['you'] if kd == 'you' else C['me']; ic = C['ink'] if kd == 'you' else C['meink']; mixc = lambda c: tuple(int(c[j] * a + C['bg'][j] * (1 - a)) for j in range(3)); d.rounded_rectangle((x, y + off, x + bw, y + off + hh - 22), 44, fill=mixc(bc))
                for j, l in enumerate(v): d.text((x + 38, y + off + 23 + 36 + j * 72), l, font=f, fill=mixc(ic), anchor='lm')
            y += hh
        d.rectangle((0, 0, W, 322), fill=C['bg']); bar(d, C, tm, s.dark); d.ellipse((66, 196, 162, 292), fill=C['you']); d.text((114, 244), s.name[0], font=F('Bold', 46), fill=C['ink'], anchor='mm'); d.text((190, 244), s.name, font=F('Bold', 64), fill=C['ink'], anchor='lm'); d.line((0, 320, W, 320), fill=C['line'], width=2)
        bn = [m for m in s.ms if m[0] == 'ban']
        if bn and t >= s.bt:
            e = min(1, (t - s.bt) / .28); e = 1 - (1 - e) ** 3; yb = -230 + e * 262; d.rounded_rectangle((34, yb + 6, W - 34, yb + 220), 48, fill=(214, 216, 221)); d.rounded_rectangle((34, yb, W - 34, yb + 212), 48, fill=(30, 33, 40)); d.text((84, yb + 62), bn[0][1], font=F('Medium', 44), fill=(176, 181, 191), anchor='lm'); d.text((82, yb + 138), bn[0][2], font=F('Bold', 66), fill=(255, 255, 255), anchor='lm')
        y0 = KY - 138; d.rectangle((0, y0 - 16, W, KY), fill=C['bg']); d.rounded_rectangle((40, y0, W - 40, y0 + 108), 54, fill=C['card'], outline=C['line'], width=3); d.text((84, y0 + 54), tx, font=F('Medium', 54), fill=C['ink'], anchor='lm'); cx = 84 + F('Medium', 54).getlength(tx) + 5
        if k or (t * 1.7) % 1 < .6: d.rectangle((cx, y0 + 24, cx + 4, y0 + 84), fill=C['cur'])
        kbd(d, C, k, '보내기'); d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
# ---------------------------------------------------------------- 통화 기록
class Calls:
    def __init__(s, big, sub, rows, total, who, pre=3): s.big, s.sub, s.rows, s.total, s.who, s.C, s.pre = big, sub, rows, total, who, LT, pre
    def plan(s, t, R, snd):
        s.t0 = t; s.at = []
        for i, r in enumerate(s.rows):
            pr = i < s.pre; s.at.append(-1 if pr else t); (None if pr else snd.append((t, 'tick', 0, -20))); t += (1.1 if i == s.pre - 1 else 0) if pr else max(.70, (len(r[0]) + len(r[2])) * .07 + .34)
        t += .25; s.sum = t; t += 1.9; s.call = t; snd.append((t, 'tap', 0, -11)); s.ring = t + .15; s.conn = t + 1.1; snd.append((s.ring + .05, 'ring', 1.0, -24)); s.stop = s.conn + 2.5; return [(0,)], s.stop + 1.5
    def draw(s, st, t):
        C = s.C
        if t >= s.call + .12: return s.dial(t)
        im = Image.new('RGB', (W, H), C['bg']); d = AD(im); bar(d, C, '18:20', False); head(d, C, s.big, s.sub); rh = 150; mom = t >= s.sum
        for i, (nm, dt, dur) in enumerate(s.rows):
            if t < s.at[i]: break
            f = min(1, (t - s.at[i]) / .18); y = 400 + i * rh + (1 - f) * 24; dim = mom and nm != s.who; a = f * (.28 if dim else 1); mixc = lambda c: tuple(int(c[j] * a + C['bg'][j] * (1 - a)) for j in range(3)); miss = dur == '부재중'; red = (205, 52, 48)
            d.text((70, y + 52), nm, font=F('SemiBold', 58), fill=mixc(red if miss else C['ink']), anchor='lm'); d.text((70, y + 108), dt, font=F('Medium', 36), fill=mixc(C['sub']), anchor='lm'); d.text((W - 90, y + 64), dur, font=F('Bold' if mom and nm == s.who else 'Medium', 54), fill=mixc(red if miss else C['ink']), anchor='rm'); d.line((70, 400 + (i + 1) * rh - 6, W - 60, 400 + (i + 1) * rh - 6), fill=C['line'], width=2)
        if mom:
            f = min(1, (t - s.sum) / .25); y = 400 + len(s.rows) * rh + 64; a = f; mixc = lambda c: tuple(int(c[j] * a + C['bg'][j] * (1 - a)) for j in range(3)); d.text((70, y + 20), s.total[0], font=F('Medium', 46), fill=mixc(C['sub']), anchor='lm'); d.text((66, y + 108), s.total[1], font=F('Bold', 92), fill=mixc(C['ink']), anchor='lm')
            if t >= s.call - .5: cx, cy = W - 170, y + 84; r = 66 - (6 if t >= s.call else 0); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(38, 150, 84)); phone(d, cx, cy, 1, (255, 255, 255))
        return im
    def dial(s, t):
        im = Image.new('RGB', (W, H), (24, 27, 33)); d = AD(im); C = DK; bar(d, C, '18:21', True); d.ellipse((W / 2 - 130, 360, W / 2 + 130, 620), fill=(52, 57, 67)); d.text((W / 2, 490), s.who[0], font=F('Bold', 110), fill=(236, 238, 242), anchor='mm'); d.text((W / 2, 720), s.who, font=F('Bold', 96), fill=(246, 247, 249), anchor='mm')
        if t < s.conn: d.text((W / 2, 830), '전화 거는 중', font=F('Medium', 50), fill=C['sub'], anchor='mm')
        else:
            u = t - s.conn; T = s.stop - s.conn; w = u / T; n = int(44 * min(1, (w / .55)) ** 1.25) if w < .55 else 44 + int((u - .55 * T) / .42); n = min(n, 99); big = n >= 48; d.text((W / 2, 838), f'00:{n:02d}' if n < 60 else f'01:{n - 60:02d}', font=F('SemiBold', 96 if big else 72), fill=(255, 255, 255) if big else (190, 195, 205), anchor='mm')
            if big: a = min(1, (n - 48) + .6); d.text((W / 2, 990), '47초를 넘겼다', font=F('Medium', 52), fill=(226, 230, 236), anchor='mm')
        cx, cy = W / 2, 1420; d.ellipse((cx - 88, cy - 88, cx + 88, cy + 88), fill=(214, 58, 52)); phone(d, cx, cy, 1.3, (255, 255, 255), True); return im
# ---------------------------------------------------------------- 중고 글쓰기
class Listing:
    def __init__(s, sub, big, rows, lines, tm, sp=15): s.sub, s.big, s.rows, s.lines, s.tm, s.sp, s.C = sub, big, rows, lines, tm, sp, LT
    def plan(s, t, R, snd):
        st = [(t, [], '', None)]; t += .8; done = []; s.marks = []
        for l in s.lines:
            s.marks.append(t); ks = keys(l)
            for k, v in zip(ks, ime(ks)): st.append((t, list(done), v, k)); snd.append((t, 'tap', 0, -15)); t += (1 / s.sp) * (.75 + .5 * R.random()) * (1.5 if k == ' ' else 1)
            done.append(l); st.append((t, list(done), '', None)); t += .62
        return st, t
    def draw(s, st, t):
        C = s.C; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); _, done, tx, k = [x for x in st if x[0] <= t + 1e-6][-1]; bar(d, C, s.tm, False); head(d, C, s.big, s.sub)
        for i, (a, b) in enumerate(s.rows): y = 420 + i * 104; d.text((70, y + 50), a, font=F('Medium', 46), fill=C['sub'], anchor='lm'); d.text((W - 76, y + 50), b, font=F('SemiBold', 54), fill=C['ink'], anchor='rm'); d.line((70, y + 102, W - 70, y + 102), fill=C['line'], width=2)
        y = 420 + len(s.rows) * 104 + 40; d.text((70, y + 30), '설명', font=F('Medium', 46), fill=C['sub'], anchor='lm'); L = done + ([tx] if tx or len(done) < len(s.lines) else []); f = F('SemiBold', 70)
        for i, l in enumerate(L):
            yy = y + 128 + i * 108; d.text((70, yy), l, font=f, fill=C['ink'], anchor='lm')
            if i == len(L) - 1 and (k or (t * 1.7) % 1 < .6): x = 76 + f.getlength(l); d.rectangle((x, yy - 42, x + 5, yy + 42), fill=C['cur'])
        kbd(d, C, k, '올리기'); d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
def mix3(a, b, u): return tuple(int(a[j] * (1 - u) + b[j] * u) for j in range(3))
# ---------------------------------------------------------------- 알람 목록
class Alarm:
    def __init__(s, big, sub, rows, last, pre=2): s.big, s.sub, s.rows, s.last, s.pre, s.C = big, sub, rows, last, pre, LT
    def plan(s, t, R, snd):
        s.at = []
        for i, (a, b) in enumerate(s.rows):
            pr = i < s.pre; s.at.append(-9 if pr else t)
            if not pr: snd.append((t + .12, 'tap', 0, -11))
            t += (1.25 if i == s.pre - 1 else 0) if pr else max(.74, len(b.replace(' ', '')) * .07 + .40)
        t += .35; s.sat = t; snd.append((t, 'tick', 0, -20)); t += 1.0; s.pun = t; snd.append((t, 'tick', 0, -14)); return [(0,)], t + .9
    def draw(s, st, t):
        C = s.C; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); bar(d, C, '21:05', False); head(d, C, s.big, s.sub); rh = 166; y0 = 378
        for i, (a, b) in enumerate(s.rows):
            if t < s.at[i]: break
            f = min(1, (t - s.at[i]) / .18); y = y0 + i * rh + (1 - f) * 22; m = lambda c: mix3(C['bg'], c, f); d.text((68, y + 66), a, font=F('Medium', 100), fill=m(C['ink']), anchor='lm'); d.text((356, y + 70), b, font=F('SemiBold', 52), fill=m(C['ink']), anchor='lm'); on = max(0, min(1, (t - s.at[i] - .12) / .14)); s.sw(d, W - 168, y + 40, on, f); d.line((70, y0 + (i + 1) * rh - 14, W - 60, y0 + (i + 1) * rh - 14), fill=C['line'], width=2)
        y = y0 + len(s.rows) * rh + 20
        if t >= s.sat:
            f = min(1, (t - s.sat) / .2); m = lambda c: mix3(C['bg'], c, f); d.text((70, y + 40), s.last[0], font=F('Medium', 46), fill=m(C['sub']), anchor='lm'); d.text((68, y + 124), s.last[1], font=F('Medium', 100), fill=m((176, 180, 188)), anchor='lm'); s.sw(d, W - 168, y + 98, 0, f)
        if t >= s.pun:
            f = min(1, (t - s.pun) / .16); m = lambda c: mix3(C['bg'], c, f); d.text((68, y + 262), s.last[2], font=F('Bold', 92), fill=m(C['ink']), anchor='lm')
        d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
    def sw(s, d, x, y, on, f): c = mix3((214, 217, 223), (34, 38, 46), on); d.rounded_rectangle((x, y, x + 104, y + 60), 30, fill=mix3(s.C['bg'], c, f)); k = x + 5 + 44 * on; d.ellipse((k, y + 5, k + 50, y + 55), fill=(255, 255, 255))
# ---------------------------------------------------------------- 난방 기록
class Heat:
    """rows: (시각, 누가, 온도, 덧붙임). 마지막 줄은 새벽이다"""
    def __init__(s, big, sub, rows, pre=2): s.big, s.sub, s.rows, s.pre = big, sub, rows, pre
    def plan(s, t, R, snd):
        s.at = []; n = len(s.rows)
        for i, r in enumerate(s.rows):
            pr = i < s.pre
            if i == n - 1: t += .9; s.nt = t - .55
            s.at.append(-9 if pr else t)
            if not pr: snd.append((t, 'tap', 0, -11))
            t += (1.25 if i == s.pre - 1 else 0) if pr else (1.0 if r[3] else .86)
        return [(0,)], t + .7
    def draw(s, st, t):
        u = max(0, min(1, (t - s.nt) / .5))
        if 0 < u < 1: return Image.blend(s.pic(t, 0), s.pic(t, 1), u * u * (3 - 2 * u))
        return s.pic(t, u)
    def pic(s, t, u):
        C = {k: mix3(LT[k], DK[k], u) for k in ('bg', 'ink', 'sub', 'line')}; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); n = [i for i, a in enumerate(s.at) if t >= a]; cur = s.rows[n[-1]]; last = n[-1] == len(s.rows) - 1; bar(d, C, '02:47' if u else cur[0], u > .5); head(d, C, s.big, s.sub)
        a = s.at[n[-1]]; pv = float(s.rows[n[-2]][2]) if len(n) > 1 else float(cur[2]); g = min(1, max(0, (t - a) / .35)) if a > 0 else 1; g = 1 - (1 - g) ** 3; T = pv + (float(cur[2]) - pv) * g; cx, cy, r = W / 2, 560, 168; w = (T - 18) / 9
        im2 = Image.new('RGB', (2 * (r + 30), 2 * (r + 30)), C['bg']); S4 = im2.resize((im2.width * 3, im2.height * 3)); q = ImageDraw.Draw(S4); b = (45, 45, S4.width - 45, S4.height - 45); q.arc(b, 135, 405, fill=C['line'], width=54); q.arc(b, 135, 135 + 270 * max(.05, min(1, w)), fill=mix3((92, 128, 168), (222, 104, 48), max(0, min(1, (T - 20) / 5))), width=54); im.paste(S4.resize(im2.size, Image.LANCZOS), (int(cx - r - 30), int(cy - r - 30))); d = AD(im); d.text((cx, cy - 2), f'{T:.0f}도', font=F('Bold', 122), fill=C['ink'], anchor='mm')
        rh = 110; y0 = 790
        for i in n:
            tm, who, v, ex = s.rows[i]; f = min(1, (t - s.at[i]) / .16) if s.at[i] > 0 else 1; L = i == len(s.rows) - 1; y = y0 + i * rh + (1 - f) * 20 + (18 if L else 0); al = f * ((.42 if t >= s.at[-1] else 1) if not L else 1); m = lambda c: mix3(C['bg'], c, al); z = 62 if L else 54
            d.text((70, y + 52), tm, font=F('Medium', 40), fill=m(C['sub']), anchor='lm'); d.text((222, y + 50), who, font=F('Bold' if L else 'SemiBold', z), fill=m(C['ink']), anchor='lm'); d.text((W - 76, y + 50), (ex + ' ' if ex else '') + v + '도', font=F('Bold' if L else 'SemiBold', z), fill=m(C['ink']), anchor='rm')
            if not L: d.line((70, y0 + (i + 1) * rh - 4, W - 70, y0 + (i + 1) * rh - 4), fill=C['line'], width=2)
        d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
def moon(big):
    """휴대폰으로 찍은 달. 늘 하얀 점으로 나온다"""
    w, h = 580, 410; r = np.random.default_rng(4 + big); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a = np.zeros((h, w, 3), np.float32) + np.float32([9, 11, 17]); cx, cy, q = (360, 156, 9) if not big else (286, 164, 44); d = np.hypot(xx - cx, (yy - cy) * 1.04)
    g = 1 / (1 + np.exp((d - q) / (2.2 if not big else 6))); halo = np.exp(-d / (26 if not big else 92)) * (.30 if not big else .52); col = np.float32([255, 250, 238]) if not big else np.float32([255, 240, 206]); a += (g + halo)[..., None] * col
    if big: p = (np.abs(xx - cx) < 7) & (yy > cy + 52); a[p] += 26 * np.exp(-(yy[p] - cy) / 190)[:, None]
    a += r.normal(0, 7.5, (h // 2, w // 2, 3)).repeat(2, 0).repeat(2, 1); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
class Group:
    """rows: (누구, 글 또는 사진, 기다림)"""
    def __init__(s, name, rows, tm, pre=1, lab='', z=60): s.z = z; s.b = int(z * 1.97); s.lab = lab; s.name, s.rows, s.tm, s.pre, s.C = name, rows, tm, pre, LT
    def plan(s, t, R, snd):
        s.at = []
        for i, (who, x, w) in enumerate(s.rows):
            pr = i < s.pre; t += 0 if pr else w; s.at.append(-9 if pr else t)
            if not pr: snd.append((t, 'pop', 0, -15))
            t += .95 if pr else (1.15 if x in ('사진1', '사진2') else max(.8, len(x.replace(' ', '')) * .07 + .5))
        s.marks = s.at; return [(0,)], t
    def draw(s, st, t):
        C = s.C; im = Image.new('RGB', (W, H), C['bg']); d = AD(im); f = F('Medium', s.z); it = []; h = 0; prev = None
        for i, (who, x, _) in enumerate(s.rows):
            if t < s.at[i]: break
            pic = moon(x == '사진2') if x in ('사진1', '사진2') else None; nm = who != '나' and who != prev; hh = (pic.height if pic else s.b) + 20 + (62 if nm else 12); it.append((i, who, x, pic, nm, hh)); h += hh; prev = who
        y1 = H - 372; y = min(352 + (84 if s.lab else 0), y1 - h)
        if s.lab: d.text((W / 2, y - 34), s.lab, font=F('Medium', 40), fill=C['sub'], anchor='mm')
        for i, who, x, pic, nm, hh in it:
            u = 1 if s.at[i] < 0 else min(1, (t - s.at[i]) / .2); u = 1 - (1 - u) ** 3; yy = y + (1 - u) * 36; m = lambda c: mix3(C['bg'], c, u)
            if nm: d.text((72, yy + 34), who, font=F('SemiBold', 42), fill=m(C['sub']), anchor='lm')
            yy += 62 if nm else 12
            if pic:
                mk = Image.new('L', pic.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, pic.width - 1, pic.height - 1), 40, fill=int(255 * u)); im.paste(pic, (60, int(yy)), mk)
            else: bw = f.getlength(x) + 84; X = 60 if who != '나' else W - 60 - bw; d.rounded_rectangle((X, yy, X + bw, yy + s.b), 46, fill=m(C['you'] if who != '나' else C['me'])); d.text((X + 42, yy + s.b / 2), x, font=f, fill=m(C['ink'] if who != '나' else C['meink']), anchor='lm')
            y += hh
        d.rectangle((0, 0, W, 322), fill=C['bg']); bar(d, C, s.tm, False); d.text((70, 244), s.name, font=F('Bold', 68), fill=C['ink'], anchor='lm'); d.text((78 + F('Bold', 68).getlength(s.name), 248), '4', font=F('SemiBold', 50), fill=C['sub'], anchor='lm'); d.line((0, 320, W, 320), fill=C['line'], width=2); y0 = H - 340; d.rectangle((0, y0 - 20, W, H), fill=C['bg']); d.rounded_rectangle((40, y0, W - 40, y0 + 108), 54, fill=C['card'], outline=C['line'], width=3)
        d.rounded_rectangle((W / 2 - 190, H - 26, W / 2 + 190, H - 16), 5, fill=C['ink']); return im
def phone(d, x, y, k, col, down=False):
    if down: d.arc((x - 44 * k, y - 16 * k, x + 44 * k, y + 56 * k), 205, 335, fill=col, width=int(17 * k)); return
    im = [(x - 30 * k, y - 26 * k), (x + 26 * k, y + 30 * k)]; d.arc((x - 34 * k, y - 62 * k, x + 62 * k, y + 34 * k), 100, 170, fill=col, width=int(15 * k)); d.ellipse((x - 42 * k, y - 32 * k, x - 16 * k, y - 6 * k), fill=col); d.ellipse((x + 6 * k, y + 16 * k, x + 32 * k, y + 42 * k), fill=col)
# ---------------------------------------------------------------- 편
S = dict(
 R1=dict(p=[Search('새해 첫 사흘의 검색 기록', '2027년 1월 3일', [('3일', '추운 날 운동 안 해도 되나', 0), ('3일', '헬스장 환불 규정', 0)], clk=['06:58', '12:10'], half=0, old=[('1일', '헬스장 1년권 가격'), ('1일', '운동복 세트'), ('2일', '근육통 며칠 가나')]), Listing('내 물건 팔기', '헬스장 1년권 양도합니다', [('산 날', '1월 1일'), ('사용 횟수', '2회')], ['물건은 멀쩡합니다', '사람이 문제였습니다'], '12:14', 16)], mu='still', hold=1.3),
 R2=dict(p=[Search('연말정산 열린 날 검색 기록', '1월 15일 어느 직장인', [('12:20', '연말정산 토해낸다는 게 뭔가', 17), ('12:22', '연말정산 토해내는 돈 나눠 내기', 0), ('12:25', '제주도 숙소 취소 수수료', 0), ('12:26', '제주도 바다 배경화면', 14, .55)], old=[('08:31', '연말정산 환급 언제 들어오나'), ('08:33', '제주도 바다 보이는 숙소')])], mu='still', hold=1.5),
 A1=dict(p=[Alarm('일요일 밤에 맞춘 알람', '2027년 1월 17일', [('06:00', '운동하고 출근'), ('06:40', '그냥 출근'), ('07:05', '머리는 어제 감음'), ('07:20', '택시 타면 됨'), ('07:40', '팀장님께 전화')], ('지난 토요일', '알람 없음', '05:52에 깼음'))], mu='warm', hold=1.5),
 A2=dict(p=[Heat('우리 집 난방 기록', '대한 추위가 온 날 밤', [('20:10', '아빠', '20', ''), ('20:12', '딸', '25', ''), ('20:14', '아빠', '20', ''), ('20:31', '딸', '25', ''), ('20:32', '아빠', '20', ''), ('02:47', '아빠', '25', '딸 방만')])], mu='still', hold=1.6),
 R9=dict(p=[Chat('엄마', [('you', '천천히 와라', .1, '설 전날 오전 7:10'), ('you', '어디쯤이니', .1, '오전 9:02'), ('you', '천천히 와라', .75, '오전 9:04'), ('you', '어디쯤이니', .2, '오전 11:20'), ('you', '국 세 번째 데운다', .2, '오전 11:47'), ('me', '다 왔어 엄마', .35, '오후 12:31', 14), ('you', '안다 베란다에서 보고 있다', 1.0)], tm='12:31', pre=2)], mu='warm', hold=1.8),
 R3=dict(p=[Calls('1월 통화 기록', '2027년 1월 31일', [('택배 기사님', '1월 6일', '1분 12초'), ('엄마', '1월 9일', '28초'), ('보험 상담원', '1월 14일', '14분 6초'), ('엄마', '1월 17일', '부재중'), ('동창', '1월 23일', '41분 20초'), ('엄마', '1월 28일', '19초')], ('엄마랑 통화한 시간, 모두', '47초'), '엄마')], mu='still', hold=.2),
 R5=dict(p=[Search('설 앞둔 삼촌의 검색 기록', '2월 4일 목요일', [('19:05', '조카 이름 생각 안 날 때', 0), ('19:11', '5만원권 새 돈 바꾸는 곳', 0), ('19:13', '1만원권 새 돈 바꾸는 곳', 8)], clk=['19:05', '19:11', '19:13'], half=0, old=[('19:02', '세뱃돈 요즘 얼마'), ('19:04', '조카 몇 학년이더라')]), Chat('팀장님', [('me', '설날 당직 제가 서겠습니다', .2, None, 18), ('you', '벌써 일곱 번째예요', .9)], tm='19:15')], mu='still', hold=1.4),
 R7=dict(p=[Search('졸업식 날 아빠의 검색 기록', '2월 12일 금요일', [('11:07', '딸 졸업 축하 문구 안 오글거리게', 0), ('11:09', '딸 졸업 축하 문구 짧게', 0)], clk=['11:07', '11:09'], half=0, old=[('06:10', '졸업식 꽃다발 가격'), ('11:05', '딸 졸업 축하 문구')]), Chat('우리 딸', [('me', '고생했다', .2, None, 13), ('you', '아빠 울었지', .7), ('me', '아니', .2, None, 11), ('you', '뒤에서 코 푸는 소리 다 들렸어', .8)], tm='11:40')], mu='warm', hold=1.6),
 R8=dict(p=[Chat('우리 딸', [('you', '아빠 밸런타인데이 선물 샀어', .1, '2월 14일 오후 2:03'), ('me', '아이고 우리 딸', .9, None, 15), ('ban', '카드 승인  14:02', '초콜릿 가게 32,000원', .35, 2.15), ('me', '이거 아빠 카드네', .2, None, 13), ('you', '마음은 내 거야', 1.0)], tm='14:03', pre=1)], mu='warm', hold=1.7),
 M1=dict(p=[Group('우리 가족', [('나', '오늘 보름달 뜬대', 0), ('아빠', '찍었다', .1), ('아빠', '사진1', .35), ('나', '아빠 이거 뭐야', .2), ('아빠', '사진2', .8), ('엄마', '여보 그거 가로등이야', .5), ('아빠', '소원 빌었는데', 1.0)], '18:31')], mu='warm', hold=1.6),
 G1=dict(p=[Group('우리 가족', [('아빠', '잘 도착했니', 0), ('나', '아빠가 방금 내려 줬잖아', .45), ('아빠', '그랬지', .8), ('엄마', '네 아빠 아직 주차장이다', 1.3)], '15:20', lab='2월 28일, 기숙사 들어간 날', z=76)], mu='warm', hold=2.0))
def compile(k):
    c = S[k]; R = np.random.default_rng(sum(map(ord, k))); t = 0.; seg = []; snd = []
    for i, p in enumerate(c['p']):
        if k == 'R7' and i == 2:   # 마지막 검색은 눈앞에서 친다
            p.qs = [('11:42', '')] and p.qs; old = c['p'][0]; rows = list(old.old) + [(q[0], q[1]) for q in old.qs]; st = []; tx = p.qs[0][1]; ks = keys(tx); t0 = t; st.append((t, '11:42', '', None, rows, 0)); t += .45
            for a, v in zip(ks, ime(ks)): st.append((t, '11:42', v, a, rows, 0)); snd.append((t, 'tap', 0, -15)); t += (1 / 17) * (.75 + .5 * R.random())
            st.append((t, '11:42', tx, None, rows, 0)); seg.append((t0, p, st)); continue
        st, e = p.plan(t, R, snd); seg.append((t, p, st)); t = e
    P = c.get('P') or {'R3': lambda: c['p'][0].call, 'A1': lambda: c['p'][0].pun, 'A2': lambda: c['p'][0].at[-1]}.get(k, lambda: None)()
    T = math.ceil((t + c['hold']) * FPS) / FPS
    if P is None:
        ch = [p for p in c['p'] if isinstance(p, (Chat, Group))]; P = ch[-1].marks[-1] - .1 if ch else T - c['hold'] - 2.0
    return c, seg, snd, T, P
def frame(seg, t):
    a = [s for s in seg if s[0] <= t + 1e-6] or seg[:1]; t0, p, st = a[-1]; im = p.draw(st, t)
    if len(a) > 1 and t - t0 < .2: u = 1 - (1 - (t - t0) / .2) ** 3; q = a[-2]; pr = q[1].draw(q[2], t0 - .01); o = Image.new('RGB', (W, H)); o.paste(pr, (int(-W * .3 * u), 0)); o.paste(im, (int(W * (1 - u)), 0)); im = o
    return im
def covt(k, c, seg, T):
    p = c['p'][0]
    if k == 'R3': return p.call - .6
    if k == 'A1': return p.sat - .05
    if k == 'A2': return p.nt - .1
    if k == 'R9': return p.marks[2] + .5
    if k == 'R8': return p.bt + 1.0
    if k == 'M1': return p.at[4] + .6
    if k == 'G1': return p.at[2] + .5
    if len(c['p']) > 1: return seg[1][0] - .3
    st = seg[0][2]; n = len(p.old) + len(p.qs) - 1; return [x[0] for x in st if len(x[4]) == n][0] + .3
def extra():
    """알림과 연결음: 짧은 나무 두드림과 전화 연결음"""
    import soundfile as sf; n = int(.09 * 48000); x = aud.src('tap')[3]; aud._c['pop'] = [aud.filt(np.r_[x, np.zeros(2000)], 300, 5000)]; aud._c['tick'] = [aud.filt(x, 600)]
    m = int(1.0 * 48000); tt = np.arange(m) / 48000; aud._c['ring'] = [np.sin(2 * np.pi * 440 * tt) * .5 + np.sin(2 * np.pi * 480 * tt) * .5]
def sound(k, snd, T, P, out):
    extra(); fo = [x for x in snd if x[1] == 'tap']; base = aud.mix.__globals__; music = aud.cue(S[k]['mu'], T, P, seed=len(k) + ord(k[1])) if S[k]['mu'] else None; n = int(T * 48000); o = np.zeros(n); r = np.random.default_rng(3)
    for t, kd, d, g in snd:
        if kd == 'tap': s = aud.src('tap')[r.integers(0, len(aud.src('tap')))]; g = g + r.normal(0, 1.8)
        else: s = aud._c[kd][0]
        s = aud.fade(s, .0006 if kd != 'ring' else .02, .015 if kd != 'ring' else .05); i = int(t * 48000); j = min(n, i + len(s)); o[i:j] += (s * 10 ** (g / 20) / np.abs(s).max())[:j - i]
    import soundfile as sf; f = int(.6 * 48000); m = 0
    if music is not None: L = aud.pl.Meter(48000).integrated_loudness(music); m = music * 10 ** ((-35 - L) / 20); m[-f:] *= np.linspace(1, 0, f)[:, None]
    q = aud.src('room'); x = np.repeat(o[:, None], 2, 1) + m + (aud.fade(q[:n], .05, .4) * 10 ** (((-52 if music is None else -58) + 26) / 20))[:, None]; x = np.stack([aud.filt(x[:, c], 55) for c in (0, 1)], 1); L = aud.pl.Meter(48000).integrated_loudness(x); x *= 10 ** (((-19.5 if music is None else -16.5) - L) / 20); lim = 10 ** (-5.5 / 20); kk = lim * .55; x = np.where(np.abs(x) > kk, np.sign(x) * (kk + (lim - kk) * np.tanh((np.abs(x) - kk) / (lim - kk))), x); sf.write(out, x, 48000, subtype='PCM_24')
if __name__ == '__main__':
    ks = sys.argv[2:] or list(S)
    for k in ks:
        c, seg, snd, T, P = compile(k)
        if sys.argv[1] == 'still':
            ts = [0, T * .3, T * .55, T * .78, T - .05]; o = Image.new('RGB', (5 * 368, 640), 'white'); [o.paste(frame(seg, t).resize((360, 640), Image.LANCZOS), (i * 368, 0)) for i, t in enumerate(ts)]; o.save(H0 / f'tmp/{k}_s.jpg', quality=92); print(k, '길이', round(T, 1), '맺음', round(P, 1))
        else:
            w = H0 / f'tmp/{k}.wav'; sound(k, snd, T, P, w); out = H0 / f'pub/{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(w), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
            for i in range(int(round(T * FPS))): p.stdin.write(frame(seg, i / FPS).tobytes())
            p.stdin.close(); p.wait(); frame(seg, covt(k, c, seg, T)).save(H0 / f'pub/{k}.jpg', quality=93); frame(seg, T - .05).save(H0 / f'tmp/{k}_end.jpg', quality=93); print('OK', k, round(T, 2), flush=True)
