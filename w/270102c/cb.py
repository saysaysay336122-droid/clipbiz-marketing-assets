"""클립비즈 한 답 쇼츠(2027-01-02). 실제 사진 위에 질문 한 줄, 이어서 답 하나와 줄 두세 개. 10.5초. 얼굴 합성과 목소리 없음.
사용: python3 cb.py still | build ID..."""
import sys, pathlib, subprocess, numpy as np, cv2, soundfile as sf, pyloudnorm as pl
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; W, HH, FPS, TOT, CUT = 1080, 1920, 30, 10.5, 3.0
def F(n, s): return ImageFont.truetype(str(H.parent / "270102b/font" / f"Pretendard-{dict(K='Black', E='ExtraBold', B='Bold', S='SemiBold', M='Medium')[n]}.otf"), s)
_D = ImageDraw.Draw(Image.new("L", (8, 8))); tw = lambda s, f: _D.textlength(s, font=f)
def fit(s, n, z, mw):
    while tw(s, F(n, z)) > mw: z -= 2
    return z
INK, MUTE, OR, PAPER, NAVY = (20, 27, 40), (104, 112, 126), (214, 78, 16), (250, 249, 246), (13, 31, 58)
AG = "최종 인정은 한국장애인고용공단이 합니다"
T = dict(
 AN06=dict(c2=0.51, cx=0.5, ph="AN06", cy=.36, h=["똑같이 2억 원을 맡겼는데", "감면액이 다릅니다"], a=["거래처에서 일하는", "장애인근로자 수 차이입니다"], r=[("5명", "1년 1,554만 원"), ("10명", "1년 3,108만 원"), ("20명", "1년 6,216만 원")], n=["거래처 매출 10억 원, 우리 거래 2억 원일 때 예상 참고액(2026년 기준)", "한도는 부담금의 90%와 도급액의 50% 가운데 작은 금액", AG], f="ansimclip.kr", b="안심클립"),
 IN02=dict(c2=0.17, cx=0.5, ph="IN02", cy=.30, h=["옆에서 일을 도울 사람", "회사가 뽑아야 할까요"], a=["나라에서", "근로지원인을 보내 줍니다"], r=[("시간", "하루 8시간, 주 40시간 안"), ("직원 부담", "1시간 300원"), ("신청", "직원이 공단에")], n=["중증장애인 직원이 회사 동의를 받아 신청합니다. 시간은 공단이 평가합니다", "근로지원인 1명이 직원 1명을 도울 때(장애인고용촉진법 제19조의2)"], f="hiclip.kr", b="하이클립"),
 MN02=dict(c2=0.5, cx=0.42, ph="m30335251", cy=.5, h=["같은 기계인데", "누구는 값을 깎입니다"], a=["먼저 보여 준 매물이", "덜 깎입니다"], r=[("하나", "명판 사진"), ("둘", "30초 가동 영상"), ("셋", "정비 이력"), ("넷", "반출 조건")], n=["사는 쪽이 상태를 모르면 값부터 깎습니다", "거래 여부와 가격, 조건은 판매기업과 구매기업이 협의해 정합니다"], f="clipmarket.kr", b="클립마켓"),
 AN04=dict(c2=0.52, cx=0.5, ph="AN04", cy=.5, h=["거래처와 6개월 계약하면", "감면이 안 됩니다"], a=["계약서에 이 세 줄이", "있어야 합니다"], r=[("하나", "도급 내용과 끝내는 때"), ("둘", "보수 산출 내역"), ("셋", "계약 기간 1년 이상")], n=["연계고용에 따른 부담금 감면기준 제3조(민간 기업)", AG], f="ansimclip.kr", b="안심클립"),
 AN01=dict(c2=0.42, cx=0.5, ph="AN01", cy=.42, h=["장애인 직원이 없는 달", "부담금은 얼마일까요"], a=["모자란 인원 1명마다", "최저임금만큼 냅니다"], r=[("0명인 달", "2,156,880원"), ("4분의 3 이상 고용", "1,295,000원")], n=["의무 인원보다 모자란 1명당 한 달 금액(장애인고용촉진법 제33조)", "2026년 고용분, 2027년 1월 신고 기준"], f="ansimclip.kr", b="안심클립"),
 IN01=dict(c2=0.5, cx=0.36, ph="IN01", cy=.52, h=["장애가 있는지", "검사부터 하자고요"], a=["채용 전 의학적 검사는", "법으로 금지입니다"], r=[("이 말 대신", "어디가 불편하세요"), ("이렇게", "무엇이 있으면 편하세요")], n=["장애인차별금지법 제12조(의학적 검사의 금지), 제11조(정당한 편의)"], f="hiclip.kr", b="하이클립", strike=0),
 IC02=dict(c2=0.5, cx=0.5, ph="IC02", cy=.5, h=["'운전면허 필수'", "꼭 있어야 하는 줄인가요"], a=["공고에는 직무에", "필요한 것만 남깁니다"], r=[("하는 일", "서류 스캔, 택배 접수"), ("시간", "조정할 수 있는 범위"), ("장소", "재택이 되는 날 수")], n=["'사무 보조' 한 줄보다 하루에 하는 일을 적으면 지원이 쉬워집니다"], f="hiclip.kr", b="하이클립"))
ease = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3
def pre(im): a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; return a[..., :3] * al, 1 - al
class S:
    def __init__(s, k):
        s.e = e = T[k]; b = cv2.cvtColor(cv2.imread(str(H / f"ph/{e['ph']}.jpg")), cv2.COLOR_BGR2RGB); q = max((W * 1.10) / b.shape[1], (HH * 1.06) / b.shape[0]); s.b = cv2.resize(b, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC).astype(np.float32)
        y = np.arange(HH) / HH; s.g = (.92 - .74 * np.clip((y - .40) / .24, 0, 1) ** 1.2)[:, None, None]; s.P = 660
        im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); z = min(fit(e["h"][0], "E", 104, 900), 104); z2 = fit(e["h"][1], "K", 124, 900); d.text((76, 1180), e["h"][0], font=F("E", z), fill=(255, 255, 255, 255), anchor="lm"); d.text((76, 1180 + 150), e["h"][1], font=F("K", z2), fill=(255, 176, 92, 255), anchor="lm"); s.hk = pre(im)
        h = HH - s.P; im = Image.new("RGB", (W, h), PAPER); d = ImageDraw.Draw(im); z = min(fit(e["a"][0], "E", 84, 880), fit(e["a"][1], "E", 84, 880)); d.text((76, 100), e["a"][0], font=F("E", z), fill=INK, anchor="lm"); d.text((76, 100 + 108), e["a"][1], font=F("E", z), fill=OR, anchor="lm"); s.base = np.asarray(im).astype(np.float32); s.rows = []; n = len(e["r"]); y0 = 300; rh = 118 if n >= 4 else 138 if n == 3 else 156
        for i, (l, v) in enumerate(e["r"]):
            r = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(r); yy = y0 + rh * i; d.rectangle((76, yy, 950, yy + 2), fill=(20, 27, 40, 60)); lw = max(tw(a, F("B", 42)) for a, _ in e["r"]); lx = 76 + max(190, int(lw) + 44); d.text((76, yy + rh // 2 + 2), l, font=F("B", 42), fill=MUTE + (255,), anchor="lm"); vz = fit(v, "E", 66, 950 - lx); st = e.get("strike") == i; d.text((lx, yy + rh // 2), v, font=F("E", vz), fill=(150, 155, 165, 255) if st else INK + (255,), anchor="lm")
            if st: d.rectangle((lx - 4, yy + rh // 2 - 1, lx + tw(v, F("E", vz)) + 4, yy + rh // 2 + 5), fill=OR + (255,))
            s.rows.append(pre(r))
        r = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(r); yy = y0 + rh * n; d.rectangle((76, yy, 950, yy + 2), fill=(20, 27, 40, 60)); yy += 44
        for t in e["n"]: d.text((76, yy), t, font=F("M", fit(t, "M", 35, 880)), fill=MUTE + (255,), anchor="lm"); yy += 48
        yy += 30; d.text((76, yy + 4), e["b"], font=F("B", 42), fill=INK + (255,), anchor="lm"); d.text((76 + tw(e["b"], F("B", 42)) + 20, yy + 4), e["f"], font=F("B", 42), fill=OR + (255,), anchor="lm"); s.rows.append(pre(r)); s.end = s.P + yy + 30
    def frame(s, t):
        b = s.b; z = 1 + .045 * t / TOT; u = ease((t - CUT) / .55); cw, ch = W / z, HH / z; x = np.clip(b.shape[1] * s.e['cx'] - cw / 2, 0, b.shape[1] - cw); y = np.clip(b.shape[0] * s.e["cy"] - ch / 2, 0, b.shape[0] - ch); y2 = np.clip(b.shape[0] * s.e["c2"] - s.P / 2 / z, 0, b.shape[0] - s.P / z); y = y + (y2 - y) * u; M = np.float32([[z, 0, -x * z], [0, z, -y * z]]); fr = cv2.warpAffine(b, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); g = s.g + (.95 - s.g) * u; fr = fr * g + np.array(NAVY, np.float32) * (1 - g) * .55
        if t < CUT + .3: p, q = s.hk; a = 1 - np.clip((t - CUT) / .22, 0, 1); fr = fr * (1 - a * (1 - q)) + p * a
        if u > 0:
            top = int(HH - (HH - s.P) * u); v = s.base.copy()
            for i, (p, q) in enumerate(s.rows):
                a = np.clip((t - (CUT + .75 + .45 * i)) / .25, 0, 1)
                if a > 0: v = v * (1 - a * (1 - q)) + p * a
            fr[top:] = v[:HH - top]
        return np.clip(fr, 0, 255).astype(np.uint8)
def sound(k):
    m, sr = sf.read(H.parent / "270102/tmp/loop_C.wav"); x = np.tile(np.asarray(m), (2, 1))[:int(TOT * sr)]; f = int(.5 * sr); x[-f:] *= np.linspace(1, 0, f)[:, None]; x = x * 10 ** ((-16 - pl.Meter(sr).integrated_loudness(x)) / 20); pk = np.abs(x).max(); o = H / f"tmp/{k}.wav"; sf.write(o, x * min(1, 10 ** (-1.8 / 20) / pk), sr, subtype="PCM_24"); return o
if __name__ == "__main__":
    ks = [k for k in T if not sys.argv[2:] or k in sys.argv[2:]]
    if sys.argv[1] == "still":
        o = Image.new("RGB", (len(ks) * 300, 2 * 530), "white")
        for i, k in enumerate(ks):
            s = S(k); print(k, s.end)
            for j, t in enumerate((.5, 8)): o.paste(Image.fromarray(s.frame(t)).resize((294, 523), Image.LANCZOS), (i * 300, j * 530))
        o.save("/home/claude/wk3/cbn.jpg", quality=92)
    else:
        for k in ks:
            s = S(k); out = H / f"pub/{k}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostats", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-", "-i", str(sound(k)), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
            for f in range(int(TOT * FPS)): p.stdin.write(s.frame(f / FPS).tobytes())
            p.stdin.close(); p.wait(); Image.fromarray(s.frame(0)).save(H / f"pub/{k}.jpg", quality=93); print("OK", k, flush=True)
