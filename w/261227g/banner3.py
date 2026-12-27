# 유튜브 배너: 얼굴 없이 열두 띠 그림(2026-12-27)
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H=Path(__file__).resolve().parent; PIC=H.parent/"261227/pic"
BK="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; SB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F=lambda p,s:ImageFont.truetype(p,s,index=1); GOLD=(250,206,96); K=1284/140
Z=[("rat",74,82,33),("ox",73,94,35),("tiger",67,104,32),("rabbit",68,117,33),("dragon",61,60,35),("snake",72,64,34),("horse",56,51,33),("sheep",77,104,34),("monkey",68,80,30),("rooster",90,62,32),("dog",70,114,31),("pig",55,117,39)]
def circ(sz,ring=0):
    m=Image.new("L",(sz*4,sz*4),0); ImageDraw.Draw(m).ellipse((ring*4,ring*4,sz*4-ring*4-1,sz*4-ring*4-1),fill=255); return m.resize((sz,sz),Image.LANCZOS)
def coin(n,x,y,r,sz):
    im=Image.open(PIC/f"{n}.jpg").convert("RGB"); x,y,r=x*K,y*K,r*K
    c=im.crop((int(x-r),int(y-r),int(x+r),int(y+r))).resize((sz,sz),Image.LANCZOS); o=Image.new("RGB",(sz,sz),GOLD); o.paste(c,(0,0),circ(sz,5)); return o
def base():
    im=Image.open(next(Path("/mnt/user-data/uploads/Downloads").glob("Sunrise*"))).convert("RGB"); W,HH=2560,1440; s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS); y=int(im.height*.335-HH/2); im=im.crop((0,y,W,y+HH)); im=Image.blend(Image.new("RGB",im.size,(6,18,15)),im,.62)
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle((440,470,2120,970),radius=60,fill=222); im.paste(Image.new("RGB",im.size,(5,16,13)),(0,0),m.filter(ImageFilter.GaussianBlur(40))); return im
def mid(d,y,s,f,c):
    w=d.textlength(s,font=f); d.text((1280-w/2,y),s,font=f,fill=c,stroke_width=4,stroke_fill=(4,12,10),anchor="lt")
b=base(); d=ImageDraw.Draw(b)
mid(d,546,"저녁마다 열두 띠 순위 하나",F(BK,112),GOLD)
mid(d,682,"2027년, 내 띠는 몇 위일까요?",F(SB,62),(242,244,236))
sz,gap=112,12; x0=1280-(12*sz+11*gap)//2
for i,z in enumerate(Z): b.paste(coin(*z,sz),(x0+i*(sz+gap),782),circ(sz))
b.save(H/"brand/youtube_banner.jpg",quality=95)
s=b.crop((507,508,2053,931)); s.save("/home/claude/v7/safe3.jpg",quality=93)
p=Image.open(H.parent/"261227f/brand/profile.jpg").convert("RGB")
# 휴대폰 화면 비율로 미리 보기
S=Image.new("RGB",(1185,620),(15,15,15)); S.paste(s.resize((1090,298),Image.LANCZOS),(47,20)); S.paste(p.resize((212,212),Image.LANCZOS),(47,350),circ(212)); ImageDraw.Draw(S).text((308,390),"홍책사",font=F(SB,80),fill=(240,240,240)); S.save("/home/claude/v7/phone3.jpg",quality=93)
