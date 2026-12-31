# 홍책사 옛말 풀이(2026-12-31): cup(새해 첫 잔), move(이사 갈 때 두고 가던 것), jori(복조리 값). 실사 사진만 쓰고, 마지막 화면만 홍책사 사진.
# 앞 편과 다른 점: 위에 연재 이름을 두고, 마지막 화면을 홍책사 얼굴과 주소로 바꿨다. 사용: python3 folk10.py [check] cup move jori
import subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "261228"), str(R.parent / "tools")]
import folk as A, light1 as Z
from folk import np, cv2, S, W, HH, SE, SA, SB, WH, GO, SM, night, u8, yy, xx, G, kb, lamp, pen, below, rd, text, put, shade, X, fl
import hcs_music, sfx
from PIL import Image, ImageDraw
T = H / "tmp"; T.mkdir(exist_ok=True); REF = R / "refs_backup_261213"; E = 4.8
def full(f, x0, y0, x1, h=HH):
    im = rd(S / f"L/c{f}.jpg"); H0, W0 = im.shape[:2]; a, c = int(x0 * W0), int(x1 * W0); b = int(y0 * H0); e = min(H0, b + int((c - a) * h / W)); return cv2.resize(im[b:e, a:c], (W, int((e - b) * W / (c - a))), interpolation=cv2.INTER_AREA)
def pad(c, top, sky, fe=220): f, a, s = below(c, top, sky, fe); return u8(f * a + s * (1 - a))
def dusk(c, mul, g=1.2, sat=.6, top=.30, y=(0, 900)): return u8(night(c, mul, g, sat) * np.clip((yy - y[0]) / (y[1] - y[0]) * (1 - top) + top, top, 1)[..., None])
def glow(d, c, cx, cy, sx, sy, k=.7, col=(255, 190, 112)): return u8(d.astype(np.float32) + np.power(c.astype(np.float32) / 255, 1.15) * G(cx, cy, sx, sy) * np.array(col, np.float32) * k)
TAG = text([("홍책사 옛말 풀이", 172, 40, GO, SB, -1)])
def endcard(name="mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg"):
    im = rd(REF / name); h, w = im.shape[:2]; c = im[int(.0 * h):int(.62 * h)]; s = W / w; c = cv2.resize(c, (W, int(c.shape[0] * s)), interpolation=cv2.INTER_AREA); f = np.zeros((HH, W, 3), np.float32) + np.array((13, 15, 22), np.float32); q = min(c.shape[0], 1120); f[:q] = c[:q]
    k = np.clip((yy - 700) / 400, 0, 1)[..., None]; f = f * (1 - k) + np.array((13, 15, 22), np.float32) * k; f *= (.80 + .20 * np.clip(yy / 500, 0, 1))[..., None]; g = Image.fromarray(u8(f)); d = ImageDraw.Draw(g, "RGBA"); d.text((1036, 690), "가상인물", font=Z.F(SA, 38), fill=(255, 255, 255, 215), anchor="rm", stroke_width=3, stroke_fill=(20, 16, 12, 150)); return np.asarray(g)
def endtext(a, b): return [(a, 1112, 92, WH, SE, .2), (b, 1236, 92, GO, SE, .2), ("홍책사 프로필에 더 모아 뒀어요", 1372, 54, WH, SB, .8), ("내 생일로 보는 2027년, 무료", 1482, 46, SM, SA, 1.2), ("hongchaksa.kr/2027", 1560, 62, GO, SB, 1.2)]
def snowy(base):
    sn, sl = Z.snow(); return lambda t: cv2.add(base(t), cv2.merge([cv2.LUT(sn[int(t * 30 + 40) % len(sn)], sl)] * 3))
def cup():
    a = full("15820103", .0, .0, 1.0); a = pad(a, HH - a.shape[0], (0, 0, 0), 120) if a.shape[0] < HH else a[:HH]; a1 = u8(a.astype(np.float32) * np.array((.98, .90, .80), np.float32) * np.clip((yy - 250) / 500, .12, 1)[..., None])
    b = full("8952036", .06, .0, .605); b = pad(b, max(0, HH - b.shape[0]), (10, 9, 8)) if b.shape[0] < HH else b[-HH:]; b1 = dusk(b, (.96, .86, .74), 1.35, .62, .10, (150, 1000))
    c = full("18531787", .0, .0, 1.0); c = pad(c, HH - c.shape[0], (22, 15, 11), 340) if c.shape[0] < HH else c[-HH:]; c1 = dusk(c, (.96, .84, .72), 1.3, .72, .12, (150, 1050))
    e = full("19027734", .13, .0, .80); e = pad(e, HH - e.shape[0], (14, 11, 9), 340) if e.shape[0] < HH else e[-HH:]; e1 = dusk(e, (1.0, .88, .74), 1.12, .85, .12, (150, 1050))
    hb = Z.hanok(770, 1240, 800, "b"); q = [3.8, 3.8, 4.2, 4.6, 4.8]; B = np.cumsum([0] + q)
    return dict(name="cup0101", music=("romance", "G"), end=("부모님께 보내 드릴", "옛말 하나 더"), cover=(0, 2.4), sc=[
        (q[0], kb(a1, q[0], 1.0, 1.07, 560, 1150), [("새해 첫 잔은", 296, 100, WH, SE, -1), ("막내가 먼저였대요", 424, 112, GO, SE, -1), ("어른이 맨 나중이고요", 552, 72, WH, SE, 1.2)], 0),
        (q[1], kb(b1, q[1], 1.0, 1.06, 540, 1250), [("설날 아침에 마시던", 300, 88, WH, SE, .28), ("약술, 도소주 이야기예요", 416, 92, GO, SE, .28), ("나쁜 기운을 쫓는다고 여겼대요", 528, 56, WH, SE, 1.1)], 0),
        (q[2], kb(c1, q[2], 1.0, 1.06, 540, 1300), [("제일 어린 사람부터", 300, 92, WH, SE, .28), ("한 살 얻은 걸", 424, 104, GO, SE, 1.0), ("축하하는 뜻이었고", 544, 104, GO, SE, 1.0), ("조선 심수경 '견한잡록'에 나오는 순서", 652, 40, SM, SA, 1.6)], 0),
        (q[3], kb(e1, q[3], 1.0, 1.07, 560, 1250), [("어른은 맨 나중에", 300, 92, WH, SE, .28), ("가는 한 해가 아까워", 424, 100, GO, SE, 1.0), ("천천히 드시라고", 544, 100, GO, SE, 1.0)], 0),
        (q[4], snowy(lamp(hb[0], hb[1][1], q[4], .1, .5, .5, cy=1240)), [("내일 떡국은", 292, 92, WH, SE, .28), ("막내 그릇부터 뜨고", 410, 100, GO, SE, .28), ("부모님 그릇은", 540, 84, WH, SE, 1.5), ("천천히, 넉넉히", 648, 100, GO, SE, 1.5)], 1)],
        sfx=[(.3, "chime", .24), (B[1] + .3, "coin", .16), (B[2] + 1.0, "chime", .24), (B[3] + 1.0, "bell", .20), (B[4] + 1.5, "chime", .28)])
def move():
    a = full("4569338", .06, .0, .94); a = a[:HH] if a.shape[0] >= HH else pad(a, HH - a.shape[0], (12, 12, 15)); a1 = dusk(a, (.80, .78, .80), 1.25, .5, .16, (100, 950))
    b = full("31346219", .0, .0, .92); b = pad(b, HH - b.shape[0], (6, 6, 7), 380) if b.shape[0] < HH else b[-HH:]; b1 = u8(b.astype(np.float32) * np.array((1.0, .94, .84), np.float32) * np.clip((yy - 300) / 700, .08, 1)[..., None])
    c = full("9685233", .30, .06, 1.0); c = pad(c, HH - c.shape[0], (4, 5, 8), 260) if c.shape[0] < HH else c[-HH:]; c1 = u8(c.astype(np.float32) * np.array((1.05, .98, .90), np.float32) * np.clip((yy - 250) / 700, .10, 1)[..., None])
    d = full("36540590", .0, .02, 1.0); d = pad(d, HH - d.shape[0], (10, 7, 5), 260) if d.shape[0] < HH else d[:HH]; d1 = dusk(d, (.92, .80, .68), 1.25, .7, .14, (150, 1000))
    e = full("28834325", .12, .0, .96); e = pad(e, HH - e.shape[0], (7, 6, 6), 300) if e.shape[0] < HH else e[:HH]; e1 = u8(e.astype(np.float32) * np.array((1.0, .92, .84), np.float32) * np.clip((yy - 420) / 560, .07, 1)[..., None])
    K, Q = (38, 34, 44), (150, 34, 30); q = [3.8, 3.5, 3.5, 3.5, 4.2, 5.0]; B = np.cumsum([0] + q)
    return dict(name="move2027", music=("theme", "G"), end=("이사 앞둔 분께 보낼", "옛말 하나 더"), cover=(0, 2.4), lim=.5, sc=[
        (q[0], kb(a1, q[0], 1.0, 1.06, 540, 1250), [("이사 갈 때", 286, 96, WH, SE, -1), ("멀쩡해도 두고 가던", 408, 104, GO, SE, -1), ("살림이 셋 있대요", 530, 104, GO, SE, -1)], 0),
        (q[1], kb(b1, q[1], 1.0, 1.06, 540, 1300), [("첫째, 찬밥", 312, 120, GO, SE, .2), ("가난이 새집까지", 450, 82, WH, SE, .8), ("따라올까 봐서요", 556, 82, WH, SE, .8)], 0),
        (q[2], kb(c1, q[2], 1.0, 1.06, 560, 1300), [("둘째, 식초", 312, 120, GO, SE, .2), ("맛이 시어지듯", 450, 82, WH, SE, .8), ("집안일도 틀어질까 봐", 556, 82, WH, SE, .8)], 0),
        (q[3], kb(d1, q[3], 1.0, 1.06, 560, 1200), [("셋째, 빗자루", 312, 120, GO, SE, .2), ("새집에 온 복까지", 450, 82, WH, SE, .8), ("쓸어 낼까 봐", 556, 82, WH, SE, .8)], 0),
        (q[4], kb(e1, q[4], 1.0, 1.05, 540, 1250), [("맨 먼저 들인 건", 300, 88, WH, SE, .28), ("불씨 담은 화로", 422, 112, GO, SE, .28), ("살림이 불처럼 일어나라고", 544, 72, WH, SE, 1.2), ("한국민속대백과사전 '이사'", 640, 42, SM, SA, 1.6)], 0),
        (q[5], pen([("이삿날", None, 520, 120, K, .2, .3, None), ("찬밥은 먹고 가기", None, 720, 140, K, .6, .8, None), ("빗자루는 새로 사기", None, 910, 140, K, 1.5, .9, None), ("집에 들면 불부터", None, 1100, 140, Q, 2.5, .8, None)], q[5], 7), [], 0)],
        sfx=[(.25, "thunk", .24), (B[1] + .2, "pop", .24), (B[2] + .2, "pop", .24), (B[3] + .2, "pop", .24), (B[4] + .3, "chime", .28)] + [(B[5] + z, "scratch", .28) for z in (.2, .6, 1.5, 2.5)])
def jori():
    a = full("6568863", .0, .08, 1.0); a = pad(a, HH - a.shape[0], (16, 14, 12), 320) if a.shape[0] < HH else a[:HH]; a1 = dusk(a, (.92, .82, .70), 1.45, .8, .12, (150, 950)); a1 = glow(a1, a, 540, 1100, 520, 520, .28)
    b = full("6568862", .10, .14, .96); b = pad(b, HH - b.shape[0], (16, 14, 12), 320) if b.shape[0] < HH else b[:HH]; b1 = dusk(b, (.92, .82, .70), 1.45, .8, .12, (150, 950)); b1 = glow(b1, b, 540, 1100, 520, 520, .28)
    c = full("1717821", .0, .0, 1.0); c = pad(c, HH - c.shape[0], (8, 6, 6), 300) if c.shape[0] < HH else c[-HH:]; c1 = u8(c.astype(np.float32) * np.array((.98, .90, .84), np.float32) * np.clip((yy - 250) / 700, .10, 1)[..., None])
    ha = Z.hanok(508, 1183, 868, "a"); hb = Z.hanok(770, 1240, 800, "b"); q = [4.0, 4.2, 4.0, 4.2, 4.6]; B = np.cumsum([0] + q)
    return dict(name="jori2027", music=("theme", "G"), end=("설 앞두고 보내 드릴", "옛말 하나 더"), cover=(0, 2.6), sc=[
        (q[0], kb(a1, q[0], 1.0, 1.07, 540, 1150), [("이 물건 살 때만은", 296, 92, WH, SE, -1), ("값을 안 깎았대요", 420, 112, GO, SE, -1), ("복을 사는 거라서요", 548, 76, WH, SE, 1.3)], 0),
        (q[1], snowy(lamp(ha[0], ha[1][1], q[1], .5, 1.0, .15, cy=1200)), [("섣달그믐 자정이 지나면", 300, 80, WH, SE, .28), ("골목마다 '복조리 사려'", 414, 92, GO, SE, .8), ("일찍 살수록 좋다고 여겼대요", 526, 58, WH, SE, 1.8)], 1),
        (q[2], kb(c1, q[2], 1.0, 1.06, 540, 1250), [("쌀알을 일듯이", 300, 92, WH, SE, .28), ("한 해 복도 일어나라고", 422, 100, GO, SE, .28), ("한국민속대백과사전 '복조리'", 534, 42, SM, SA, 1.2)], 0),
        (q[3], kb(b1, q[3], 1.0, 1.07, 560, 1150), [("실이나 엿을 담아서", 300, 88, WH, SE, .28), ("문 위에 걸어 두고요", 414, 100, GO, SE, .28), ("일 년 쓸 만큼 사 두고 하나씩 썼대요", 526, 54, WH, SE, 1.4)], 0),
        (q[4], snowy(lamp(hb[0], hb[1][1], q[4], .1, .5, .5, cy=1240)), [("올해 설은 2월 7일", 296, 84, WH, SE, .28), ("시장에서 만나면", 412, 100, GO, SE, 1.0), ("이건 깎지 말기로 해요", 528, 100, GO, SE, 1.0)], 1)],
        sfx=[(.3, "coin", .30), (B[1] + .8, "chime", .22), (B[2] + .3, "pop", .22), (B[3] + .3, "pop", .22), (B[4] + 1.0, "chime", .28)])
def run(cfg, check):
    n = cfg["name"]; ec = endcard(); sc = list(cfg["sc"]) + [(E, kb(ec, E, 1.0, 1.03, 540, 400), endtext(*cfg["end"]), 0)]; D = [s[0] for s in sc]; B = np.cumsum([0] + D); TOT = float(B[-1]); TX = [text(s[2]) for s in sc]; sh = shade(); last = len(sc) - 1
    def scene(i, t):
        f = sc[i][1](t); f = cv2.multiply(f, sh, scale=1 / 255) if sc[i][3] else f; f = np.ascontiguousarray(f).copy(); put(f, TX[i], t)
        if i != last and sc[i][2]: put(f, TAG, 9)
        return f
    ci, ct = cfg["cover"]; f = sc[ci][1](ct); f = (cv2.multiply(f, sh, scale=1 / 255) if sc[ci][3] else f).copy(); put(f, TX[ci], 9); put(f, TAG, 9); Image.fromarray(f).save(H / f"pub/{n}_cover.jpg", quality=93)
    sil = T / f"{n}_s.mp4"; stills = {0} | {int((B[i] + x) * 30) for i in range(len(D)) for x in (1.0, D[i] - .4)}; p = None if check else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", str(sil)], stdin=subprocess.PIPE)
    out = []
    for k in range(int(TOT * 30)):
        if check and k not in stills: continue
        t = k / 30; i = int(np.searchsorted(B, t, side="right") - 1); f = scene(i, t - B[i])
        if i > 0 and t - B[i] < X: e = (t - B[i]) / X; f = cv2.addWeighted(scene(i - 1, t - B[i - 1]), 1 - e, f, e, 0)
        if check: out.append(cv2.resize(f, (324, 576), interpolation=cv2.INTER_AREA))
        else: p.stdin.write(f.tobytes())
    if check:
        while len(out) % 7: out.append(np.zeros_like(out[0]))
        Image.fromarray(np.vstack([np.hstack(out[j:j + 7]) for j in range(0, len(out), 7)])).save(T / f"check_{n}.jpg", quality=88); print(n, round(TOT, 1)); return
    p.stdin.close(); p.wait(); mu, mx = T / f"{n}_m.wav", T / f"{n}_x.wav"; st, ky = cfg["music"]; c = float(B[-2]); hcs_music.make(TOT, [(0, c, st, ky), (c, TOT, "theme", ky)], str(mu), room=.22); sfx.mix(TOT, str(mx), music=str(mu), music_gain=.72, events=[(float(a), b, g) for a, b, g in cfg["sfx"]] + [(c + .2, "coin", .34)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(sil), "-i", str(mx), "-filter_complex", f"[1:a]aformat=channel_layouts=stereo,afade=t=out:st={TOT - .7}:d=0.7,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit={cfg.get('lim', .72)}:level=false,aresample=48000[o]", "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1", "-movflags", "+faststart", "-shortest", str(H / f"pub/{n}.mp4")], check=True); print(n, round(TOT, 1))
if __name__ == "__main__":
    for v in [v for v in sys.argv[1:] if v != "check"] or ["cup", "move", "jori"]: run(globals()[v](), "check" in sys.argv)
