# 영상 속 홍책사 작은 얼굴이 머리나 입에서 잘린 편을 고친다. 같은 자리에 머리부터 턱까지 나오는 얼굴을 덮는다. 소리는 그대로.
import subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw
from profile2 import face,GOLD
H=Path(__file__).resolve().parent; W=H.parent; O=H/"pub"; O.mkdir(exist_ok=True)
CROP=(540,762,500)
def layer(x,y,s,name):
    k=4; n=(s+8)*k; m=Image.new("L",(n,n),0); ImageDraw.Draw(m).ellipse((4*k-2*k,4*k-2*k,n-2*k,n-2*k),fill=255)
    f=Image.new("RGBA",(n,n),(0,0,0,0)); f.paste(face(s*k+8*k,*CROP),(0,0)); f.putalpha(m)
    ImageDraw.Draw(f).ellipse((2*k,2*k,n-2*k,n-2*k),outline=GOLD+(255,),width=3*k); f=f.resize((s+8,s+8),Image.LANCZOS)
    p=H/f"av_{name}.png"; f.save(p); return p,x-4,y-4
J={}
for k in("S01_jandays","S02_janmoney","S03_week0104","S04_helper","S05_move","S06_late","S07_work"): J[k]=(W/f"261227/pub/{k}.mp4",W/f"261227/pub/{k}_cover.jpg",(48,1508 if k[:3]=="S01" else 1506,116,"S"),0)
for k in("R1_firstmonth","R2_hard2026","R3_apart","R4_store","R5_turnaway","R6_lent"):
    for v in"yf": J[f"{k}_{v}"]=(W/f"261227/pub/{k}_{v}.mp4",W/f"261227/pub/{k}_cover.jpg",(52,176,132,"R"),0)
J["V06_good_months"]=(W/"261219/pub/V06_good_months.mp4",W/"261219/pub/V06_good_months_cover.jpg",(96,1482,140,"V"),0)
J["V06_good_months_ig"]=(W/"261219/pub/V06_good_months_ig.mp4",W/"261219/pub/V06_good_months_ig_cover.jpg",(96,1482,140,"V"),1)
J["V19_let_go"]=(W/"261227e/V19_let_go_v2.mp4",W/"261227e/V19_let_go_v2_cover.jpg",(96,1482,140,"V"),0)
J["V19_let_go_ig"]=(W/"261227e/V19_let_go_ig_v2.mp4",W/"261227e/V19_let_go_ig_v2_cover.jpg",(96,1482,140,"V"),1)
if __name__=="__main__":
    for k in sys.argv[1:] or J:
        a,c,(x,y,s,n),ig=J[k]; p,x,y=layer(x,y,s,n)
        fc=("[1]format=rgba,fade=t=in:st=1.0:d=0.3:alpha=1[t];[0][t]" if ig else "[0][1]")+f"overlay={x}:{y}:shortest=1,format=yuv420p[v]"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(a),"-loop","1","-framerate","30","-i",str(p),"-filter_complex",fc,"-map","[v]","-map","0:a","-c:v","libx264","-preset","fast","-crf","15" if n!="R" else "17","-r","30","-c:a","copy","-movflags","+faststart",str(O/f"{k}_v2.mp4")],check=True)
        im=Image.open(c).convert("RGB"); q=Image.open(p)
        if not ig: im.paste(q,(x,y),q)
        im.save(O/f"{k}_v2_cover.jpg",quality=93); print("OK",k,round((O/f"{k}_v2.mp4").stat().st_size/1e6,1),flush=True)
