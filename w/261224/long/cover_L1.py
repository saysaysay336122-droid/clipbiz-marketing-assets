import sys
from render_L1 import *
C = (1280, 720)
im = cv2.cvtColor(cv2.imread(str(ROOT / "w/refs_backup_261213/mcp_e8d97cce5d5d43f2b3e5db59bce311dd.jpg")), cv2.COLOR_BGR2RGB)
h, w = im.shape[:2]; pw = 520; ph = 720; s = pw * 1.06 / w
p = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y = int(p.shape[0] * .10); x = (p.shape[1] - pw) // 2
bg = cv2.resize(backdrop(im), C); g = np.zeros((720, 1280, 1), np.float32)
full = bg.copy(); full[:, 1280 - pw:] = p[y:y + 720, x:x + pw]
a = np.clip((np.arange(1280) - (1280 - pw)) / 130, 0, 1)[None, :, None]
o = Image.fromarray((full * a + bg * (1 - a)).astype(np.uint8)); d = ImageDraw.Draw(o)
def t(x, y, s, f, c): d.text((x, y), s, font=f, fill=c, stroke_width=3, stroke_fill=(6, 14, 12))
t(52, 36, "2027년", F(SANS_B, 84), GOLD)
t(46, 126, "띠 순위", F(SERIF, 208), (255, 255, 255))
d.rectangle((52, 424, 748, 560), fill=GOLD); f = F(SANS_B, 88); d.text((52 + (696 - tw(d, "1위는 맨 끝에", f)) / 2, 424), "1위는 맨 끝에", font=f, fill=(12, 24, 20))
t(52, 584, "43년생부터 02년생까지", F(SANS_B, 60), (255, 255, 255))
d.rectangle((1112, 650, 1262, 700), fill=(9, 20, 17)); d.text((1125, 654), "가상인물", font=F(SANS_B, 31), fill=FG)
o.save(HERE.parent / "pub/L1_2027_rank_long_cover.jpg", quality=92); o.resize((320, 180), Image.LANCZOS).save("/tmp/c_s.jpg", quality=90)
