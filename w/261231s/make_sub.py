# 일요일 주간 순위 끝 화면에 구독, 팔로우 안내를 얹는다.
# 준비: 같은 폴더에 src_MMDD.mp4(원본). eps에 날짜, 길이, 틀(v7 얇은 표, v8 굵은 표)을 적는다.
import subprocess
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
f=lambda w,s:ImageFont.truetype(F%w,s,index=1)
W,H,S=1080,1920,3
def base(box,rad,fill,line,w):
    im=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([v*S for v in box],rad*S,fill=fill,outline=line,width=w*S)
    return im.resize((W,H),Image.LANCZOS)
def face(im,full,cx,cy,r):
    a=full.crop((cx-r,cy-r,cx+r,cy+r)); m=Image.new('L',(r*8,r*8),0); ImageDraw.Draw(m).ellipse([4,4,r*8-4,r*8-4],fill=255)
    im.paste(a,(cx-r,cy-r),m.resize((r*2,r*2),Image.LANCZOS))
def v7(full):
    im=base([40,1366,1040,1589],26,(16,25,23,255),(226,184,96,255),3); face(im,full,147,1490,66); d=ImageDraw.Draw(im)
    d.text((147,1572),'가상인물',font=f('Regular',19),fill=(200,200,196,255),anchor='mm')
    d.text((240,1430),'다음 주 내 띠 순위는 일요일 저녁에',font=f('Medium',41),fill=(236,196,110,255),anchor='lm')
    d.text((240,1514),'구독, 팔로우 해 두세요',font=f('Bold',66),fill=(255,255,255,255),anchor='lm'); return im
def v8(full):
    im=base([36,1493,1045,1631],68,(4,14,12,255),(248,206,95,255),3); face(im,full,106,1562,61); d=ImageDraw.Draw(im)
    d.text((190,1529),'다음 주 순위는 일요일 저녁에',font=f('Bold',44),fill=(255,255,255,255),anchor='lm')
    d.text((190,1590),'구독, 팔로우 해 두세요',font=f('Bold',54),fill=(252,206,96,255),anchor='lm'); return im
eps={'0110':(10.5,v7),'0117':(10.5,v7),'0124':(10.5,v7),'0131':(8.4,v7),'0207':(6.2,v8),'0214':(6.3667,v8),'0221':(8.4,v7),'0228':(6.2,v8)}
for k,(dur,fn) in eps.items():
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-sseof','-0.3','-i',f'src_{k}.mp4','-frames:v','1',f'full_{k}.png'],check=True)
    fn(Image.open(f'full_{k}.png').convert('RGB')).save(f'ov_{k}.png')
    t0=round(dur-(4.3 if fn is v7 else 2.9),2)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'src_{k}.mp4','-loop','1','-t','20','-i',f'ov_{k}.png','-filter_complex',
     f"[1:v]format=rgba,fade=t=in:st={t0}:d=0.2:alpha=1[o];[0:v][o]overlay=0:0:enable='gte(t,{t0})':shortest=1,format=yuv420p[v]",
     '-map','[v]','-map','0:a','-c:v','libx264','-preset','slow','-crf','17','-maxrate','8M','-bufsize','16M','-r','30','-c:a','copy','-movflags','+faststart','-map_metadata','-1',f'week_{k}_sub.mp4'],check=True)
