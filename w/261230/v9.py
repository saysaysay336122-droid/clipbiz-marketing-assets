# 2026-12-30 새 순위표와 달력 표(v9). 화면과 길이는 w/261227/v8.py와 같고, 아래 칸만 무료 결과 주소로 바꿨다(주소가 화면에 있을 때 사이트로 오는지 시험).
# 사용: python3 v9.py still [ID ...] | build [ID ...]
import sys
from pathlib import Path
from datetime import date
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.path.insert(0, str(H.parent / "261227"))
import v8
from v8 import W, HH, BK, SN, GOLD, F, fit, tw, Y, Image, ImageDraw, REFS, jik7, np, cv2
import calc9 as C
v8.T, v8.P = H / "tmp", H / "pub"
def mw(a, l1): return dict(l1=l1, l2="재물운 좋은 띠 순위", rank=[r[2] for r in C.money(a)])
def lw(a, l1): return dict(l1=l1, l2="운이 좋은 띠 순위", rank=[r[3] for r in C.luck(a)])
def gd(y, m): g = C.good(y, m); return dict(l1=f"{y}년 {m}월", l2="내 띠 좋은 날", kind="days", pic="sun", heads=("좋은 날", "쉬어 갈 날"), rows=[(z, " ".join(map(str, g[z][0])), " ".join(map(str, g[z][1]))) for z in C.Z])
# 재물 달: 달 글자가 내 띠의 재물(내가 다스리는 기운)이면 좋은 달, 내 띠와 같은 기운이면 나눠 쓰는 달. 2월(인)부터 12월(자)까지
MZ = {m: (m % 12) for m in range(2, 13)}   # 2월 인(2) ... 11월 해(11), 12월 자(0)
def cm():
    r = []
    for i, z in enumerate(C.Z):
        a = [m for m, b in MZ.items() if C.EL_Z[b] == C.CAI[C.EL_Z[i]]]; k = [m for m, b in MZ.items() if C.EL_Z[b] == C.EL_Z[i]]; r.append((z, " ".join(f"{m}월" for m in a), " ".join(f"{m}월" for m in k)))
    return dict(l1="2027년 재물운", l2="좋은 달, 지킬 달", kind="days", pic="store", heads=("좋은 달", "지갑 지킬 달"), rows=r, fz=43)
E = {
 "M01_money0108": dict(mw(date(2027, 1, 8), "1월 8일부터 14일"), v="voice/01.wav"),
 "M02_money0115": dict(mw(date(2027, 1, 15), "1월 15일부터 21일"), v="voice/02.wav"),
 "M03_money0122": dict(mw(date(2027, 1, 22), "1월 22일부터 28일"), v="voice/03.wav"),
 "M04_money0129": dict(mw(date(2027, 1, 29), "1월 29일부터 2월 4일"), v="voice/04.wav"),
 "J06_week0208": dict(lw(date(2027, 2, 8), "2월 8일부터 14일"), v="voice/05.wav"),
 "J07_week0215": dict(lw(date(2027, 2, 15), "2월 15일부터 21일"), v="voice/06.wav"),
 "J08_week0301": dict(lw(date(2027, 3, 1), "3월 1일부터 7일"), v="voice/07.wav"),
 "D02_febdays": dict(gd(2027, 2), v="voice/08.wav"),
 "D03_mardays": dict(gd(2027, 3), v="voice/09.wav"),
 "C01_moneymonth": dict(cm(), v="voice/10.wav"),
}
for e in E.values(): e["v"] = str(H / e["v"])
def table(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); days = e.get("kind") == "days"
    f1, f2 = fit(d, e["l1"], BK, 122, 980), fit(d, e["l2"], BK, 122, 980)
    for s, f, y, c in ((e["l1"], f1, 86, (255, 255, 255)), (e["l2"], f2, 228, GOLD)): d.text(((W - tw(d, s, f)) // 2, y), s, font=f, fill=c, stroke_width=9, stroke_fill=(4, 10, 8))
    rows = e["rows"] if days else e["rank"]; top = v8.TOP + (62 if days else 0); rh = 85 if days else v8.RH
    if days:
        h = F(BK, 42); d.rounded_rectangle((36, v8.TOP - 2, 1044, v8.TOP + 58), radius=14, fill=(8, 30, 24, 255))
        for s, x, c in (("띠", 110, (230, 234, 226)), (e["heads"][0], 430, GOLD), (e["heads"][1], 760, (250, 170, 140))): d.text((x, v8.TOP), s, font=h, fill=c)
    for k, r in enumerate(rows):
        y = top + k * rh; g = not days and k < 3
        d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(96, 70, 14, 250) if g else ((14, 40, 32, 246) if k % 2 else (7, 22, 18, 246)), outline=GOLD + (255,) if g else None, width=3)
        cy = y + rh // 2
        def put(x, s, f, c, mid=False): d.text((x - (tw(d, s, f) // 2 if mid else 0), cy - int(f.size * .745)), s, font=f, fill=c)
        if days:
            put(58, r[0] + "띠", F(BK, 58), (255, 255, 255)); a = F(BK, e.get("fz", 54))
            for s, x, w, c in ((r[1], 330, 118, GOLD), (r[2], 700, 112, (255, 196, 170))):
                for j, z in enumerate(s.split()): put(x + w * j + w // 2, z, a, c, True)
        else:
            put(112, f"{k + 1}위", F(BK, 54), GOLD, True); put(196, r + "띠", F(BK, 62), (255, 255, 255))
            for j, z in enumerate(Y[r].split()[:4]): put(536 + 140 * j, z, F(BK, 70), (255, 255, 255) if j % 2 else GOLD, True)
    yb = top + 12 * rh + 12
    fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, q = .5 * w, .397 * h, .463 * w
    c = fc.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((116, 116), Image.LANCZOS); m = Image.new("L", (116, 116), 0); ImageDraw.Draw(m).ellipse((2, 2, 114, 114), fill=255)
    d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(5, 14, 11, 238), outline=GOLD + (255,), width=3); im.paste(c, (48, yb + 10), m); d.ellipse((46, yb + 8, 166, yb + 128), outline=GOLD + (255,), width=3)
    d.text((188, yb - 2), "생일로는 무료로 봐 드려요", font=F(BK, 46), fill=(255, 255, 255)); d.text((188, yb + 56), "hongchaksa.kr/2027", font=F(BK, 52), fill=GOLD)
    s = "홍책사는 가상인물, 띠로 보는 재미와 자기 성찰 풀이예요"; f = F(SN, 29); d.text(((W - tw(d, s, f)) // 2, yb + 142), s, font=f, fill=(226, 230, 224), stroke_width=4, stroke_fill=(4, 10, 8))
    return im, top, rh
v8.E.clear(); v8.E.update(E); v8.table = table
if __name__ == "__main__":
    if sys.argv[1] == "still": Image.fromarray(np.hstack([cv2.resize(v8.build(k, True), (540, 960), interpolation=cv2.INTER_AREA) for k in (sys.argv[2:] or list(E)[:4])])).save("/tmp/v9.jpg", quality=92)
    else:
        for k in sys.argv[2:] or E: v8.build(k)
