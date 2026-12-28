# 홍책사: 12월 31일 밤, 현관 불 하나(연등 편). 실사 사진과 실사 영상만 사용(2026-12-28)
import subprocess, sys, wave
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/"tools")); import hcs_music, sfx
S=Path("/home/claude/stock261228"); T=H/"tmp"; T.mkdir(exist_ok=True); W,HH,FPS=1080,1920,30
SE="/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"; SA="/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"; SB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WH=(255,250,240); GO=(255,205,112); SM=(236,226,208)
D=[3.5,4.3,4.0,4.0,3.3,4.2,6.2]; B=np.cumsum([0]+D); TOT=float(B[-1]); X=.28
rd=lambda f:cv2.cvtColor(cv2.imread(str(f)),cv2.COLOR_BGR2RGB)
u8=lambda a:np.clip(a,0,255).astype(np.uint8)
def grid(w,h): return np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
def night(a,mul=(.17,.235,.40),g=1.25,sat=.45):
    a=a.astype(np.float32)/255; l=a.mean(2,keepdims=True); a=l+(a-l)*sat; return np.power(np.clip(a,0,1),g)*np.array(mul,np.float32)*255
def hanok(x0,x1,ybot,name):
    """낮 사진을 밤으로 낮추고 창호지에 불을 켠다. 좌표는 1500폭 기준."""
    im=rd(S/"L/b37436293.jpg"); k=im.shape[1]/1500; s=1080/(x1-x0); y1=ybot; top=int(HH-y1*s)
    c=im[0:int(y1*k),int(x0*k):int(x1*k)]; c=cv2.resize(c,(W,HH-top),interpolation=cv2.INTER_AREA); full=np.zeros((HH,W,3),np.uint8); full[top:]=c
    P=lambda x,y:(int((x-x0)*s),int(top+y*s)); xx,yy=grid(W,HH)
    sky=np.array((15,20,38),np.float32)*(0.55+.55*np.clip(yy/max(1,top),0,1))[...,None]
    n=night(full); a=np.clip((yy-top-4)/10,0,1)[...,None]; n=n*a+sky*(1-a)
    rects=[[(530,322,599,540),(617,322,687,540)],[(854,280,916,528),(933,280,996,528),(1013,280,1077,528),(1093,280,1156,528)]]
    blue=full.min(2).astype(np.float32); lm=cv2.GaussianBlur(cv2.dilate(blue,np.ones((25,25),np.uint8)),(0,0),12)+1; pm=np.clip((blue/lm-.60)/.28,0,1); lay=[]
    for g in rects:
        m=np.zeros((HH,W),np.float32); cx=[]
        for r in g:
            p,q=P(r[0],r[1]),P(r[2],r[3]); m[max(0,p[1]):q[1],max(0,p[0]):max(0,q[0])]=1; cx+=[p[0],q[0]]; y0,y9=p[1],q[1]
        m=cv2.GaussianBlur(m,(0,0),1.2)*pm; mx,wd=(min(cx)+max(cx))/2,(max(cx)-min(cx))
        inner=.72+.42*np.exp(-(((xx-mx)/(wd*.42))**2+((yy-(y0+(y9-y0)*.62))/((y9-y0)*.5))**2)); L=m[...,None]*inner[...,None]*np.array((255,186,92),np.float32)
        sm=cv2.resize(m,(W//4,HH//4)); gl=cv2.resize(cv2.GaussianBlur(sm,(0,0),16),(W,HH))[...,None]; gl2=cv2.resize(cv2.GaussianBlur(sm,(0,0),48),(W,HH))[...,None]
        day=np.power(full.astype(np.float32)/255,1.1); spill=np.exp(-(((xx-mx)/(wd*.95))**2+((yy-(y9+150*s/1.6))/(230*s/1.6))**2))[...,None]
        L=L+day*(gl*1.15+gl2*1.0+spill*.62)*np.array((255,150,62),np.float32)+gl*np.array((70,38,12),np.float32); lay.append(u8(L))
    return u8(n),lay
def snow():
    p=subprocess.run(["ffmpeg","-v","error","-i",str(S/"v35573084.mp4"),"-t","12","-vf","setpts=PTS*1.25,fps=30,scale=1080:1920","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    v=np.frombuffer(p,np.uint8).reshape(-1,HH,W); l=np.clip((np.arange(256)-46)*1.05,0,235).astype(np.uint8); return v,l
def candle():
    p=subprocess.run(["ffmpeg","-v","error","-ss","2","-t","5.2","-i",str(S/"v29555838.mp4"),"-vf","fps=30,scale=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,HH,W,3)
def jars():
    im=rd(S/"L/b34416819.jpg"); h,w=im.shape[:2]; cw=int(h*W/HH); x0=int(w*.262); c=cv2.resize(im[:,x0:x0+cw],(W,HH),interpolation=cv2.INTER_AREA); xx,yy=grid(W,HH)
    n=night(c,(.15,.20,.34),1.35,.4); day=np.power(c.astype(np.float32)/255,1.25); gl=np.exp(-(((xx-300)/560)**2+((yy-1290)/470)**2))[...,None]; L=day*gl*np.array((255,160,72),np.float32)*1.1
    return u8(n),u8(L)
def magpie():
    im=rd(S/"L/b35522124.jpg"); c=cv2.resize(im,(W,int(im.shape[0]*W/im.shape[1])),interpolation=cv2.INTER_AREA); sh=400; xx,yy=grid(W,HH); f=np.zeros((HH,W,3),np.float32)
    top=cv2.GaussianBlur(c[:60],(0,0),40)[30:31].astype(np.float32); med=np.median(c[:500].reshape(-1,3),0); f[:sh+260]=med; a=np.clip((yy[sh:]-sh)/240,0,1)[...,None]; f[sh:]=c[:HH-sh]*a+f[sh:]*(1-a)
    f/=255; l=f.mean(2,keepdims=True); f=np.power(np.clip(l*1.02,0,1),1.5); t=np.clip(yy/HH,0,1)[...,None]
    sky=np.array((40,58,104),np.float32)*(1-t)+np.array((250,158,96),np.float32)*t; return u8(np.clip(f*1.75,0,1.05)*sky)
def lantern():
    im=rd(S/"L/b37784320.jpg"); s=.47; c=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]; cx=int(2073*s); x0=min(max(0,cx-540),w-W); c=c[:,x0:x0+W]; y0=590; f=np.zeros((HH,W,3),np.uint8); f[y0:y0+h]=c[:HH-y0]
    xx,yy=grid(W,HH); hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV); m=((hsv[...,0]>8)&(hsv[...,0]<34)&(hsv[...,1]>62)&(hsv[...,2]>105)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); k,lb,st,_=cv2.connectedComponentsWithStats(m); j=1+int(np.argmax(st[1:,4])); print("등 크기",st[j]); q=(lb==j).astype(np.uint8); cs,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=cv2.fillPoly(np.zeros_like(q),[max(cs,key=len)],1); q=cv2.morphologyEx(cv2.copyMakeBorder(q,160,160,160,160,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,121)))[160:-160,160:-160]; m=cv2.GaussianBlur(q.astype(np.float32),(0,0),3)
    ed=np.clip((yy-y0)/170,0,1)*np.clip((y0+h-yy)/260,0,1); n=night(f,(.13,.20,.30),1.3,.5)*ed[...,None]+np.array((8,12,22),np.float32)*(1-ed[...,None])
    lx,ly=st[j,0]+st[j,2]/2,st[j,1]+st[j,3]*.55; core=.62+.62*np.exp(-(((xx-lx)/(st[j,2]*.36))**2+((yy-ly)/(st[j,3]*.36))**2)); lit=np.power(f.astype(np.float32)/255,.95)*np.array((272,214,140),np.float32)*core[...,None]
    base=n*(1-m[...,None])+(night(f,(.30,.28,.30),1.1,.8))*m[...,None]; g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,HH//4)),(0,0),42),(W,HH))[...,None]
    L=lit*m[...,None]+g*np.array((96,58,20),np.float32)+np.power(f.astype(np.float32)/255,1.2)*g*np.array((190,120,50),np.float32)*(1-m[...,None])*ed[...,None]; return u8(base),u8(np.clip(L-base*m[...,None],0,255))
def F(p,s): return ImageFont.truetype(p,s,index=1)
def text(rows,shade=None):
    """rows: (글, y, 크기, 색, 글꼴, 나오는 때)"""
    out=[]
    for t,y,z,c,f,at in rows:
        ft=F(f,z); w=ft.getlength(t)
        if w>980: z=int(z*980/w); ft=F(f,z); w=ft.getlength(t)
        h=int(z*1.7); g=Image.new("L",(W,h),0); ImageDraw.Draw(g).text((W/2,h/2),t,font=ft,fill=255,anchor="mm"); a=np.asarray(g,np.float32)/255
        b=np.clip(cv2.GaussianBlur(a,(0,0),max(3,z*.10))*1.25,0,.80); out.append((int(y-h/2),a[...,None],b[...,None],np.array(c,np.float32),at)); print(f"{t} 폭 {w:.0f}")
    return out
def put(f,L,t):
    for y,a,b,c,at in L:
        k=float(np.clip((t-at)/.28,0,1)); 
        if k<=0: continue
        k=k*k*(3-2*k); r=f[y:y+a.shape[0]].astype(np.float32); r*=1-b*k; r=r*(1-a*k)+c*a*k; f[y:y+a.shape[0]]=r.astype(np.uint8)
def endcard():
    """마지막 화면: 일수사 연등 마당 실제 화면과 오는 길 세 줄."""
    y=Image.open("/home/claude/ilsu/y1.png").convert("RGB"); yard=y.crop((3,195,1167,972)); g1=Image.open("/home/claude/ilsu/g1.png").convert("RGB")
    f=Image.new("RGB",(W,HH),(13,15,22)); d=ImageDraw.Draw(f); yard=yard.resize((W,int(777*W/1164)),Image.LANCZOS); f.paste(yard,(0,150)); h=yard.height
    a=np.asarray(f).astype(np.float32); yy=np.arange(HH,dtype=np.float32)[:,None,None]; a*=1-.96*np.clip((yy-(150+h-44))/44,0,1)*(yy<150+h+2); a[:150]=0; a=u8(a+np.array((13,15,22),np.float32)*np.clip((yy-(150+h-44))/44,0,1)*(yy<150+h)); a[:150]=(13,15,22); return a
def zoom(f,z,cx=540,cy=1100,dx=0,dy=0):
    M=np.float32([[z,0,cx*(1-z)+dx],[0,z,cy*(1-z)+dy]]); return cv2.warpAffine(f,M,(W,HH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
fl=lambda t,p=0:1+.030*np.sin(t*8.3+p)+.022*np.sin(t*13.1+1+p)+.018*np.sin(t*21.7+2*p)
rp=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1))
def shade():
    yy=np.arange(HH,dtype=np.float32); v=1-.42*np.exp(-((yy-470)/360)**2)-.35*np.clip((yy-1560)/360,0,1); return cv2.merge([np.repeat((v*255).astype(np.uint8)[:,None],W,1)]*3)
def cover():
    f=hanok(508,1183,868,"a"); g=f[0]
    for l in f[1]: g=cv2.add(g,l)
    sn,sl=snow(); g=cv2.add(g,cv2.merge([cv2.LUT(sn[40],sl)]*3)); g=cv2.multiply(g,shade(),scale=1/255).copy()
    put(g,text([("12월 31일 밤엔",352,108,WH,SE,-1),("현관 불 하나는",494,118,GO,SE,-1),("켜 두세요",640,118,GO,SE,-1)]),1); Image.fromarray(g).save(H/"pub/light2027_cover.jpg",quality=93)
def main(check):
    h1=hanok(508,1183,868,"a"); h2=hanok(770,1240,800,"b"); jr=jars(); mg=magpie(); ln=lantern(); sn,sl=snow(); cd=candle(); ec=endcard(); sh=shade()
    TX=[text([("옛 어른들이 그러던 이유가 있어요",236,46,SM,SA,0),("12월 31일 밤엔",352,108,WH,SE,-1),("현관 불 하나는",494,118,GO,SE,-1),("켜 두세요",640,118,GO,SE,-1)]),
        text([("한 해 마지막 밤이면",318,82,WH,SE,.28),("방, 부엌, 장독대까지",436,92,GO,SE,.28),("불 켜고 새해를 기다렸대요",554,82,WH,SE,.28),("음력 섣달그믐 풍습, 2027년은 2월 6일 밤",668,42,SM,SA,.9)]),
        text([("그날 자면 눈썹이 센다며",262,84,WH,SE,.28),("먼저 잠든 아이 눈썹에",374,84,WH,SE,.9),("하얀 가루를 발라 놀렸고요",488,84,GO,SE,.9)]),
        text([("설날 새벽 맨 처음 들리는",318,84,WH,SE,.28),("소리로 한 해를 점쳤어요",432,84,WH,SE,.28),("까치 소리면 좋은 해",566,100,GO,SE,1.1)]),
        text([("초파일에 다는 등은",318,88,WH,SE,.28),("식구 수만큼 달았고요",440,104,GO,SE,.28)]),
        text([("올해 마지막 밤엔",318,88,WH,SE,.28),("현관 불 하나 켜 두고",440,104,GO,SE,.28),("식구들 떠올려 보세요",566,88,WH,SE,.7),("멀리 계신 부모님께도 알려 드리세요",684,46,SM,SA,1.6)]),
        text([("식구 생각하며 연등 하나",940,96,GO,SE,.25),("홍책사 안 가상 절, 일수사 오는 법",1050,46,SM,SA,.25),("1. hongchaksa.kr 열기",1172,60,WH,SB,.8),("2. 화면을 내려 일수사 누르기",1264,60,WH,SB,1.2),("3. 연등 색 골라 달기, 30일 990원",1356,60,WH,SB,1.6),("소원지 태우기는 무료예요",1466,48,GO,SB,2.1),("연등 값은 시주가 아닌 홍책사 이용료예요",1536,36,SM,SA,2.1)])]
    def hs(p,t,on,z0,z1,d,cx,cy):
        f=p[0]
        for q,(l,o) in enumerate(zip(p[1],on)):
            k=0 if t<o else min(1,(t-o)/.10)*(1 if t>o+.16 else .62 if t>o+.10 else 1)
            if k>0: f=cv2.add(f,cv2.convertScaleAbs(l,alpha=float(k*fl(t,q*1.7))))
        s=sn[int(t*30+q*90)%len(sn)]; s=cv2.LUT(s,sl); f=zoom(f,z0+(z1-z0)*t/d,cx,cy); return cv2.add(f,cv2.merge([s]*3))
    def scene(i,t):
        d=D[i]+X
        if i==0: f=hs(h1,t,(.45,1.0),1.0,1.055,d,560,1200)
        elif i==1: k=rp(t,.35,.75); f=zoom(cv2.add(jr[0],cv2.convertScaleAbs(jr[1],alpha=float(k*fl(t)))),1.0+.05*t/d,420,1250)
        elif i==2: f=cv2.convertScaleAbs(cd[min(len(cd)-1,int(t*30))],alpha=.94)
        elif i==3: f=zoom(mg,1.0+.05*t/d,480,1130)
        elif i==4: k=.25+.75*rp(t,.2,.9); f=zoom(cv2.add(ln[0],cv2.convertScaleAbs(ln[1],alpha=float(k*fl(t)))),1.0+.04*t/d,540,1150,6*np.sin(t*1.3),0)
        elif i==5: f=hs(h2,t+.6,(0,.0),1.0,1.05,d,540,1150)
        else: f=zoom(ec,1.0+.03*t/d,540,500)
        if i in(0,1,3,5,4): f=cv2.multiply(f,sh,scale=1/255)
        f=f.copy(); put(f,TX[i],t+(1 if i==0 else 0)); return f
    sil=T/"light_s.mp4"; stills={0,20,60,100}|{int((B[i]+x)*30) for i in range(1,7) for x in(.5,2.6)}|{int(TOT*30)-1}
    p=None if check else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{HH}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",str(sil)],stdin=subprocess.PIPE)
    for k in range(int(TOT*30)):
        if check and k not in stills: continue
        t=k/30; i=int(np.searchsorted(B,t,side="right")-1); f=scene(i,t-B[i])
        if i>0 and t-B[i]<X: e=(t-B[i])/X; f=cv2.addWeighted(scene(i-1,t-B[i-1]),1-e,f,e,0)
        if k in stills: Image.fromarray(f).save(T/f"l_{k:03d}.jpg",quality=90)
        if p: p.stdin.write(f.tobytes())
    if p: p.stdin.close(); p.wait()
def sound():
    mu,mx=T/"l_m.wav",T/"l_x.wav"; hcs_music.make(TOT,[(0,float(B[5]),"romance","G"),(float(B[5]),TOT,"theme","G")],str(mu),room=.22)
    sfx.mix(TOT,str(mx),music=str(mu),music_gain=.72,events=[(.45,"click",.55),(1.0,"click",.55),(1.05,"chime",.22),(float(B[1])+.35,"click",.35),(float(B[4])+.25,"chime",.30),(float(B[6])+.25,"bell",.34)])
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(T/"light_s.mp4"),"-i",str(mx),"-filter_complex",f"[1:a]aformat=channel_layouts=stereo,afade=t=out:st={TOT-.7}:d=0.7,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.72:level=false,aresample=48000[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-map_metadata","-1","-movflags","+faststart","-shortest",str(H/"pub/light2027.mp4")],check=True)
if __name__=="__main__":
    c="check" in sys.argv; cover(); main(c)
    if not c: sound()
