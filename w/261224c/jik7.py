# 인스타 직언 새 묶음 6편(2026-12-24 승인). 홍책사 사진, 플로우 사진 장면, 합성 음성, 자막. 사용: python3 jik7.py time | still ID | build [ID ...]
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "261213"), str(H.parents[1] / "tools")]
import cv2, librosa, numpy as np, soundfile as sf
import narr
from PIL import Image, ImageDraw, ImageFilter
J = H / "jik"; T = J / "tmp"; P = J / "pub"; narr.TMP = T
F, tw, fit, SB, SR, SN, REFS = narr.F, narr.tw, narr.fit, narr.SANS_B, narr.SERIF, narr.SANS, narr.REFS
W, HH, FPS, GOLD = 1080, 1920, 30, (236, 196, 112)
A, S_, N, C, D, K, U = ("hong_A_turtleneck.jpg", "jik01_goat_A_crop_196cf0.jpg", "jik02_rabbit_R3_crop_f4ba33.jpg", "mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg", "hong_D_store.jpg", "mcp_72f8a35272764c6699f4c7fd31044464.jpg", "jik04_horse_H2_crop_410315.jpg")
# 줄: (읽는 말, 화면 글, 장면). 화면 글의 *말*은 금색. 장면이 None이면 앞 장면을 잇는다. 같은 줄 번호끼리 한 문장.
E = {
 "C01_first": dict(src="a", tag="집안의 첫째", rows=[
  (1, "집안일 생기면,", "집안일 생기면", A), (1, "전화가 나한테 먼저 오죠?", "전화가\n*나한테 먼저* 오죠?", "P03"),
  (2, "동생은 결과만 묻고,", "동생은\n*결과만* 묻고", "N0118"), (2, "알아보는 건 늘 내 몫이고요.", "알아보는 건\n늘 *내 몫*이고요", "N0125"),
  (3, "사주에는 책임을 뜻하는 글자가 따로 있어요.", "사주에는 *책임*을 뜻하는\n글자가 따로 있어요", N), (3, "무겁게 느낀 게 맞아요.", "무겁게 느낀 게\n*맞아요*", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 설 장보기는, 동생한테 먼저 시켜요.", "이번 설 장보기는\n*동생한테 먼저* 시켜요", None),
  (5, "우리 집 첫째한테 보내 주세요.", "우리 집 첫째한테\n*보내 주세요*", S_), (5, "장은 내가 본다고요.", "장은 *내가* 본다고요", "W06")]),
 "C02_rat": dict(src="a", tag="쥐띠", yrs="72, 84, 96년생", rows=[
  (1, "쥐띠분들, 작년에", "쥐띠분들, 작년에", D), (1, "괜찮다는 말, 몇 번 했어요?", "*괜찮다는 말*\n몇 번 했어요?", "N0105"),
  (2, "하나도 안 괜찮았는데,", "하나도\n*안 괜찮았는데*", "N0104"), (2, "다시 묻는 사람은 없었고요.", "다시 묻는 사람은\n없었고요", "N0209"),
  (3, "이천이십육년은 쥐띠가 마주 보고 선 해였어요.", "2026년은 쥐띠가\n*마주 보고 선 해*였어요", N), (3, "이월 입춘이면 그 해가 지나가요.", "2월 입춘이면\n그 해가 *지나가요*", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 주엔 딱 한 사람한테만, 힘들었다고 말해요.", "딱 한 사람한테만\n*힘들었다고* 말해요", None),
  (5, "작년에 고생한 쥐띠한테, 보내 주세요.", "작년에 고생한 쥐띠한테\n*보내 주세요*", S_)]),
 "C03_host": dict(src="a", tag="모임 총무", rows=[
  (1, "모임 날짜, 이번에도", "모임 날짜\n이번에도", U), (1, "내가 잡았죠?", "*내가* 잡았죠?", "N0114"),
  (2, "예약하고, 돈 걷고,", "예약하고\n돈 걷고", "N1229"), (2, "늦는 사람 전화까지 내가 하고요.", "늦는 사람 *전화까지*\n내가 하고요", "FLW15"),
  (3, "사주에서는 사람을 먹이고 챙기는 힘을 식신이라고 불러요.", "사람을 먹이고 챙기는 힘\n사주에서는 *식신*이에요", K), (3, "그 모임, 그 힘으로 이어진 거예요.", "그 모임, *그 힘으로*\n이어진 거예요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "다음 모임은, 날짜 정하는 사람만 바꿔 봐요.", "다음 모임은 *날짜*\n*정하는 사람*만 바꿔요", None),
  (5, "우리 모임 총무한테 보내 주세요.", "우리 모임 총무한테\n*보내 주세요*", "N0113"), (5, "이번 밥값은 빼 준다고요.", "이번 밥값은\n*빼 준다고요*", S_)]),
 "C04_rabbit": dict(src="b", tag="토끼띠", yrs="63, 75, 87, 99년생", rows=[
  (1, "토끼띠분들, 분위기", "토끼띠분들", K), (1, "깨질까 봐 또 참았죠?", "분위기 깨질까 봐\n*또 참았죠?*", "N0128"),
  (2, "남들은 성격 좋다고만 하고,", "남들은\n*성격 좋다고만* 하고", "P09"), (2, "속 끓인 건 아무도 모르고요.", "속 끓인 건\n*아무도 모르고요*", "W05"),
  (3, "이천이십칠년은 토끼띠와 같은 편인 해예요.", "2027년은 토끼띠와\n*같은 편*인 해예요", N), (3, "혼자 참지 않아도 되는 해로 풀어요.", "혼자 참지 않아도 되는\n해로 풀어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "싫은 건 그 자리에서, 한 문장만 말해요.", "싫은 건 그 자리에서\n*한 문장만* 말해요", None),
  (5, "참는 게 버릇된 토끼띠한테, 보내 주세요.", "참는 게 버릇된 토끼띠한테\n*보내 주세요*", S_)]),
 "C05_mom": dict(src="b", tag="우리 엄마", rows=[
  (1, "오늘도 식구들", "오늘도 식구들", A), (1, "입맛부터 물어봤죠?", "*입맛부터*\n물어봤죠?", "N0126"),
  (2, "정작 본인은,", "정작 본인은", "W11"), (2, "남은 반찬으로 서서 먹었고요.", "남은 반찬으로\n*서서 먹었고요*", None),
  (3, "사주에서는 엄마를 인성이라고 불러요.", "사주에서는 엄마를\n*인성*이라고 불러요", N), (3, "나를 낳고 키운 글자라는 뜻이에요.", "나를 *낳고 키운*\n글자라는 뜻이에요", "W14"),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "이번 주 하루는, 내가 먹고 싶은 걸 먼저 말해요.", "하루는 *내가 먹고 싶은 걸*\n먼저 말해요", None),
  (5, "엄마한테 보내고,", "엄마한테 *보내고*", "N0109"), (5, "뭐 드시고 싶은지 물어보세요.", "뭐 드시고 싶은지\n물어보세요", None)]),
 "C06_pig": dict(src="b", tag="돼지띠", yrs="59, 71, 83, 95년생", rows=[
  (1, "돼지띠분들, 빌려준 돈보다", "돼지띠분들\n*빌려준 돈*보다", S_), (1, "더 서운한 거 있죠?", "*더 서운한 거* 있죠?", "W10"),
  (2, "고맙다는 말 한마디,", "*고맙다는 말*\n한마디", "N0130"), (2, "그걸 못 들은 거요.", "그걸\n*못 들은 거요*", "W12"),
  (3, "이천이십칠년은 돼지띠와 같은 편인 해예요.", "2027년은 돼지띠와\n*같은 편*인 해예요", N), (3, "주기만 하던 사이를 다시 보기 좋은 해로 풀어요.", "*주기만 하던 사이*를\n다시 보기 좋은 해로 풀어요", None),
  (4, "한 수 드릴게요.", "한 수 드릴게요", C), (4, "올해는 고맙다고 말한 사람부터, 챙겨요.", "*고맙다고 말한 사람*\n그 사람부터 챙겨요", None),
  (5, "늘 퍼 주는 돼지띠한테, 보내 주세요.", "늘 퍼 주는 돼지띠한테\n*보내 주세요*", "P28")]),
}
# 첫 문장은 소리 없이 봐도 알도록 0초부터 통째로 띄운다
HK = {"C01_first": "집안일 생기면 전화가\n*나한테 먼저* 오죠?", "C02_rat": "작년에 *괜찮다는 말*\n몇 번 했어요?", "C03_host": "모임 날짜, 이번에도\n*내가* 잡았죠?", "C04_rabbit": "분위기 깨질까 봐\n*또 참았죠?*", "C05_mom": "오늘도 식구들\n*입맛부터* 물어봤죠?", "C06_pig": "빌려준 돈보다\n*더 서운한 거* 있죠?"}
for _k in E: E[_k]["rows"] = [(r[0], r[1], HK[_k] if r[0] == 1 else r[2], r[3]) for r in E[_k]["rows"]]
ENDT = "홍책사 한 수면, 됐지?"
# 얼굴 자리(가운데 x, y 비율)와 처음 배율
FACE = {A: (.45, .30, 1.30), S_: (.50, .44, 1.42), N: (.50, .39, 1.36), C: (.48, .36, 1.10), D: (.46, .31, 1.28), K: (.50, .44, 1.40), U: (.50, .30, 1.10)}


def align(vw, tx):
    """구절마다 (시작, 끝). 받아쓰기 낱말 시각을 쓰고, 0.25초 안에 쉼이 있으면 쉼 끝에 맞춘다."""
    import difflib
    from faster_whisper import WhisperModel
    y, sr = librosa.load(str(vw), sr=16000); iv = librosa.effects.split(y, top_db=36, frame_length=1024, hop_length=256) / sr
    sg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(y, language="ko", word_timestamps=True, initial_prompt=" ".join(tx)[:400])
    ch, ts = [], []
    for g in sg:
        for w in g.words:
            q = narr._norm(w.word)
            for i, c in enumerate(q): ch.append(c); ts.append((w.start + (w.end - w.start) * i / len(q), w.start + (w.end - w.start) * (i + 1) / len(q)))
    sc = [narr._norm(t) for t in tx]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, "".join(sc), "".join(ch), autojunk=False).get_matching_blocks():
        for k in range(n): m[a + k] = b + k
    pos, out = 0, []
    for t in sc:
        ks = [k for k in range(pos, pos + len(t)) if k in m]; a = ts[m[ks[0]]][0] - .13 * (ks[0] - pos); b = ts[m[ks[-1]]][1] + .13 * (pos + len(t) - 1 - ks[-1]); pos += len(t)
        c = min(iv[:, 0], key=lambda x: abs(x - a)); d = min(iv[:, 1], key=lambda x: abs(x - b)); out.append([float(c if abs(c - a) < .3 else a), float(d if abs(d - b) < .3 else b)])
    return out


def prep():
    """음성을 다듬고 구절 경계를 찾는다."""
    out = {}
    for g in "ab":
        vw = J / f"{g}_voice.wav"
        if not vw.exists():
            narr.voice(dict(id=f"J{g}", brand="hcs"), None) if (T / f"J{g}_tts.mp3").exists() else (T / f"J{g}_tts.mp3").write_bytes((J / f"{g}.mp3").read_bytes())
            narr.voice(dict(id=f"J{g}", brand="hcs"), None); (T / f"J{g}_voice.wav").rename(vw)
        ids = [k for k in E if E[k]["src"] == g]; tx = [r[1] for k in ids for r in E[k]["rows"]] + [ENDT]
        seg = align(vw, tx); i = 0
        for k in ids:
            n = len(E[k]["rows"]); out[k] = seg[i:i + n]; i += n
        out["end_" + g] = seg[-1]
    json.dump(out, open(J / "timing.json", "w")); return out


def cap(ep, i):
    """자막과 표시를 그린 투명 그림. 어두운 띠는 자막 뒤에만 둔다."""
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); r = ep["rows"][i]; ln, txt = r[0], r[2]
    lines = [[(s, j % 2 == 1) for j, s in enumerate(l.split("*")) if s] for l in txt.split("\n")]; d = ImageDraw.Draw(im)
    big = 104 if ln == 1 else 84; plain = ["".join(s for s, _ in l) for l in lines]; f = fit(d, plain, SB, big, 900, 56); lh = int(f.size * 1.36)
    cy = 1430 if ln == 4 else 1300; y0 = cy - lh * len(lines) // 2
    sh = Image.new("L", (W, HH), 0); ImageDraw.Draw(sh).rounded_rectangle((-80, y0 - 70, W + 80, y0 + lh * len(lines) + 70), radius=60, fill=150)
    im.paste(Image.new("RGBA", (W, HH), (8, 10, 9, 255)), (0, 0), sh.resize((135, 240)).filter(ImageFilter.GaussianBlur(9)).resize((W, HH), Image.BICUBIC)); d = ImageDraw.Draw(im)
    for a, l in enumerate(lines):
        x = 500 - tw(d, plain[a], f) // 2 + 20
        for s, g in l:
            d.text((x, y0 + a * lh), s, font=f, fill=GOLD if g else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0)); x += d.textlength(s, font=f)
    if ln == 4:
        lf = F(SB, 42); s = "홍책사 한 수"; w = tw(d, s, lf); yy = y0 - 100; d.rounded_rectangle((520 - w // 2 - 30, yy, 520 + w // 2 + 30, yy + 70), radius=35, fill=GOLD); d.text((520 - w // 2, yy + 5), s, font=lf, fill=(26, 30, 24))
    return im


def top(ep):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F(SR, 92 if ep.get("yrs") else 84); s = ep["tag"]; y = 262; g = F(SB, 50); pw = max(tw(d, s, f), tw(d, ep.get("yrs", ""), g) if ep.get("yrs") else 0) + 90
    d.rounded_rectangle((520 - pw // 2, y - 14, 520 + pw // 2, y + (216 if ep.get("yrs") else 132)), radius=26, fill=(16, 24, 20, 205), outline=GOLD + (255,), width=3)
    if ep.get("yrs"):
        w = tw(d, ep["yrs"], g); d.text((520 - w // 2, y), ep["yrs"], font=g, fill=GOLD); y += 66
    w = tw(d, s, f); d.text((520 - w // 2, y), s, font=f, fill=(255, 255, 255)); return im


def virt():
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F(SN, 28); w = tw(d, "가상인물", f)
    d.rounded_rectangle((64, 1010, 64 + w + 26, 1054), radius=9, fill=(0, 0, 0, 130)); d.text((77, 1012), "가상인물", font=f, fill=(238, 238, 238)); return im


def blend(fr, im, a=1.0, dy=0):
    x = np.asarray(im); al = x[..., 3]; ys = np.where(al.any(1))[0]
    if not len(ys): return fr
    y0, y1 = ys[0], ys[-1] + 1; t0 = y0 + dy; m = (al[y0:y1].astype(np.float32) * (a / 255))[..., None]
    fr[t0:t0 + y1 - y0] = (fr[t0:t0 + y1 - y0] * (1 - m) + x[y0:y1, :, :3] * m).astype(np.uint8); return fr


LUT = np.clip(((np.arange(256) / 255 - .5) * 1.05 + .5) * 255, 0, 255).astype(np.uint8)


def base(name):
    if name in FACE:
        im = cv2.cvtColor(cv2.imread(str(REFS / name)), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]; s = max(W * 1.35 / w, HH * 1.35 / h)
        return cv2.LUT(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), LUT)
    f = next(p for d in ("261224", "261221") for p in [H.parent / d / "src" / f"pexels_{name}.mp4"] if p.exists())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(f), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(HH, W, 3)


def view(b, name, t, dur, first, jump=1.0):
    """t초 때 화면. 첫 장면은 0.3초 안에 당겨 들어가고, 뒤는 천천히 민다."""
    h, w = b.shape[:2]; fit0 = max(W / w, HH / h)
    if name in FACE:
        fx, fy, z = FACE[name]; z = z * jump * (1 + .05 * t / max(dur, .1)); z *= 1 + (.16 * max(0, 1 - t / .3) ** 2 if first else 0)
    else:
        fx, fy, z = .5, .5, 1.0 + .06 * t / max(dur, .1)
    s = fit0 * z; vw, vh = W / s, HH / s; cx = min(max(fx * w, vw / 2), w - vw / 2); cy = min(max(fy * h + (.17 * vh if name in FACE else 0), vh / 2), h - vh / 2)
    return cv2.warpAffine(b, np.float32([[s, 0, W / 2 - cx * s], [0, s, HH / 2 - cy * s]]), (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def plan(k):
    tm = json.load(open(J / "timing.json")); ep = E[k]; g = ep["src"]; seg = tm[k]; e0, e1 = tm["end_" + g]; o = seg[0][0]
    st = [0.0] + [s - o + .05 - .06 for s, _ in seg[1:]]; tend = seg[-1][1] - o + .05 + .28; total = tend + max(3.0, e1 - e0 + 1.5)
    return ep, seg, (e0, e1), o, st, tend, total


def build(k):
    ep, seg, (e0, e1), o, st, tend, total = plan(k); y, sr = librosa.load(str(J / f"{ep['src']}_voice.wav"), sr=48000); v = np.zeros(int(total * sr))
    a = y[max(0, int((o - .03) * sr)):int((seg[-1][1] + .06) * sr)]; v[int(.02 * sr):int(.02 * sr) + len(a)] += a
    b = y[int((e0 - .03) * sr):int((e1 + .1) * sr)]; q = int((tend + .12) * sr); v[q:q + len(b)] += b[:len(v) - q]; vw = T / f"{k}_v.wav"; sf.write(vw, v, sr)
    ends = st[1:] + [tend]; shots = []
    for i, r in enumerate(ep["rows"]):
        if r[3]: shots.append([r[3], st[i], ends[i]])
        else: shots[-1][2] = ends[i]
    sp = dict(id=k, brand="hcs", music=("theme", "F"), voice_at=0.0)
    lead = [st[i] for i in range(1, len(st)) if ep["rows"][i][0] != ep["rows"][i - 1][0]]; mix = narr.mixdown(sp, vw, total, lead, tend)
    n = int(round(tend * FPS)); silent = T / f"{k}_a.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    caps = [cap(ep, i) for i in range(len(ep["rows"]))]; tp, vi = top(ep), virt(); cur = None; l1 = [st[i] for i, r in enumerate(ep["rows"]) if r[0] == 2][0]
    for f in range(n):
        t = f / FPS; s = next(x for x in shots if x[1] <= t + 1e-6 < x[2] or x is shots[-1])
        if cur != s[0]: cur, bs = s[0], base(s[0])
        i = max(j for j in range(len(st)) if st[j] <= t + 1e-6)
        jp = 1.13 if (s[0] in FACE and ((st[i] > s[1] + .05) or (s is shots[0] and s[2] > 1.9 and t > s[2] * .5))) else 1.0; fr = view(bs, s[0], t - s[1], s[2] - s[1], s is shots[0], jp); u = min(1, (t - st[i] + 1 / FPS) / .1) if i and ep["rows"][i][2] != ep["rows"][i - 1][2] else 1
        fr = blend(fr, vi); fr = blend(fr, caps[i], u, int(14 * (1 - u)))
        if t < l1: fr = blend(fr, tp)
        if f == int(.6 * FPS): Image.fromarray(fr).save(P / f"{k}_cover.jpg", quality=92)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait(); end = narr.endcard(dict(id=k, brand="hcs", end=dict(title=ENDT, body="내 생일로 2027 흐름 보기" if k != "C05_mom" else "엄마 생신으로 2027 흐름 보기", url="hongchaksa.kr/2027", small="재미와 자기 성찰을 위한 풀이예요.")), total - tend, T / f"{k}_e.mp4")
    (T / f"{k}.txt").write_text(f"file '{silent}'\nfile '{end}'\n"); jv = T / f"{k}_j.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(T / f"{k}.txt"), "-c", "copy", str(jv)], check=True); narr.loudnorm(jv, mix, P / f"{k}.mp4"); print("OK", k, round(total, 2), flush=True)


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "time":
        t = prep()
        for k in E: print(k, [(round(a - t[k][0][0], 2), round(b - t[k][0][0], 2), r[1][:9]) for (a, b), r in zip(t[k], E[k]["rows"])])
    if m == "still":
        L = []
        for k in sys.argv[2:]:
            ep, seg, _, o, st, tend, total = plan(k); nm = None
            for i, r in enumerate(ep["rows"]):
                nm = r[3] or nm; fr = view(base(nm), nm, .5, 2, False); fr = blend(blend(fr, virt()), cap(ep, i))
                if r[0] == 1: fr = blend(fr, top(ep))
                L.append(cv2.resize(fr, (324, 576), interpolation=cv2.INTER_AREA))
            while len(L) % 10: L.append(np.full((576, 324, 3), 30, np.uint8))
        Image.fromarray(np.vstack([np.hstack(L[i:i + 10]) for i in range(0, len(L), 10)])).save("/tmp/jik.jpg", quality=86)
    if m == "build":
        for k in sys.argv[2:] or E: build(k)
