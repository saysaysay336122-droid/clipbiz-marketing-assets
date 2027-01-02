import sys,cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
import glob
W,H=1080,1920; FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"; IDX=1
X0,X1,Y0,Y1=285,755,1500,1565
import sys as _s
def foot():
    im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,28,index=IDX); t="띠로 보는 재미와 자기 성찰 풀이예요"; w=d.textbbox((0,0),t,font=f); tw=w[2]-w[0]
    d.text((520-tw//2,1512),t,font=f,fill=255,stroke_width=3,stroke_fill=255); return cv2.dilate((np.array(im)>20).astype(np.uint8),np.ones((5,5),np.uint8))
def run(src,out):
    cap=cv2.VideoCapture(src); fps=30
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','copy','-map_metadata','-1','-movflags','+faststart',out],stdin=subprocess.PIPE)
    n=0;fx=0;last=-1
    while True:
        ok,f=cap.read()
        if not ok: break
        r=f[Y0:Y1,X0:X1]; g=r.max(2); big=(g>225).astype(np.uint8)
        # 큰 제목 글자가 이 칸에 있는가(획이 굵은 것만)
        core=cv2.erode(big,np.ones((7,7),np.uint8))
        if n<fps*6 and core.sum()>120:
            ya,yb,xa,xb=Y0-45,Y1+45,X0-60,X1+60; R=f[ya:yb,xa:xb]; G=R.max(2)
            title=cv2.dilate((G>135).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))
            ft=FOOT[ya:yb,xa:xb]; both=((ft>0)|(title>0)).astype(np.uint8)
            fill=cv2.inpaint(R.copy(),both*255,7,cv2.INPAINT_TELEA).astype(np.float32); fill=cv2.GaussianBlur(fill,(0,0),2.2)
            fill=fill+np.random.default_rng(n).normal(0,1.0,fill.shape)
            inner=cv2.dilate((G>135).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
            al=cv2.GaussianBlur(ft.astype(np.float32),(0,0),1.0)[...,None]; al=np.where(inner[...,None]>0,0,np.clip(al*1.6,0,1))
            R[:]=np.clip(R*(1-al)+fill*al,0,255).astype(np.uint8); fx+=1; last=n
        p.stdin.write(f.tobytes()); n+=1
    p.stdin.close(); p.wait(); print(src,n,'fixed',fx,'until',last/30,flush=True)
FOOT=foot()
run(sys.argv[1],sys.argv[2])
