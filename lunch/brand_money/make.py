"""'내 돈에 생긴 일' 계정 그림. 통장에 찍힌 내역처럼 보이게 한다. 프로필 1080, 유튜브 배너 2560x1440, 페이스북 표지 1640x924"""
import sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
from PIL import Image, ImageDraw
from lunch import F, tw
BG, PAPER, INK, RED, GR, YEL = (64, 40, 138), (247, 245, 239), (24, 20, 40), (206, 34, 52), (128, 122, 140), (255, 214, 51)
ROWS = [("금리", "예금 이자, 대출 이자"), ("집", "전세, 월세, 청약"), ("주식", "지수, 배당, 세금"), ("코인", "통계, 제도, 사기 예방"), ("세계", "전쟁, 기름값, 환율")]
def paper(d, x, y, w, rh, n, a, b):
    d.rectangle((x, y, x + w, y + rh * (n + 1) + 10), fill=PAPER); d.text((x + 34, y + rh // 2 + 2), "거래 내역", font=F("B", b), fill=GR, anchor="lm"); d.text((x + w - 34, y + rh // 2 + 2), "내 돈", font=F("B", b), fill=GR, anchor="rm")
    for i, (k, t) in enumerate(ROWS[:n]):
        yy = y + rh * (i + 1); d.line((x + 24, yy, x + w - 24, yy), fill=(206, 200, 214), width=3); d.text((x + 34, yy + rh // 2 + 3), k, font=F("K", a), fill=BG, anchor="lm"); d.text((x + 34 + int(a * 2.45), yy + rh // 2 + 3), t, font=F("B", b), fill=INK, anchor="lm")
def title(d, x, cy, z, s):
    d.text((x, cy - z * .62), "내 돈에", font=F("K", z), fill=YEL, anchor="lm"); d.text((x, cy + z * .54), "생긴 일", font=F("K", z), fill="white", anchor="lm"); d.text((x + 4, cy + z * 1.42), "하루 1분, 재테크 감각이 자랍니다", font=F("B", s), fill=(222, 214, 244), anchor="lm")
im = Image.new("RGB", (2560, 1440), BG); d = ImageDraw.Draw(im); title(d, 537, 690, 136, 42); paper(d, 1330, 514, 723, 76, 4, 48, 38); im.save(H / "yt_banner.jpg", quality=95)
im = Image.new("RGB", (1640, 924), BG); d = ImageDraw.Draw(im); title(d, 110, 430, 150, 46); paper(d, 850, 166, 690, 96, 5, 56, 42); im.save(H / "fb_cover.jpg", quality=95)
im = Image.new("RGB", (1080, 1080), BG); d = ImageDraw.Draw(im); d.rectangle((190, 318, 890, 762), fill=PAPER); z = 250; d.text((540, 502), "내 돈", font=F("K", z), fill=BG, anchor="mm"); w = tw("내 돈", F("K", z)); d.rectangle((540 - w // 2, 650, 540 + w // 2, 676), fill=RED); im.save(H / "profile.jpg", quality=95)
