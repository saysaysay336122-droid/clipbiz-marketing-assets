# 표 판이 제목 둘째 줄 아랫부분을 가린 두 편(V19의 유튜브, 페이스북 판과 인스타 판)을 고친다.
# 제목 둘째 줄을 같은 자리에 표 판 위로 다시 얹는다. 소리는 그대로 옮긴다.
import re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
H=Path(__file__).resolve().parent; R=H.parents[1]
sys.path[:0]=[str(R/"w/261213"),str(R/"tools"),str(R/"w/261219")]
from tbl import F,tw,fit,SERIF,FG,GOLD
from tables2 import BY
def layer(eid):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im); h1,h2=BY[eid]["hook"]
    f1=fit(d,h1,SERIF,78,960,50); f2=fit(d,h2,SERIF,82,980,46); y=262+int(f1.size*1.32); x=540-tw(d,h2,f2)//2
    d.text((x,y),h2,font=f2,fill=GOLD+(255,)); print(eid,'글자 아래 끝',im.getbbox()[3],'표 판 위 끝',460)
    p=H/f"{eid}_t.png"; im.save(p); return p
for eid in("V19_let_go",):
    p=layer(eid)
    for s in("","_ig"):
        a=str(R/f"w/261219/pub/{eid}{s}.mp4"); o=str(H/f"{eid}{s}_v2.mp4")
        fc="[1]format=rgba,fade=t=in:st=1.0:d=0.3:alpha=1[t];[0][t]overlay=0:0:shortest=1,format=yuv420p[v]" if s else "[0][1]overlay=0:0:shortest=1,format=yuv420p[v]"
        subprocess.run(["ffmpeg","-v","error","-y","-i",a,"-loop","1","-framerate","30","-i",str(p),"-filter_complex",fc,"-map","[v]","-map","0:a","-c:v","libx264","-preset","fast","-crf","17","-r","30","-c:a","copy","-movflags","+faststart",o],check=True)
        t="0.7" if s else "2.2"
        subprocess.run(["ffmpeg","-v","error","-y","-ss",t,"-i",o,"-frames:v","1","-q:v","3",str(H/f"{eid}{s}_v2_cover.jpg")],check=True)
