# 홍책사 프로필: 정수리까지 나오게 다시 자름(2026-12-27)
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[2]; H=Path(__file__).resolve().parent
SRC=R/"w/refs_backup_261213/jik02_rabbit_R3_crop_f4ba33.jpg"; GOLD=(250,206,96)
def face(sz,cx,cy,r):
    im=Image.open(SRC).convert("RGB"); return im.crop((cx-r,cy-r,cx+r,cy+r)).resize((sz,sz),Image.LANCZOS)
def circ(sz,ring=0):
    m=Image.new("L",(sz*4,sz*4),0); ImageDraw.Draw(m).ellipse((ring*4,ring*4,sz*4-ring*4,sz*4-ring*4),fill=255); return m.resize((sz,sz),Image.LANCZOS)
def deco(p):
    S=4; n=p.width; k=n/800; o=Image.new("RGBA",(n*S,n*S),(0,0,0,0)); d=ImageDraw.Draw(o); f=lambda *v:tuple(round(x*k*S) for x in v)
    d.ellipse(f(8,8,792,792),outline=GOLD+(255,),width=round(18*k*S))
    d.ellipse(f(552,560,684,692),fill=(150,20,22,255),outline=(255,240,220,255),width=round(6*k*S)); d.ellipse(f(580,582,622,610),fill=(255,200,190,120))
    o=o.resize((n,n),Image.LANCZOS); p.paste(o,(0,0),o); return p
if __name__=="__main__":
    V={"now":(540,816,416),"a":(540,790,480),"b":(540,770,520),"c":(540,765,540)}
    P={k:(Image.open(R/"w/261227/brand/profile.jpg").convert("RGB") if k=="now" else deco(face(1080,*v))) for k,v in V.items()}
    S=Image.new("RGB",(1600,640),(255,255,255))
    for i,(k,p) in enumerate(P.items()):
        x=i*400+10
        for sz,dx,dy in((380,0,10),(120,0,410),(64,140,430),(40,225,440),(32,280,444)): S.paste(p.resize((sz,sz),Image.LANCZOS),(x+dx,dy),circ(sz))
    S.save("/home/claude/v7/cmp.jpg",quality=93)
    for k in "abc": P[k].save(f"/home/claude/v7/p_{k}.jpg",quality=95)
    P["b"].save(H/"brand/profile.jpg",quality=95)
    b=Image.open(R/"w/261227/brand/youtube_banner.jpg").convert("RGB"); sz=372; b.paste(face(sz,540,770,520),(548,534),circ(sz,3))
    o=Image.new("RGBA",(sz*4,sz*4),(0,0,0,0)); ImageDraw.Draw(o).ellipse((0,0,sz*4-1,sz*4-1),outline=GOLD+(255,),width=36); o=o.resize((sz,sz),Image.LANCZOS); b.paste(o,(548,534),o); b.save(H/"brand/youtube_banner.jpg",quality=95)
    T=Image.new("RGB",(1546,860)); T.paste(Image.open(R/"w/261227/brand/youtube_banner.jpg").convert("RGB").crop((507,508,2053,931)),(0,0)); T.paste(b.crop((507,508,2053,931)),(0,437)); T.save("/home/claude/v7/ban.jpg",quality=90)
