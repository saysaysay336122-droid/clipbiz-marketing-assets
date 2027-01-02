"""클립비즈 페이스북 표지(1640x924, 가운데 624가 PC에서 보이는 자리)"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw
from lunch import F, COLOR, INK
W, H = 1640, 924; im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im); cy = H // 2
d.text((110, cy - 118), "이것만 봐도", font=F("K", 128), fill="white", anchor="lm"); d.text((110, cy + 30), "안 뒤처집니다", font=F("K", 128), fill="white", anchor="lm"); d.text((114, cy + 158), "매일 아침, 낮, 저녁 | 클립비즈", font=F("B", 44), fill=(190, 188, 194), anchor="lm")
for i, (n, t, c) in enumerate([("아침", "AI 소식", "AI"), ("낮", "유행, 먹거리", "유행"), ("저녁", "새 사업, 창업", "생활")]):
    y = cy - 222 + i * 152; d.rectangle((1010, y, W, y + 140), fill=COLOR[c]); d.text((1046, y + 72), n, font=F("B", 46), fill=INK, anchor="lm"); d.text((1164, y + 72), t, font=F("K", 62), fill=INK, anchor="lm")
im.save(pathlib.Path(__file__).with_name("fb_cover.jpg"), quality=95)
# 유튜브 배너(2560x1440, 가운데 1546x423만 모든 기기에서 보인다)
W, H = 2560, 1440; im = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(im); x0, cy = 507, H // 2
d.text((x0 + 30, cy - 82), "이것만 봐도", font=F("K", 112), fill="white", anchor="lm"); d.text((x0 + 30, cy + 48), "안 뒤처집니다", font=F("K", 112), fill="white", anchor="lm"); d.text((x0 + 34, cy + 152), "매일 아침, 낮, 저녁 | 클립비즈", font=F("B", 40), fill=(190, 188, 194), anchor="lm")
for i, (n, t, c) in enumerate([("아침", "AI 소식", "AI"), ("낮", "유행, 먹거리", "유행"), ("저녁", "새 사업, 창업", "생활")]):
    y = cy - 199 + i * 135; d.rectangle((1360, y, W, y + 126), fill=COLOR[c]); d.text((1394, y + 65), n, font=F("B", 42), fill=INK, anchor="lm"); d.text((1504, y + 65), t, font=F("K", 56), fill=INK, anchor="lm")
im.save(pathlib.Path(__file__).with_name("yt_banner.jpg"), quality=95)
