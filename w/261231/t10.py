# 2026-12-31 새해 첫날 표: 1월 1일 아침, 띠별로 먼저 할 일. 유튜브와 페이스북용. 화면 틀은 w/261230/v9.py와 같다.
# 고른 법: 내 띠의 기운을 낳아 주는 기운(오행 상생)에 드는 집안일. 쥐, 돼지(물)는 쇠, 호랑이, 토끼(나무)는 물, 뱀, 말(불)은 나무, 소, 용, 양, 개(흙)는 불, 원숭이, 닭(쇠)은 흙.
# 사용: python3 t10.py still | build
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "261230"), str(H.parent / "261227")]
import v8
from v8 import W, HH, BK, SN, GOLD, F, fit, tw, Image, ImageDraw, REFS, jik7, np, cv2
v8.T, v8.P = H / "tmp", H / "pub"; v8.T.mkdir(exist_ok=True)
ROWS = [("쥐", "동전 꺼내 모으기"), ("소", "떡국 물 올리기"), ("호랑이", "물 한 잔 마시기"), ("토끼", "화분에 물 주기"), ("용", "동쪽 창문 열기"), ("뱀", "새 달력 걸기"),
        ("말", "나무 한 번 안아 주기"), ("양", "햇볕 5분 쬐기"), ("원숭이", "신발 흙 털기"), ("닭", "흙길 10분 걷기"), ("개", "방마다 불 켜기"), ("돼지", "문고리 닦기")]
E = {"T01_morning0101": dict(l1="1월 1일 아침", l2="띠별로 먼저 할 일", kind="days", pic="sun", rows=ROWS, v=str(H / "voice/t0101.wav"))}
def table(e):
    im = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f1, f2 = fit(d, e["l1"], BK, 128, 980), fit(d, e["l2"], BK, 128, 980)
    for s, f, y, c in ((e["l1"], f1, 80, (255, 255, 255)), (e["l2"], f2, 228, GOLD)): d.text(((W - tw(d, s, f)) // 2, y), s, font=f, fill=c, stroke_width=9, stroke_fill=(4, 10, 8))
    top, rh = v8.TOP + 8, 91
    for k, (z, a) in enumerate(e["rows"]):
        y = top + k * rh; d.rounded_rectangle((36, y + 2, 1044, y + rh - 3), radius=14, fill=(14, 40, 32, 246) if k % 2 else (7, 22, 18, 246)); cy = y + rh // 2
        def put(x, s, f, c): d.text((x, cy - int(f.size * .745)), s, font=f, fill=c)
        put(64, z + "띠", F(BK, 62), (255, 255, 255)); put(408, a, fit(d, a, BK, 66, 610), GOLD)
    yb = top + 12 * rh + 12; fc = Image.open(REFS / jik7.N).convert("RGB"); w, h = fc.size; cx, cy, q = .5 * w, .397 * h, .463 * w
    c = fc.crop((int(cx - q), int(cy - q), int(cx + q), int(cy + q))).resize((116, 116), Image.LANCZOS); m = Image.new("L", (116, 116), 0); ImageDraw.Draw(m).ellipse((2, 2, 114, 114), fill=255)
    d.rounded_rectangle((36, yb, 1044, yb + 136), radius=68, fill=(5, 14, 11, 238), outline=GOLD + (255,), width=3); im.paste(c, (48, yb + 10), m); d.ellipse((46, yb + 8, 166, yb + 128), outline=GOLD + (255,), width=3)
    d.text((188, yb - 2), "생일로는 무료로 봐 드려요", font=F(BK, 46), fill=(255, 255, 255)); d.text((188, yb + 56), "hongchaksa.kr/2027", font=F(BK, 52), fill=GOLD)
    s = "홍책사는 가상인물, 띠로 보는 재미와 자기 성찰 풀이예요"; f = F(SN, 29); d.text(((W - tw(d, s, f)) // 2, yb + 142), s, font=f, fill=(226, 230, 224), stroke_width=4, stroke_fill=(4, 10, 8))
    return im, top, rh
v8.E.clear(); v8.E.update(E); v8.table = table
if __name__ == "__main__":
    k = "T01_morning0101"
    if sys.argv[1] == "still": Image.fromarray(v8.build(k, True)).save(v8.T / "t01.jpg", quality=90)
    else: v8.build(k)
