# 홍책사 소원지: 2027년 우리 집에 생길 일. 손글씨, 종이 사진, 실제 불꽃(2026-12-28)
import subprocess, sys, wave
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/"tools")); import hcs_music, sfx
S=Path("/home/claude/stock261228"); T=H/"tmp"; W,HH,FPS,TOT=1080,1920,30,15.0
HAND="/home/claude/fonts/ttf/_kfonts_nanum-handwritting-eommasalang.ttf"; SERIF="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
rg=np.random.default_rng(27); INK=(34,32,46); RED=(168,34,34)
ROWS=["걱정하던 일이 싱겁게 끝남","세뱃돈, 나간 만큼 들어옴","작년 바지가 그냥 들어감","빌려준 돈이 먼저 연락 옴","자식이 전화함, 용건 없음","자다가 한 번도 안 깸","장마인데 무릎이 조용함","휴가 다녀왔는데 돈이 남음","명절인데 아무도 안 다툼","로또 맞춰 보고 조용히 방문 닫음","드디어 들음, 고생했다는 말","별일 없이 한 해가 감"]
R0,R1,N0,N1,B0,B1,E0=5.7,6.5,6.6,7.2,9.0,11.2,11.0
def noise(h,w,s,seed):
    r=np.random.default_rng(seed); a=r.normal(0,1,(max(3,int(h/s)+3),max(3,int(w/s)+3))).astype(np.float32); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
def hand(layer,x,y,t,size,sw=1,jit=1.0,track=0,upto=None):
    """한 글자씩 조금씩 다르게 쓴다. layer는 L 그림, (x,y)는 줄 가운데 왼쪽."""
    f0=ImageFont.truetype(HAND,size); cx=x; drift=0; n=0
    for ch in t:
        if ch==" ": cx+=size*.27*(1+rg.normal(0,.10)*jit); continue
        s=int(size*(1+rg.normal(0,.035)*jit)); f=ImageFont.truetype(HAND,s); adv=f0.getlength(ch)
        g=Image.new("L",(s*2,s*2),0); ImageDraw.Draw(g).text((s,s),ch,font=f,fill=255,anchor="mm",stroke_width=sw); g=g.rotate(rg.normal(0,1.5)*jit,Image.BICUBIC)
        drift=drift*.7+rg.normal(0,1.6)*jit; px,py=int(cx+adv/2-s),int(y-s+drift)
        if upto is None or n<upto: layer.paste(255,(px,py),g)
        cx+=adv+track; n+=1
    return cx
def stamp(rgb,layer,col,seed,base=.90):
    """펜 눌림을 흉내 내 진하기를 조금씩 바꾼다."""
    a=np.asarray(layer,np.float32)/255; p=np.clip(base+.045*noise(HH,W,46,seed)+.03*noise(HH,W,5,seed+1),.7,1); a=(a*p)[...,None]
    return rgb*(1-a)+rgb*(np.array(col,np.float32)/255)*a
def paper():
    g=cv2.cvtColor(cv2.imread(str(S/"p7598248.jpg")),cv2.COLOR_BGR2GRAY).astype(np.float32); g=cv2.resize(g,(1280,1920))[:,:1080]; g=g/cv2.GaussianBlur(g,(0,0),60)
    c=cv2.cvtColor(cv2.imread(str(S/"p7717493.jpg")),cv2.COLOR_BGR2GRAY).astype(np.float32); c=cv2.rotate(c,cv2.ROTATE_90_CLOCKWISE); c=cv2.resize(c,(1160,1920))[:,:1080]; c=c/cv2.GaussianBlur(c,(0,0),90)
    l=(1+(g-1)*.42)*(1+(c-1)*.20)
    yy,xx=np.mgrid[0:HH,0:W].astype(np.float32)
    for y0,s in((690,1),(1236,-1)):                      # 세 번 접었다 편 자국
        d=yy-y0-3*np.sin(xx/170); l*=1+.055*s*np.exp(-np.abs(d)/60)*np.sign(d); l*=1-.13*np.exp(-(d/2.2)**2); l*=1+.08*np.exp(-((d-5)/3)**2)
    d=xx-548-2*np.sin(yy/210); l*=1+.03*np.exp(-np.abs(d)/50)*np.sign(d); l*=1-.06*np.exp(-(d/2)**2)
    return np.clip(l[...,None]*np.array((247,239,220),np.float32),0,255)
def edge():
    yy,xx=np.mgrid[0:HH,0:W].astype(np.float32); n1=noise(HH,W,420,5)*3+noise(HH,W,26,6)*.7
    d=np.minimum.reduce([xx-26+n1,W-26-xx+n1,yy-92+n1,1772-yy+n1]); return np.clip(d/1.4+.5,0,1)
def ring(x0,y0,x1,y1):
    cx,cy=(x0+x1)/2,(y0+y1)/2; rx,ry=(x1-x0)/2,(y1-y0)/2; t=np.linspace(0,1,220); a=-2.3+t*2*np.pi*1.09
    return np.stack([cx+(rx+13*t+5*np.sin(a*2+1))*np.cos(a),cy+(ry-6+13*t)*np.sin(a)+3*np.sin(a*3)],1)
def light(t): return 1+.018*np.sin(t*9.1)+.014*np.sin(t*14.7+1)+.012*np.sin(t*23.3+2)
def flames():
    out=[]
    for ss in(56,60,64,67.5):
        p=subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t","7","-i",str(S/"v9667286.mp4"),"-vf","setpts=PTS/2.6,fps=30,crop=460:680:735:80","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        out.append(np.frombuffer(p,np.uint8).reshape(-1,680,460,3).copy())
    fade=np.ones((680,460,1),np.float32); fade[600:]=np.linspace(1,0,80)[:,None,None]; fade[:,:60]*=np.linspace(0,1,60)[None,:,None]; fade[:,-60:]*=np.linspace(1,0,60)[None,:,None]
    return [np.clip((v.astype(np.float32)-9)*fade*np.array((.96,.80,.58),np.float32),0,255).astype(np.uint8) for v in out]
def add(dst,src,x,y):
    h,w=src.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(HH,y+h)
    if x1<=x0 or y1<=y0: return
    d=dst[y0:y1,x0:x1]; s=src[y0-y:y1-y,x0-x:x1-x]; dst[y0:y1,x0:x1]=255-cv2.multiply(255-d,255-s,scale=1/255)
def main(check=False):
    P=paper(); L=Image.new("L",(W,HH),0); wid=[]
    hand(L,96,166,"홍책사 소원지",58,1,.7)
    e=hand(L,96,268,"이걸 받은 사람의 2027년",128,2,.6); wid.append(e)
    for i,t in enumerate(ROWS):
        y=402+i*83+(16 if i==11 else 0); hand(L,(100 if i<9 else 72)+rg.normal(0,3),y,f"{i+1}월",87,2,.8); wid.append(hand(L,226+rg.normal(0,4),y+rg.normal(0,1.6),t,87,1,.8))
    print("줄 끝",[int(v) for v in wid]); d=ImageDraw.Draw(L)
    u=[(96+k*(wid[0]-96)/60,340+4*np.sin(k/9)+rg.normal(0,.5)) for k in range(61)]; d.line(u,fill=235,width=6,joint="curve")
    base=stamp(P,L,INK,11); N=Image.new("L",(W,HH),0); hand(N,250,1424,"이게 제일 큰 복",94,2,.7); full=stamp(base,N,RED,21,.86)
    pts=ring(50,1284,wid[-1]+46,1380); E=edge()[...,None]; yy,xx=np.mgrid[0:HH,0:W].astype(np.float32)
    bg=np.zeros((HH,W,3),np.float32)+np.array((13,9,7),np.float32); bg+=np.exp(-(((xx-540)/620)**2+((yy-1980)/760)**2))[...,None]*np.array((74,34,10),np.float32)
    lit=.90+.13*np.exp(-(((xx-540)/760)**2+((yy-1250)/900)**2)); lit=lit[...,None]
    sh=cv2.GaussianBlur(E[...,0],(0,0),22)[...,None]; back=np.clip(bg*(1-.6*sh),0,255)
    A=(base*lit)*E+back*(1-E); C=(full*lit)*E+back*(1-E); A,C=[np.clip(v,0,255).astype(np.uint8) for v in(A,C)]
    # 타는 차례: 왼쪽 아래에서 위로
    h=(1790-yy)+.30*xx+72*noise(HH,W,230,31)+26*noise(HH,W,64,32)+7*noise(HH,W,13,33)+2.5*noise(HH,W,4,34); h0,h1=float(h[1700:1772,30:200].min())-20,float(h.max())+70
    tx=np.asarray(L)>40; tx|=np.asarray(N)>40; HS=float(h[tx].min())-112; hb=float(np.percentile(h[1755:1772,40:140],55)); print("천천히 타는 끝",round(hb),round(HS)); FL=flames(); fx=[(60,.50,0,0),(160,.74,3,21),(285,.80,1,9),(430,.62,2,3),(590,.92,3,15),(760,.70,0,21),(920,.84,1,30),(1030,.58,2,26)]
    sp=[dict(t=rg.uniform(.2,B0) if n<34 else rg.uniform(B0+.2,TOT-1),x=rg.uniform(40,420) if n<34 else rg.uniform(60,1020),v=rg.uniform(170,420),r=rg.uniform(1.1,3.0),l=rg.uniform(.9,1.5),p=rg.uniform(0,6),s=rg.uniform(10,46)) for n in range(170)]
    def front(x,Hc):
        c=h[:,min(W-1,max(0,int(x)))]; k=np.nonzero(c>Hc)[0]; return int(k[-1]) if len(k) else -400
    def layer(fn,col):
        l=Image.new("L",(W,HH),0); fn(l); return np.asarray(l,np.float32)[...,None]/255*np.array(col,np.float32)
    def ctr(l,y,t,size,sw=1):
        rg2=ImageFont.truetype(HAND,size); w=sum(rg2.getlength(c) if c!=" " else size*.27 for c in t); hand(l,540-w/2,y,t,size,sw)
    CR=(248,236,212); GO=(240,206,150)
    t1=layer(lambda l:ctr(l,730,"읽다가 떠오른 사람 있죠?",126,2),CR); t2=layer(lambda l:ctr(l,880,"그 사람 몫으로 하나 빌어 주세요",104,1),CR)
    def adr(l):
        d=ImageDraw.Draw(l); d.text((540,1108),"hongchaksa.kr 안 가상 절, 일수사",font=ImageFont.truetype(SERIF,48,index=1),fill=255,anchor="mm"); d.text((540,1180),"소원 한 줄 적고 태우기, 무료",font=ImageFont.truetype(SERIF,44,index=1),fill=225,anchor="mm")
    t3=layer(adr,GO)
    I=Path("/home/claude/ilsu"); X0,CW=96,760; l=Image.new("L",(W,HH),0); hand(l,92,206,"소원 빌러 오는 길",124,2,.6); G=P.copy(); rs=[]; y=346
    def card(fn,y0,y1):                               # 실제 화면을 잘라 둥근 모서리로
        im=Image.open(I/fn).convert("RGB").crop((12*3,int(y0*3),378*3,int(y1*3))); hh=int(im.height*CW/im.width); im=im.resize((CW,hh),Image.LANCZOS); m=Image.new("L",(CW*2,hh*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,CW*2-1,hh*2-1),radius=36,fill=255); return np.asarray(im,np.float32),np.asarray(m.resize((CW,hh),Image.LANCZOS),np.float32)[...,None]/255
    for lab,fn,a,b,mk in(("1. 첫 화면을 내려 일수사 누르기","g1.png",416,508,(.012,.08,.60,.90)),("2. 소원 한 줄 적고 태우기, 무료","g3.png",244,392,(.02,.60,.27,.99)),("3. 연등 달기, 30일 990원","g5.png",294,472,None)):
        im,m=card(fn,a,b); hh=im.shape[0]; hand(l,100,y+36,lab,90,1,.6); yc=y+86; sd=np.zeros((HH,W),np.float32); sd[yc+5:yc+5+hh,X0:X0+CW]=m[...,0]; G*=1-.42*cv2.GaussianBlur(sd,(0,0),9)[...,None]; G[yc:yc+hh,X0:X0+CW]=G[yc:yc+hh,X0:X0+CW]*(1-m)+im*1.03*m
        if mk: rs.append(ring(X0+mk[0]*CW,yc+mk[1]*hh,X0+mk[2]*CW,yc+mk[3]*hh))
        y=yc+hh+30
    G=stamp(G,l,INK,51); sl2=Image.new("L",(W,HH),0); ImageDraw.Draw(sl2).text((100,296),"hongchaksa.kr 안에 지은 가상 절, 일수사",font=ImageFont.truetype(SERIF,40,index=1),fill=255,anchor="lm"); G=stamp(G,sl2,(86,60,44),52,.95)
    G=np.clip((G*lit)*E+back*(1-E),0,255); G8=G.astype(np.uint8).copy()
    for r1 in rs: cv2.polylines(G8,[np.round(r1*16).astype(np.int32)],False,(186,36,36),8,cv2.LINE_AA,4)
    Image.fromarray(G8).save(H/"pub/wish2027_way.jpg",quality=94)
    bgu=np.clip(bg+np.random.default_rng(3).normal(0,1.7,(HH,W,1)),0,255).astype(np.float32)
    sil=T/"s2.mp4"; stills={0,60,int(4*30),int(6.8*30),int(8.7*30),int(9.6*30),int(10.2*30),int(10.8*30),int(12*30),int(TOT*30)-1}
    p=None if check else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",str(sil)],stdin=subprocess.PIPE)
    ramp=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1))
    for k in range(int(TOT*FPS)):
        if check and k not in stills: continue
        t=k/FPS; g=light(t)
        if t<B1:
            f=A
            if t>=N0:
                w=ramp(t,N0,N1); edgex=280+int(w*560); f=A.copy(); f[1375:1480,230:edgex]=C[1375:1480,230:edgex]
            if t>=R0:
                f=f.copy(); n=max(2,int(220*ramp(t,R0,R1)**.9)); q=np.round(pts[:n]*16).astype(np.int32); m=np.zeros((230,W),np.uint8); q2=q-np.array([0,1220*16]); cv2.polylines(m,[q2],False,255,9,cv2.LINE_AA,4); a=(m.astype(np.float32)/255*.82)[...,None]; z=f[1220:1450].astype(np.float32); f[1220:1450]=(z*(1-a)+z*(np.array(RED,np.float32)/255)*a).astype(np.uint8)
            f=cv2.convertScaleAbs(f,alpha=g*.985)
            if True:
                u=ramp(t,B0,B1); Hc=hb+(HS-hb)*ramp(t,0,B0)**.8 if t<B0 else HS+(h1-HS)*(u**1.45); dd=h-Hc; ff=f.astype(np.float32); ff*=1-E*np.array((.17,.27,.42),np.float32)*min(1,u*3.2)
                warm=np.exp(-np.clip(dd,0,None)/210)[...,None]*(.12+.88*min(1,u*8)); ff*=1+warm*np.array((.30,.10,-.18),np.float32)
                br=np.clip(1-dd/64,0,1)[...,None]*E; ff*=1-br*np.array((.52,.70,.86),np.float32); ch=np.clip(1-dd/15,0,1)[...,None]*E; ff=ff*(1-ch)+np.array((14,9,7),np.float32)*ch
                ou=back+(bgu-back)*min(1,ramp(t,0,2)*.6+u*3); ff=ff*E+ou*(1-E); gone=np.clip(.5-dd/3,0,1)[...,None]*E; ff=ff*(1-gone)+bgu*gone; em=np.exp(-((dd+1)/4.2)**2)*E[...,0]*np.clip(.55+.5*noise(HH,W,26,60+k%7),0,1.2); ff+=cv2.GaussianBlur(em,(0,0),1.2)[...,None]*np.array((255,112,24),np.float32)*1.1+cv2.GaussianBlur(em,(0,0),9)[...,None]*np.array((255,92,16),np.float32)*.5
                f=np.clip(ff,0,255).astype(np.uint8)
                for x,s,i,o in fx:
                    y=front(x,Hc); 
                    if y<-300 or y>1765: continue
                    grow=min(1,(1785-y)/190+.22)*(.40+.60*ramp(t,B0-.1,B0+.55)); q=s*grow*(1+.10*np.sin(t*7+o)); v=FL[i][(k+o*3)%len(FL[i])]; v=v[:,::-1] if o%2 else v
                    v=cv2.resize(v,None,fx=q,fy=q*1.05,interpolation=cv2.INTER_AREA); add(f,v,int(x-v.shape[1]*.5),int(y-v.shape[0]*.90+16))
        else: f=np.clip(bgu*(.9+.6*(g-1)*8),0,255).astype(np.uint8)
        if t>=E0:
            z=f.astype(np.float32)+(t1*ramp(t,E0+.3,E0+.7)+t2*ramp(t,E0+1.0,E0+1.4)+t3*ramp(t,E0+1.8,E0+2.2))*g
            f=np.clip(z,0,255).astype(np.uint8)
        if True:
            sl=np.zeros((HH//2,W//2,3),np.uint8)
            for s in sp:
                a=t-s["t"]
                if 0<a<s["l"]:
                    y0=1700 if s["t"]>B1-.6 else (1740 if s["t"]<B0 else 1500-1450*ramp(s["t"],B0,B1)**1.45)-.0*s["x"]; y=y0-s["v"]*a; x=s["x"]+s["s"]*np.sin(a*3+s["p"]); b=(1-a/s["l"])*(.6+.4*np.sin(t*20+s["p"]))
                    cv2.circle(sl,(int(x*8),int(y*8)),int(s["r"]*8),(int(255*b),int(136*b),int(40*b)),-1,cv2.LINE_AA,4)
            sl=cv2.resize(sl,(W,HH)); f=cv2.add(f,sl); f=cv2.add(f,cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(cv2.resize(sl,(W//4,HH//4)),(0,0),2.2),(W,HH)),alpha=.9))
        if t<B1:
            M=cv2.getRotationMatrix2D((540,60),.16*np.sin(t*1.15)+.05*np.sin(t*2.7),1.004); M[:,2]+=(1.6*np.sin(t*.9),1.4*np.sin(t*1.4)); f=cv2.warpAffine(f,M,(W,HH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if k in stills: Image.fromarray(f).save(T/f"k{k:03d}.jpg",quality=92)
        if p: p.stdin.write(f.tobytes())
    if p: p.stdin.close(); p.wait()
def sound():
    """촛불 타닥임, 불길, 연필 소리, 풍경 소리, 잔잔한 피아노. 모두 직접 만든 소리."""
    SR=48000; n=int(TOT*SR); r=np.random.default_rng(9); t=np.arange(n)/SR
    nz=r.normal(0,1,n); f=np.fft.rfft(nz); fr=np.fft.rfftfreq(n,1/SR); low=np.fft.irfft(f*(fr>40)*(1/(1+(fr/260)**2)),n); low/=np.abs(low).max(); mid=np.fft.irfft(f*(fr>500)*(1/(1+(fr/1900)**4)),n); mid/=np.abs(mid).max()
    fire=np.interp(t,[0,B0-.05,B0+.35,B0+1.3,B1-.1,B1+.7,TOT],[.10,.16,.45,.85,.7,.05,.03]); fl=1+.35*np.interp(t,np.arange(0,TOT+.2,.07),r.normal(0,1,len(np.arange(0,TOT+.2,.07)))); out=(low*.55+mid*.22)*fire*fl
    for k in range(260):
        u=r.uniform(0,TOT-.1); w=np.interp(u,[0,B0,B0+.5,B1,B1+.6,TOT],[.30,.38,1,1,.16,.10])
        if r.uniform()>w: continue
        m=int(r.uniform(.003,.018)*SR); c=r.normal(0,1,m)*np.exp(-np.arange(m)/(m/5)); i=int(u*SR); out[i:i+m]+=c*r.uniform(.05,.22)*(.5+.5*w)
    fx=T/"fire.wav"; d=(np.clip(out,-1,1)*32767).astype(np.int16)
    with wave.open(str(fx),"wb") as h: h.setnchannels(1); h.setsampwidth(2); h.setframerate(SR); h.writeframes(d.tobytes())
    mu=T/"m3.wav"; hcs_music.make(TOT,[(0,TOT,"romance","F")],str(mu),room=.22); mx=T/"x3.wav"
    sfx.mix(TOT,str(mx),music=str(mu),music_gain=.62,events=[(R0,"scratch",.42),(N0+.05,"scratch",.25),(E0+.35,"chime",.40),(E0+1.85,"bell",.20)])
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(T/"s2.mp4"),"-i",str(mx),"-i",str(fx),"-filter_complex",f"[1:a]aformat=channel_layouts=stereo[a];[2:a]aformat=channel_layouts=stereo,volume=0.9[b];[a][b]amix=inputs=2:normalize=0,afade=t=out:st={TOT-.5}:d=0.5,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.72:level=false,aresample=48000[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",str(H/"pub/tmp_v5.mp4")],check=True)
if __name__=="__main__":
    main("check" in sys.argv)
    if "check" not in sys.argv: sound()
