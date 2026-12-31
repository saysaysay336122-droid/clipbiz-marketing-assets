# 표지: 원본 한 장면에 제목 두 줄. python3 cover.py
import sys; from cut import *
def cover(src, t, lines, out, gamma=1.0, tag=None):
    f = read(src, t, 1)[0]; f = cv2.LUT(f, (np.power(np.arange(256) / 255, 1 / gamma) * 255).astype(np.uint8)).astype(np.float32); y = np.arange(HH)[:, None, None]; f *= 1 - .55 * np.clip((y - 1050) / 350, 0, 1)
    for L in ([tag] if tag else []) + [lines]: f = blend(f, layer(L), 1)
    Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).save(H / f"pub/{out}_cover.jpg", quality=93)
if __name__ == "__main__":
    cover("reaper_v2", 20.62, [("저승사자가", 540, 1290, 118, WH, "SE"), ("해마다 지는 할머니", 540, 1440, 112, GO, "SE")], "reaper2027", 1.08, [("가상인물", 935, 760, 36, (245, 245, 245), "SA")])
