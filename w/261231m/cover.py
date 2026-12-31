# 표지: 원본 한 장면에 제목. python3 cover.py (가운데 3:4로 잘려도 글자와 얼굴이 남게 y 260~1660 안에 둔다)
import sys; from cut import *
def cover(src, t, lines, out, gamma=1.0, lift=None, zoom=None, sat=1.0, y0=1010, dk=.72):
    f = read(src, t, 1)[0]
    if zoom:
        q, cx, cy = zoom; f = cv2.warpAffine(f, np.float32([[q, 0, cx * (1 - q)], [0, q, cy * (1 - q)]]), (W, HH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    f = cv2.LUT(f, (np.power(np.arange(256) / 255, 1 / gamma) * 255).astype(np.uint8))
    h = cv2.cvtColor(f, cv2.COLOR_RGB2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * sat, 0, 255); f = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32)
    if lift:
        cx, cy, r, g = lift; m = np.exp(-(((x - cx) / r) ** 2 + ((y - cy) / r) ** 2))[..., None]; f = f * (1 + (g - 1) * m)
    f *= 1 - dk * np.clip((y[..., None] - y0) / 330, 0, 1); f = blend(np.clip(f, 0, 255), layer(lines), 1)
    Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(out, quality=94, subsampling=0)
V = ("가상인물", 540, 1640, 34, (225, 225, 225), "SA")
C = {
 "reaper2027_cover2": dict(src="reaper_v2", t=26.85, gamma=1.16, lift=(1000, 900, 330, 1.35), sat=1.08, lines=[("저승사자를", 540, 1222, 148, WH, "SE"), ("이긴 할머니", 540, 1400, 180, GO, "SE"), ("무기는 떡국 한 그릇", 540, 1560, 64, WH, "SB"), V]),
 "meeting2027_cover2": dict(src="meeting_v1", t=10.45, gamma=1.22, sat=1.06, zoom=(1.18, 500, 560), lines=[("저승사자들의", 540, 1222, 146, WH, "SE"), ("월요 회의", 540, 1400, 196, GO, "SE"), ("안건, 30년째 못 데려온 할머니", 540, 1560, 58, WH, "SB"), V]),
}
if __name__ == "__main__":
    for k in sys.argv[1:] or C: c = dict(C[k]); cover(c.pop("src"), c.pop("t"), c.pop("lines"), str(H / f"pub/{k}.jpg"), **c)
