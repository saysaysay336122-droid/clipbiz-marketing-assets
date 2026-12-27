import sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "261224c"), str(H.parent / "261213"), str(H.parents[1] / "tools")]
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import jik7
from jik7 import REFS, tw
BK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; SE = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"; SN = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
F = lambda p, s: ImageFont.truetype(p, s, index=1); GOLD = (250, 206, 96)
def face(sz, src=jik7.N, c=(.50, .425, .36)):
    im = Image.open(REFS / src).convert("RGB"); w, h = im.size; r = c[2] * w; x, y = c[0] * w, c[1] * h
    return im.crop((int(x - r), int(y - r), int(x + r), int(y + r))).resize((sz, sz), Image.LANCZOS)
def circ(sz, ring):
    m = Image.new("L", (sz * 2, sz * 2), 0); ImageDraw.Draw(m).ellipse((ring, ring, sz * 2 - ring, sz * 2 - ring), fill=255); return m.resize((sz, sz), Image.LANCZOS)
def wide(W, HH, name="sun", yc=.36, dark=.62):
    im = Image.open(next(Path("/mnt/user-data/uploads/Downloads").glob("Sunrise*"))).convert("RGB"); s = W / im.width; im = im.resize((W, round(im.height * s)), Image.LANCZOS); y = int(im.height * yc - HH / 2); im = im.crop((0, y, W, y + HH)); return Image.blend(Image.new("RGB", im.size, (6, 18, 15)), im, dark)
def shade(im, box, a, r=60):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle(box, radius=r, fill=a); m = m.filter(ImageFilter.GaussianBlur(40)); im.paste(Image.new("RGB", im.size, (5, 16, 13)), (0, 0), m)
def put(im, x, y, fs, L):
    d = ImageDraw.Draw(im)
    for s, f, c, dy in L: d.text((x, y), s, font=f, fill=c, stroke_width=max(3, fs // 26), stroke_fill=(4, 12, 10)); y += dy
def ringed(im, sz, x, y):
    im.paste(face(sz), (x, y), circ(sz, 10)); ImageDraw.Draw(im).ellipse((x, y, x + sz, y + sz), outline=GOLD, width=9)
# 유튜브 배너 2560x1440, 휴대폰에 보이는 가운데 1546x423
b = wide(2560, 1440, yc=.335); shade(b, (440, 470, 2120, 970), 215); ringed(b, 372, 548, 534)
put(b, 990, 520, 100, [("홍책사", F(SE, 128), (255, 255, 255), 168), ("저녁마다 열두 띠 순위 하나", F(BK, 82), GOLD, 112), ("2027년, 내 띠는 몇 위일까요?", F(SN, 56), (236, 240, 232), 0)]); d = ImageDraw.Draw(b); d.text((990 + tw(d, "홍책사", F(SE, 128)) + 26, 622), "가상인물", font=F(SN, 34), fill=(206, 212, 204)); b.save(H / "brand/youtube_banner.jpg", quality=93)
b.crop((507, 508, 2053, 931)).save(H / "brand/_yt_safe.jpg", quality=90)
# 페이스북 표지 1640x624(가운데 1110x624가 휴대폰, 아래 가운데는 프로필 사진이 덮어 y 480 위에만 글자)
f = wide(1640, 624, yc=.30); shade(f, (290, 40, 1350, 470), 205, 80); d = ImageDraw.Draw(f)
def mid(s, fo, c, y): d.text(((1640 - tw(d, s, fo)) // 2, y), s, font=fo, fill=c, stroke_width=4, stroke_fill=(4, 12, 10))
mid("홍책사", F(SE, 128), (255, 255, 255), 52); mid("저녁마다 열두 띠 순위 하나", F(BK, 84), GOLD, 226); mid("2027년, 내 띠는 몇 위일까요?", F(SN, 56), (236, 240, 232), 356)
d.text(((1640 + tw(d, "홍책사", F(SE, 128))) // 2 + 24, 158), "가상인물", font=F(SN, 34), fill=(206, 212, 204)); f.save(H / "brand/facebook_cover.jpg", quality=93)
# 프로필 800x800: 얼굴, 금테, 붉은 바둑알 하나
p = face(800, jik7.N, (.50, .425, .385)); d = ImageDraw.Draw(p); d.ellipse((8, 8, 792, 792), outline=GOLD, width=18)
o = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); q = ImageDraw.Draw(o); q.ellipse((552, 560, 684, 692), fill=(150, 20, 22, 255), outline=(255, 240, 220, 255), width=6); q.ellipse((580, 582, 622, 610), fill=(255, 200, 190, 120)); p.paste(o, (0, 0), o); p.save(H / "brand/profile.jpg", quality=95)
S = Image.new("RGB", (1700, 1500), (240, 240, 240)); S.paste(b.resize((1280, 720)), (20, 20)); S.paste(Image.open(H / "brand/_yt_safe.jpg").resize((773, 212)), (20, 760)); S.paste(f.resize((1000, 380)), (20, 1000)); S.paste(p.resize((340, 340)), (1330, 20)); m = circ(120, 0); S.paste(p.resize((120, 120)), (1340, 400), m); S.paste(p.resize((60, 60)), (1490, 430), circ(60, 0)); S.save("/tmp/brand.jpg", quality=88)
