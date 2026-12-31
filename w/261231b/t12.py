# 2027년 3월 표(2026-12-31): 주간 순위 네 편, 4월 운 순위, 4월 좋은 날, 봄 손 없는 날. 화면은 w/261230/v9.py와 같다. 낭독은 앞서 만든 파일에서 날짜 없는 부분만 잘라 쓴다(새로 만들지 않음).
# 사용: python3 t12.py still | build [ID ...]
import sys
from pathlib import Path
from datetime import date
H = Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "261230"), str(R / "261227"), str(R / "261224")]
import v9, v8, calc9 as C, week as K
from v8 import W, HH, BK, SN, GOLD, F, fit, tw, Image, ImageDraw, REFS, jik7, np, cv2
v8.T, v8.P = H / "tmp", H / "pub"; T9 = v9.table
APR = [z for _, _, z in sorted((-C.sc(i, 4), C.BASE.index(z), z) for i, z in enumerate(C.Z))]   # 4월은 용(진)의 달. 짝 3, 같은 편 2, 이웃 1, 원진 -1, 충 -3. 2월, 3월 표와 같은 규칙
SON = [x for m in (3, 4, 5) for x in K.son(2027, m) if (x[0], x[1]) <= (5, 5)]; assert len(SON) == 12, len(SON)
E = {
 "W01_week0308": dict(v9.lw(date(2027, 3, 8), "3월 8일부터 14일"), v="week"), "W02_week0315": dict(v9.lw(date(2027, 3, 15), "3월 15일부터 21일"), v="week"),
 "W03_week0322": dict(v9.lw(date(2027, 3, 22), "3월 22일부터 28일"), v="week"), "W04_week0329": dict(v9.lw(date(2027, 3, 29), "3월 29일부터 4월 4일"), v="week"),
 "R04_apr": dict(l1="2027년 4월", l2="운이 좋은 띠 순위", rank=APR, v="rank"), "D04_aprdays": dict(v9.gd(2027, 4), v="days"),
 "S04_son": dict(l1="3월부터 어린이날까지", l2="손 없는 날 열두 번", kind="days", pic="road", rows=[(f"{m}월 {d}일 {w}", f"음력 {lm}월 {ld}일", w in "토일" or (m, d) == (5, 5)) for m, d, w, lm, ld, _ in SON], v="son")}
for e in E.values(): e["v"] = str(H / f"voice/{e['v']}.wav")
def table(e):
    if e["l2"][:1] != "손": return T9(e)
    im, top, rh = T9(dict(e, rows=[("", "", "")] * 12, heads=("", ""))); im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)) if False else im; d = ImageDraw.Draw(im); h = F(BK, 42)
    d.rounded_rectangle((36, v8.TOP - 2, 1044, v8.TOP + 58), radius=14, fill=(8, 30, 24, 255)); d.text((90, v8.TOP), "날짜", font=h, fill=(230, 234, 226)); d.text((640, v8.TOP), "음력", font=h, fill=(230, 234, 226))
    for k, (a, b, w) in enumerate(e["rows"]):
        y = top + k * rh; d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(96, 70, 14, 255) if w else ((14, 40, 32, 255) if k % 2 else (7, 22, 18, 255)), outline=GOLD + (255,) if w else None, width=3); cy = y + rh // 2
        for x, s, f, c in ((78, a, F(BK, 58), GOLD if w else (255, 255, 255)), (600, b, F(BK, 48), (214, 222, 214))): d.text((x, cy - int(f.size * .745)), s, font=f, fill=c)
    return im, top, rh
v8.E.clear(); v8.E.update(E); v8.table = table
if __name__ == "__main__":
    ks = sys.argv[2:] or list(E)
    if sys.argv[1] == "still": Image.fromarray(np.hstack([cv2.resize(v8.build(k, True), (400, 711), interpolation=cv2.INTER_AREA) for k in ks])).save("/tmp/t12.jpg", quality=90); [print(k, E[k].get("rank") or E[k]["rows"]) for k in ks]
    else:
        for k in ks: v8.build(k)
