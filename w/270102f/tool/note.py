"""진짜 가게 문, 승강기, 냉장고, 서랍 속 종이 사진 위에 손글씨가 적히는 영상. 사람 얼굴과 목소리 없음.
사용: python3 note.py still ID... | build ID..."""
import sys, math, subprocess, pathlib, os, numpy as np, cv2, soundfile as sf, pyloudnorm as pl
sys.path.insert(0, '/home/claude/wk5')
import doc, aud
from doc import Doc, F, DAD, MOM, GRAN, GIRL, NEAT, GOB, GO, SER, SERB, COD, tw, spaced, path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H0 = pathlib.Path(__file__).resolve().parent; W, H, FPS = 1080, 1920, 30; CW, CH = 1188, 2112
PA, HY, DH, AD, WF, DM, BR, PN, HI = "a-ppageul-ssi", "hyeog-iche", "nolyeoghaneun-donghui", "salanghae-adeul", "na-ui-anae-songeul-ssi", "ttal-ege-eommaga", "NanumBrushScript-Regular", "NanumPenScript-Regular", "HiMelody-Regular"
BK, NV, RD, PC = (26, 26, 30), (22, 38, 118), (190, 32, 34), (70, 70, 76)
CAP = '/home/claude/wk3/font/Pretendard-SemiBold.otf'
def rd(i): return cv2.cvtColor(cv2.imread(str(H0 / f'px/{i}_1600.jpg')), cv2.COLOR_BGR2RGB).astype(np.float32)
def rel(i, box, w, h, k=1.0, s=60):
    """사진에서 종이 결만 뽑는다(밝기 비율)"""
    a = rd(i); hh, ww = a.shape[:2]; x0, y0, x1, y1 = box; a = a[int(y0 * hh):int(y1 * hh), int(x0 * ww):int(x1 * ww)]; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC).mean(2); r = a / (cv2.GaussianBlur(a, (0, 0), s) + 1); return np.clip(r, .6, 1.3) ** k
_tx = {}
def tex(kind, w, h):
    if (kind, w, h) in _tx: return _tx[kind, w, h].copy()
    if kind == 'a4': t = np.array([248, 247, 243], np.float32) * rel(20323281, (.05, .05, .95, .95), w, h, .17)[..., None]
    elif kind == 'flat': t = np.array([250, 249, 246], np.float32) * rel(20323281, (.05, .05, .95, .95), w, h, .10)[..., None]
    elif kind == 'old': a = rd(7953203); t = cv2.resize(a[20:-20, 20:-20], (w, h), interpolation=cv2.INTER_CUBIC); t = t * (238 / np.percentile(t.mean(2), 80))
    elif kind == 'old2': a = rd(7953297); t = cv2.resize(a[20:-20, 20:-20], (w, h), interpolation=cv2.INTER_CUBIC); t = t * (243 / np.percentile(t.mean(2), 80))
    elif kind == 'box': a = rd(18654893); hh = a.shape[0]; t = cv2.resize(a[int(.30 * hh):int(.98 * hh), 20:-20], (w, h), interpolation=cv2.INTER_CUBIC); t = t * np.array([1.06, 1.05, 1.08], np.float32)
    elif kind == 'lined': a = rd(18368498); t = cv2.resize(a[int(.04 * a.shape[0]):-20, 30:-20], (w, h), interpolation=cv2.INTER_CUBIC); t = t * (246 / np.percentile(t.mean(2), 80))
    elif kind == 'crum': a = rd(20818858); t = cv2.resize(a[40:-40, 40:-40], (w, h), interpolation=cv2.INTER_CUBIC); t = t * (244 / np.percentile(t.mean(2), 75))
    elif kind == 'sticky': t = np.array([250, 232, 128], np.float32) * np.linspace(1.02, .96, h)[:, None, None] * np.ones((h, w, 1), np.float32)
    elif kind == 'photo': t = np.array([244, 241, 231], np.float32) * rel(7953297, (.1, .1, .9, .9), w, h, .45)[..., None]
    _tx[kind, w, h] = np.clip(t, 0, 255).astype(np.float32); return _tx[kind, w, h].copy()
def edge(kind, w, h, seed):
    """종이 모양(알파). 상자 종이는 가장자리가 거칠다"""
    r = np.random.default_rng(seed); amp = {'box': 9, 'old': 2.2, 'old2': 2.2}.get(kind, 1.2); rad = {'photo': 26, 'lined': 16}.get(kind, 4); a = Image.new('L', (w, h), 0); ImageDraw.Draw(a).rounded_rectangle((8, 8, w - 9, h - 9), rad, fill=255); a = np.asarray(a).astype(np.float32); gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    n = lambda c: cv2.resize(r.normal(0, 1, (max(3, h // c), max(3, w // c))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    dx = n(90) * amp + (n(14) * amp * .5 if kind == 'box' else 0); dy = n(90) * amp + (n(14) * amp * .5 if kind == 'box' else 0); return cv2.remap(a, gx + dx, gy + dy, cv2.INTER_LINEAR, borderValue=0) / 255
_tp = None
def tape(kind, w, h, seed=0):
    global _tp
    r = np.random.default_rng(seed)
    if kind == 'mask':
        if _tp is None:
            a = rd(18851417); hh, ww = a.shape[:2]; c = a[int(.2635 * hh):int(.290 * hh), int(.30 * ww):int(.715 * ww)]; al = np.ones(c.shape[:2], np.float32); _tp = (c, al)
        c, al = _tp; c = cv2.resize(c, (w, h), interpolation=cv2.INTER_CUBIC); al = np.ones((h, w), np.float32); yy = np.arange(h); el = 3 + 3.5 * np.abs(np.interp(yy, np.linspace(0, h, 9), r.random(9) * 2)); er = w - 3 - 3.5 * np.abs(np.interp(yy, np.linspace(0, h, 9), r.random(9) * 2)); xx = np.arange(w)[None]; al = np.clip(xx - el[:, None], 0, 1) * np.clip(er[:, None] - xx, 0, 1); al[:1] = 0; al[-1:] = 0; return np.dstack([c, al * .90])
    g = np.ones((h, w), np.float32); st = cv2.resize(r.normal(0, 1, (1, w // 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .5 + cv2.resize(r.normal(0, 1, (h // 30 + 2, w // 30 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .5
    al = .20 + .07 * st; al[:, :5] += .22; al[:, -5:] += .22
    for s in (0, 1):  # 뜯은 끝의 톱니
        z = (6 + 5 * np.abs(((np.arange(w) / 9) % 2) - 1)).astype(int)
        for x in range(w): (al.__setitem__((slice(0, z[x]), x), 0) if s == 0 else al.__setitem__((slice(h - z[x], h), x), 0))
    col = np.array([236, 232, 220] if kind == 'clear' else [176, 138, 84], np.float32); al = al if kind == 'clear' else np.where(al > 0, np.clip(al + .38, 0, .8), 0); return np.dstack([np.ones((h, w, 3), np.float32) * col, np.clip(al, 0, .85)])
class Sheet:
    def __init__(s, D, kind, cx, cy, w, rot=0, tapes=(), key=(0, 0), fill=None, seed=1, sh=1.0, quad=None, flat=False):
        s.D, s.kind = D, kind; s.a = edge(kind, D.w, D.h, seed) if quad is None or not flat else np.ones((D.h, D.w), np.float32); s.t = tex(kind, D.w, D.h)
        if quad is None:
            h = w * D.h / D.w; c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; quad = [(cx + x * c - y * sn + key[0] * (y / h) * (x / w) * 4, cy + x * sn + y * c + key[1] * (x / w)) for x, y in P]
        s.q = np.float32(quad); s.M = cv2.getPerspectiveTransform(np.float32([[0, 0], [D.w, 0], [D.w, D.h], [0, D.h]]), s.q); s.tapes = tapes; s.sh = sh; s.flat = flat; s.rot = rot
        s.al = cv2.warpPerspective(s.a, s.M, (CW, CH), flags=cv2.INTER_AREA)[..., None]
    def shadow(s, bg, d=(7, 11), b=11, k=.42):
        m = s.al[..., 0]; a = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (CW, CH)), (0, 0), b); c = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 2], [0, 1, 3]]), (CW, CH)), (0, 0), 2.2); return bg * (1 - (a * k * s.sh + c * .28 * s.sh)[..., None].clip(0, .8))
    def light(s, bg, lo=.74, hi=1.03):
        L = cv2.GaussianBlur(cv2.resize(bg.mean(2), (CW // 4, CH // 4)), (0, 0), 46); L = cv2.resize(L, (CW, CH)); m = s.al[..., 0] > .5; r = L / (np.percentile(L[m], 75) + 1); s.L = np.clip(1 + (r - 1) * .38, lo, hi)[..., None]
    def put(s, out, im, col):
        t = s.t * (np.asarray(im).astype(np.float32) / 255); p = cv2.warpPerspective(t, s.M, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); p = cv2.GaussianBlur(p, (0, 0), .5); return out * (1 - s.al) + p * s.L * np.array(col, np.float32) * s.al
    def tap(s, out, bright):
        for (u, v, w, h, r, k) in s.tapes:
            T = tape(k, int(w), int(h), int(u * 97 + v * 31)); c = cv2.perspectiveTransform(np.float32([[[u * s.D.w, v * s.D.h]]]), s.M)[0][0]; A = cv2.getRotationMatrix2D((w / 2, h / 2), r - s.rot, 1); A[:, 2] += (c[0] - w / 2, c[1] - h / 2); q = cv2.warpAffine(T, A, (CW, CH), flags=cv2.INTER_LINEAR); a = q[..., 3:]; sh = cv2.GaussianBlur(cv2.warpAffine(a[..., 0], np.float32([[1, 0, 2], [0, 1, 3]]), (CW, CH)), (0, 0), 2.5)[..., None]; out = out * (1 - sh * .22 * (1 - a)); out = out * (1 - a) + q[..., :3] * bright * a
        return out
def bgfit(i, c, w, rot=0, dark=1.0, blur=0, cover=None):
    b = rd(i); ph, pw = b.shape[:2]
    if cover: b = cover(b)
    if not rot: w = min(w, 100 * ph * W / CH / pw * .985, 100 * W / CW * .985); hw, hh = w * CW / W / 2, w * CH / W / 2 * pw / ph; c = (min(max(c[0], hw + .4), 99.6 - hw), min(max(c[1], hh + .4), 99.6 - hh))  # 사진 밖을 되비추지 않게 한다
    cw = w / 100 * pw; sc = W / cw; a = math.radians(rot); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) * sc; A = np.zeros((2, 3)); A[:, :2] = R; A[:, 2] = np.array([CW / 2, CH / 2]) - R @ np.array([c[0] / 100 * pw, c[1] / 100 * ph])
    o = cv2.warpAffine(b, A, (CW, CH), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); o = cv2.GaussianBlur(o, (0, 0), blur) if blur else o; return np.clip(o, 0, 255) * dark, np.vstack([A, [0, 0, 1]]), (pw, ph)
def qmap(A3, sz, q): return cv2.perspectiveTransform(np.float32([[(x / 100 * sz[0], y / 100 * sz[1]) for x, y in q]]), A3)[0]
def lines(D, L, x0=96, y0=None, font=DAD, zmax=178, zmin=96, col=BK, sw=3, lh=1.3, dt=.075, mx=None, hold=.7, center=False, tag='mark'):
    """L: 줄 목록. '~'로 시작하면 그 앞에서 멈춘다. 가장 긴 줄에 맞춰 글씨 크기를 정한다"""
    mx = mx or D.w - 2 * x0; cl = [l.lstrip('~') for l in L]; z = zmax
    while max(tw(l, F(font, z)) * 1.03 + len(l) * 1.2 for l in cl) > mx and z > zmin: z -= 2
    y = y0 if y0 is not None else D.h / 2 - (len(L) - 1) * z * lh / 2; n = len(D.fol); D.t = max(D.t, .3 + .05 * sum(len(c.replace(' ', '')) for c in cl[:max(0, D.pre)])) if D.t < .5 else D.t
    for l, c in zip(L, cl):
        if l[0] == '~': D.t += hold
        x = x0 if not center else (D.w - tw(c, F(font, z))) / 2; D.hand(x, y, c, font=font, z=z, col=col, sw=sw, dt=dt, gap=.3); y += z * lh
    D.fol = D.fol[:n] + [(a, tag, d, g) for a, _, d, g in D.fol[n:]]; D.z = z; return y
def cap(f, c, sub='홍책사가 지어낸 이야기', dark=True, y=282):
    q = Image.fromarray(f); w, h = q.size; z = 58; ft = ImageFont.truetype(CAP, z); fs = ImageFont.truetype(CAP, 30)
    while ft.getlength(c) > 900: z -= 2; ft = ImageFont.truetype(CAP, z)
    if dark:
        m = Image.new('L', q.size, 0); d = ImageDraw.Draw(m); d.text((w / 2, y), c, font=ft, fill=255, anchor='mm', stroke_width=3); d.text((w / 2, y + 60), sub, font=fs, fill=255, anchor='mm', stroke_width=2); m = m.crop((0, 170, w, 470)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(190, int(v * 1.5))); q.paste((12, 12, 14), (0, 170), m)
    d = ImageDraw.Draw(q); col, c2 = ((255, 255, 255), (232, 232, 230)) if dark else ((36, 34, 32), (84, 80, 76)); d.text((w / 2, y), c, font=ft, fill=col, anchor='mm'); d.text((w / 2, y + 60), sub, font=fs, fill=c2, anchor='mm'); return np.asarray(q)
# ---------------------------------------------------------------- 소리
AMB = dict(street=('413949', 6, -43), night=('413949', 30, -44), home=('338115', 3, -46), lift=('867597', 4, -42), room=('129443', 5, -46))
def amb(k, n):
    i, off, db = AMB[k]; x = aud.ld(i); x = aud.filt(x, 90, 9000); a = int(off * aud.SR); x = np.resize(x[a:], n) if len(x) - a < n else x[a:a + n]; return aud.norm(x, db)
def src2(k):
    if k not in aud._c:
        if k == 'mark': x = aud.filt(aud.ld('351145'), 220, 11000); e = np.array([aud.rms(x[i:i + 1200]) for i in range(0, len(x) - 1200, 1200)]); keep = np.concatenate([aud.fade(x[i * 1200:(i + 1) * 1200], .001, .001) for i in range(len(e)) if e[i] > np.percentile(e, 30)]); aud._c[k] = aud.norm(keep, -26)
        elif k == 'tape': x = aud.filt(aud.ld('369915'), 150, 12000); aud._c[k] = aud.norm(x, -26)
    return aud._c[k]
def mix(T, fol, kind, P, out, am='street', mdb=-30, seed=3):
    SR = aud.SR; n = int(T * SR); o = np.zeros(n); r = np.random.default_rng(seed)
    def put(t, x):
        i = int(t * SR); j = min(n, i + len(x))
        if 0 <= i < n: o[i:j] += x[:j - i]
    for t, k, d, g in fol:
        if k in ('pen', 'mark'):
            s = aud.src('pen')[int(r.random() < .35)] if k == 'pen' else src2('mark'); L = int((d + .03) * SR); a = r.integers(0, max(1, len(s) - L - 1)); q = aud.fade(s[a:a + L], .01, .05); m = np.repeat((r.random(int(d * 11) + 2) > .16).astype(float), SR // 11)[:len(q)]; m = np.pad(m, (0, max(0, len(q) - len(m))), mode='edge'); m = np.convolve(m, np.hanning(960) / np.hanning(960).sum(), 'same'); put(t, q * (.25 + .75 * m) * 10 ** ((g + (15 if k == 'mark' else 14)) / 20))
        elif k in ('dot', 'rcp'): s = aud.src(k); L = int(d * SR); a = r.integers(0, len(s) - L - 1); put(t, aud.fade(s[a:a + L], .006, .03) * 10 ** (g / 20))
        elif k == 'stamp': s = aud.src('stamp')[r.integers(0, 4)]; put(t, aud.fade(s, .002, .08) * 10 ** (g / 20) / np.abs(s).max())
        elif k == 'paper': put(t, aud.fade(aud.src('paper'), .01, .1) * 10 ** (g / 20))
    o += aud.fade(amb(am, n), .2, .5); x = np.repeat(o[:, None], 2, 1); M = pl.Meter(SR)
    if kind:
        if kind == 'one': N = [(P + .12 + k * .07, T - P + 1, p, 50 - 2 * k) for k, p in enumerate((38, 50, 57, 62, 66))]; m = aud.midi(N, aud.PIANO, T); L = 20 * np.log10(aud.rms(m[int((P + .1) * SR):]) + 1e-9); m = m * 10 ** ((mdb - 7 - L) / 20)
        else: m = aud.cue(kind, T, P, seed); m = m * 10 ** ((mdb - 5 - M.integrated_loudness(m)) / 20)
        fo = int(.7 * SR); m = m.copy(); m[-fo:] *= (np.linspace(1, 0, fo) ** 1.2)[:, None]; x += m
    x = np.stack([aud.filt(x[:, c], 60) for c in (0, 1)], 1); x *= 10 ** ((-17 - M.integrated_loudness(x)) / 20); lim = 10 ** (-5 / 20); k = lim * .5; x = np.where(np.abs(x) > k, np.sign(x) * (k + (lim - k) * np.tanh((np.abs(x) - k) / (lim - k))), x); sf.write(out, x, SR, subtype='PCM_24'); return x
# ---------------------------------------------------------------- 장면 모음은 scenes.py
def compose(S, t, base=None):
    """S: dict(bg, sheets, tint, bright). t 시각의 화면"""
    out = base.copy()
    for s in S['sheets']: im, act = s.D.render(t); s.im = im; s.act = act
    for s in S['sheets']: out = s.put(out, s.im, S.get('tint', (1, 1, 1)))
    for s in S['sheets']: out = s.tap(out, S.get('bright', .96))
    return out
def prep(S):
    bg = S['bg'] * np.array(S.get('glow', (1, 1, 1)), np.float32)
    for s in S['sheets']: s.light(bg, S.get('lo', .80))
    for s in S['sheets']:
        if not s.flat: bg = s.shadow(bg)
    return bg
def frames(S, ts=None):
    bg = prep(S); T = S['T']; r = np.random.default_rng(4); ph = r.random(6) * 6.28; cur = None; noise = [r.normal(0, 1.9, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]; fx, fy = S.get('focus', (CW / 2, CH * .42))
    for i, t in (enumerate(np.arange(int(T * FPS)) / FPS) if ts is None else enumerate(ts)):
        t = T if t < 0 else t; dirty = cur is None
        for s in S['sheets']:
            d = getattr(s.D, 'done', 0); nx = s.D.ev[d][0] if d < len(s.D.ev) else 1e9; dirty |= t >= nx
        if dirty: cur = compose(S, t, bg)
        u = min(1, t / .9); u = 1 - (1 - u) ** 3; z = (1.0 + .035 * (t / T)) * (1 + S.get('zi', .07) * (1 - u)); dx = 2.6 * math.sin(t * .9 + ph[0]) + 1.6 * math.sin(t * 2.1 + ph[1]); dy = 2.6 * math.sin(t * .8 + ph[2]) + 1.5 * math.sin(t * 1.9 + ph[3]); ro = .10 * math.sin(t * .7 + ph[4])
        A = cv2.getRotationMatrix2D((CW / 2, CH / 2), ro, z); A[:, 2] += np.array([W / 2 - CW / 2 + dx, H / 2 - CH / 2 + dy]); f = cv2.warpAffine(cur.astype(np.float32), A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); f = f + cv2.resize(noise[i % 6], (W, H))[..., None]; yield t, cap(np.clip(f, 0, 255).astype(np.uint8), S['cap'], dark=S.get('capdark', True), y=S.get('capy', 282))
def finish(S, hold=2.2):
    S['T'] = math.ceil((max(s.D.t for s in S['sheets']) + S.get('hold', hold)) * FPS) / FPS; f = [e for s in S['sheets'] for e in s.D.fol]; pens = [e[0] for e in sorted(f) if e[1] in ('pen', 'mark')]; S['P'] = pens[-S.get('last', 1)]; S['fol'] = [(0.0, 'paper', .6, -28)] + sorted(f); return S
def main(SC):
    ks = sys.argv[2:] or list(SC); (H0 / 'pub').mkdir(exist_ok=True); (H0 / 'tmp').mkdir(exist_ok=True)
    if sys.argv[1] == 'still':
        o = Image.new('RGB', (min(6, len(ks)) * 548, 974 * -(-len(ks) // 6)), 'white')
        for i, k in enumerate(ks):
            S = finish(SC[k]())
            for t, f in frames(S, [-1]): o.paste(Image.fromarray(f).resize((540, 960), Image.LANCZOS), ((i % 6) * 548, (i // 6) * 974 + 7)); print(k, '길이', round(S['T'], 1), '글씨', [getattr(s.D, 'z', 0) for s in S['sheets']], flush=True)
        o.save(H0 / 'still.jpg', quality=92)
    else:
        for k in ks:
            S = finish(SC[k]()); w = H0 / f'tmp/{k}.wav'; mix(S['T'], S['fol'], S.get('m', 'one'), S['P'], w, S.get('amb', 'street')); out = H0 / f'pub/{k}.mp4'
            p = subprocess.Popen(['ffmpeg', '-v', 'error', '-nostats', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(w), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE); last = None; cv = None; tc = S['P'] - .15
            for t, f in frames(S):
                p.stdin.write(f.tobytes()); last = f
                if cv is None and t >= tc: cv = f.copy()
            p.stdin.close(); p.wait(); Image.fromarray(cv).save(H0 / f'pub/{k}.jpg', quality=93); Image.fromarray(last).save(H0 / f'tmp/{k}_end.jpg', quality=93); print('OK', k, round(S['T'], 1), flush=True)
