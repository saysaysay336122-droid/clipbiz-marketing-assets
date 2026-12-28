# 홍책사 소원지 다음 편 세 개: award(상장), burn(태우고 가요), month(태어난 달). 2026-12-28
import sys, glob, wave, subprocess; from pathlib import Path
H=Path(__file__).resolve().parent; K=next(a for a in sys.argv[1:] if a!="check"); CHECK="check" in sys.argv; sys.argv=["x","all"]
sys.path.insert(0,str(H.parent/"261228")); import wish7 as V, numpy as np, cv2, hcs_music, sfx
from PIL import Image, ImageDraw, ImageFont
W,HH,FPS=1080,1920,30; T=H/"tmp"; (H/"pub").mkdir(exist_ok=True); yy,xx=np.mgrid[0:HH,0:W].astype(np.float32)
TT=lambda n:glob.glob(f"/home/claude/fonts/ttf/*{n}*")[0]; ramp=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1)); ease=lambda u:u*u*(3-2*u)
INK=(34,32,46); RED=(168,34,34); RI=(190,30,28)
def setf(font,rg,tint=(247,239,220)): V.HAND=TT(font); V.rg=np.random.default_rng(rg); V.CFG=dict(V.CFG,tint=tint,rule=0)
def L(): return Image.new("L",(W,HH),0)
def width(t,size): f=ImageFont.truetype(V.HAND,size); return sum(f.getlength(c) if c!=" " else size*.27 for c in t)
def ctr(l,y,t,size,sw=1,jit=.7,maxw=0):
    if maxw: size=int(min(size,size*maxw/width(t,size)))
    V.hand(l,540-width(t,size)/2,y,t,size,sw,jit)
BG=np.zeros((HH,W,3),np.float32)+np.array((13,9,7),np.float32); BG+=np.exp(-(((xx-540)/620)**2+((yy-1980)/760)**2))[...,None]*np.array((74,34,10),np.float32)
LIT=(.90+.13*np.exp(-(((xx-540)/760)**2+((yy-1100)/900)**2)))[...,None]; E=V.edge()[...,None]; SH=cv2.GaussianBlur(E[...,0],(0,0),22)[...,None]; BACK=BG*(1-.6*SH)
BGU=np.clip(BG+np.random.default_rng(3).normal(0,1.7,(HH,W,1)),0,255).astype(np.float32); u8=lambda a:np.clip(a,0,255).astype(np.uint8); comp=lambda i:u8((i*LIT)*E+BACK*(1-E))
def mono(l,col): return np.asarray(l,np.float32)[...,None]/255*np.array(col,np.float32)
def endcard(e1,rg):
    """모든 편 공통 끝 화면: 물음 한 줄, 소원 문구, 일수사 오는 법 세 단계."""
    V.rg=np.random.default_rng(rg); CR=(248,236,212); a=L(); ctr(a,520,e1,118,2,1,880); b=L(); ctr(b,668,"소원은 많이 나눌수록 잘 이뤄진대요",124,2,1,900); l=L(); d=ImageDraw.Draw(l)
    F=lambda s:ImageFont.truetype(V.SERIF,s,index=1); d.text((540,906),"소원 비는 곳, 가상 절 일수사 오는 법",font=F(42),fill=215,anchor="mm"); d.line((210,956,870,956),fill=110,width=2)
    z=int(min(88,88*720/width("3. 소원 한 줄 적고 태우기, 무료",88))); x=V.hand(l,200,1032,"1.",z,2,.3); d.text((x+z*.3,1034),"hongchaksa.kr",font=F(62),fill=255,anchor="lm"); V.hand(l,x+z*.6+F(62).getlength("hongchaksa.kr"),1032,"열기",z,2,.4)
    for n,t in enumerate(("2. 화면을 내려 일수사 누르기","3. 소원 한 줄 적고 태우기, 무료")): V.hand(l,200,1138+n*106,t,z,2,.6)
    return mono(a,CR),mono(b,(255,214,140)),mono(l,CR)
def showend(f,ec,t,E0,g): z=f.astype(np.float32)+(ec[0]*ramp(t,E0+.3,E0+.6)+ec[1]*ramp(t,E0+.8,E0+1.2)+ec[2]*ramp(t,E0+1.7,E0+2.1))*g; return u8(z)
def wipe(f,g,y0,y1,x0,x1,u):
    """왼쪽에서 오른쪽으로 써 내려가듯 g의 띠를 f에 옮긴다."""
    if u<=0: return f
    x=int(x0+(x1-x0)*u); f[y0:y1,x0:x]=g[y0:y1,x0:x]; return f
def sway(f,t,k=1): M=cv2.getRotationMatrix2D((540,60),(.16*np.sin(t*1.15)+.05*np.sin(t*2.7))*k,1.004); M[:,2]+=(1.6*np.sin(t*.9),1.4*np.sin(t*1.4)); return cv2.warpAffine(f,M,(W,HH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
class Fire:
    """앞 편과 같은 실제 불꽃과 타는 자리. h가 작은 곳부터 탄다."""
    def __init__(s,seed):
        s.h=(1790-yy)+.30*xx+72*V.noise(HH,W,230,seed)+26*V.noise(HH,W,64,seed+1)+7*V.noise(HH,W,13,seed+2)+2.5*V.noise(HH,W,4,seed+3); s.top=float(s.h.max())+70; s.lo=float(np.percentile(s.h[1755:1772,40:140],55)); s.FL=V.flames(); s.nz=[np.clip(.55+.5*V.noise(HH,W,26,60+k),0,1.2) for k in range(7)]
        s.fx=[(60,.50,0,0),(160,.74,3,21),(285,.80,1,9),(430,.62,2,3),(590,.92,3,15),(760,.70,0,21),(920,.84,1,30),(1030,.58,2,26)]
    def on(s,f,under,k,Hc,u,big):
        dd=s.h-Hc; ff=f.astype(np.float32); ff*=1-E*np.array((.17,.27,.42),np.float32)*min(1,u*3.2); ff*=1+np.exp(-np.clip(dd,0,None)/210)[...,None]*(.12+.88*min(1,u*8))*np.array((.30,.10,-.18),np.float32)
        br=np.clip(1-dd/64,0,1)[...,None]*E; ff*=1-br*np.array((.52,.70,.86),np.float32); ch=np.clip(1-dd/15,0,1)[...,None]*E; ff=ff*(1-ch)+np.array((14,9,7),np.float32)*ch
        ou=BACK+(under-BACK)*min(1,u*3); ff=ff*E+ou*(1-E); gone=np.clip(.5-dd/3,0,1)[...,None]*E; ff=ff*(1-gone)+under*gone; em=np.exp(-((dd+1)/4.2)**2)*E[...,0]*s.nz[k%7]; ff+=cv2.GaussianBlur(em,(0,0),1.2)[...,None]*np.array((255,112,24),np.float32)*1.1+cv2.resize(cv2.GaussianBlur(cv2.resize(em,(W//4,HH//4),interpolation=cv2.INTER_AREA),(0,0),2.3),(W,HH))[...,None]*np.array((255,92,16),np.float32)*.5
        f=u8(ff); t=k/FPS
        for x,q0,i,o in s.fx:
            n=np.nonzero(s.h[:,x]>Hc)[0]; y=int(n[-1]) if len(n) else -400
            if y<-300 or y>1765: continue
            q=q0*min(1,(1785-y)/190+.22)*(.40+.60*big)*(1+.10*np.sin(t*7+o)); v=s.FL[i][(k+o*3)%len(s.FL[i])]; v=v[:,::-1] if o%2 else v; v=cv2.resize(v,None,fx=q,fy=q*1.05,interpolation=cv2.INTER_AREA); V.add(f,v,int(x-v.shape[1]*.5),int(y-v.shape[0]*.90+16))
        return f
def sparks(n,TOT,b0,seed):
    r=np.random.default_rng(seed); return [dict(t=r.uniform(.2,b0) if i<n*.2 else r.uniform(b0+.2,TOT-1),x=r.uniform(40,1040),v=r.uniform(170,420),r=r.uniform(1.1,3.0),l=r.uniform(.9,1.5),p=r.uniform(0,6),s=r.uniform(10,46)) for i in range(n)]
def drawsp(f,sp,t):
    sl=np.zeros((HH//2,W//2,3),np.uint8); hit=0
    for s in sp:
        a=t-s["t"]
        if 0<a<s["l"]: hit=1; y=1720-s["v"]*a; x=s["x"]+s["s"]*np.sin(a*3+s["p"]); b=(1-a/s["l"])*(.6+.4*np.sin(t*20+s["p"])); cv2.circle(sl,(int(x*8),int(y*8)),int(s["r"]*8),(int(255*b),int(136*b),int(40*b)),-1,cv2.LINE_AA,4)
    if not hit: return f
    q=cv2.resize(cv2.GaussianBlur(cv2.resize(sl,(W//4,HH//4)),(0,0),2.2),(W,HH)); sl=cv2.resize(sl,(W,HH)); return cv2.add(cv2.add(f,sl),cv2.convertScaleAbs(q,alpha=.9))
def run(TOT,frame,stills):
    p=None if CHECK else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{HH}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",str(T/f"s_{K}.mp4")],stdin=subprocess.PIPE)
    for k in range(int(TOT*FPS)):
        if CHECK and k not in {int(s*30) for s in stills}: continue
        f=frame(k,k/FPS)
        if CHECK: Image.fromarray(f).save(T/f"k_{K}_{k:03d}.jpg",quality=92)
        else: p.stdin.write(f.tobytes())
    if p: p.stdin.close(); p.wait()
def award():
    TOT,S0,P0,E0=16.6,1.15,1.75,10.0; setf("eommasalang",5,(250,243,224)); P=V.paper(); fr=L(); d=ImageDraw.Draw(fr)
    for i,w in((70,9),(92,3)): d.rectangle((i,i+72,W-i,HH-i-138),outline=255,width=w)
    for x,y in((70,142),(W-70,142),(70,1712),(W-70,1712)): d.ellipse((x-17,y-17,x+17,y+17),fill=255)
    P=V.stamp(P,fr,(176,132,58),3,.86); l=L(); d=ImageDraw.Draw(l); f=ImageFont.truetype(V.SERIF,176,index=1); d.text((372,318),"상",font=f,fill=255,anchor="mm"); d.text((708,318),"장",font=f,fill=255,anchor="mm"); ctr(l,486,"올해 제일 애쓴 사람 상",96,2); V.hand(l,560,612,"이걸 받은 분",86,2,.6)
    for i,t in enumerate(("위 사람은 2026년 한 해 동안","힘들어도 '괜찮아' 하고","아파도 '별거 아니야' 하고","제일 늦게 앉아 제일 먼저 일어났기에","이 상을 드립니다")): ctr(l,756+i*108,t,86 if i!=3 else 79,1)
    ctr(l,1476,"2026년 12월 31일",68,1); V.hand(l,392,1602,"홍 책 사",92,2,.5); A=V.stamp(P,l,(38,32,36),11); r=L(); ctr(r,1330,"부상  2027년엔 먼저 앉아서 쉬기",82,2); B=V.stamp(A,r,RED,9,.86)
    s=L(); d=ImageDraw.Draw(s); d.rounded_rectangle((700,1526,852,1678),15,outline=255,width=11); g=ImageFont.truetype(V.SERIF,58,index=1)
    for t,x,y in(("책",739,1569),("사",739,1636),("홍",813,1569),("인",813,1636)): d.text((x,y),t,font=g,fill=255,anchor="mm")
    s=s.rotate(-4,Image.BICUBIC,center=(776,1602)); m=np.asarray(s,np.float32)*np.clip(.93+.16*V.noise(HH,W,7,4),.35,1); ink=Image.fromarray(m.astype(np.uint8)); a,b=comp(A),comp(V.stamp(B,ink,RI,17,.9)); a1=comp(V.stamp(A,ink,RI,17,.9)); ec=endcard("이 상 줄 사람, 떠올랐죠?",7)
    def frame(k,t):
        g=V.light(t)
        if t<E0+.5:
            f=(a if t<S0 else a1).copy(); f=wipe(f,b,1270,1396,150,940,ramp(t,P0,P0+1.0))
            if S0-.13<=t<S0:                       # 도장이 위에서 내려온다
                z=1+1.5*(S0-t)/.13; M=np.array([[z,0,776*(1-z)],[0,z,1602*(1-z)]],np.float32); q=cv2.warpAffine(m,M,(W,HH))/255*(1-.55*(z-1)/1.5); q=q[...,None]; f=u8(f*(1-q)+np.array(RI,np.float32)*q)
            sw=ramp(t,3.2,5.0)                     # 종이를 훑는 빛
            if 0<sw<1: q=np.exp(-((xx+.5*yy-300-sw*2100)/120)**2)[...,None]*E*.09; f=u8(f.astype(np.float32)*(1+q))
            f=cv2.convertScaleAbs(f,alpha=g*.985); f=sway(f,t)
            if S0<=t<S0+.35: j=9*np.exp(-(t-S0)*13); f=cv2.warpAffine(f,np.float32([[1,0,j*np.sin(t*95)],[0,1,j*np.cos(t*83)]]),(W,HH),borderMode=cv2.BORDER_REPLICATE)
            u=ramp(t,E0-.15,E0+.45)
            if u>0: f=u8(cv2.GaussianBlur(f,(0,0),1+9*u).astype(np.float32)*(1-u)+BGU*u)
        else: f=u8(BGU*(.9+.6*(g-1)*8))
        return showend(f,ec,t,E0,g) if t>=E0 else f
    run(TOT,frame,(0,1.1,1.3,2.3,4,7,10.2,11,16)); return TOT,E0,[(S0-.13,"whoosh",.16),(S0,"boom",.55),(S0,"thunk",.75),(P0,"scratch",.34),(P0+.42,"scratch",.28)],[(0,.05),(TOT,.04)],0
def burn():
    TOT,B0,B1,E0=17.8,4.6,6.9,11.2; setf("eommasalang",9); IT=["괜찮은 척","답 없는 연락 기다리기","새벽 두 시의 걱정","'내가 하고 말지'","남의 말 세 번 곱씹기","먼저 미안하다고 하던 버릇"]
    P=V.paper(); l=L(); V.hand(l,96,196,"2026년,",96,2,.6); V.hand(l,96,322,"여기서 태우고 가요",136,3,.5); X=[]
    for i,t in enumerate(IT): X.append(V.hand(l,130,512+i*128,t,106,1,.7))
    A=V.stamp(P,l,INK,11); st=L(); d=ImageDraw.Draw(st)
    for i,x in enumerate(X): y=512+i*128; d.line([(112+q*(x-92)/40,y+6*np.sin(q/5+i)+(q-20)*-.25) for q in range(41)],fill=255,width=10,joint="curve")
    a,b=comp(A),comp(V.stamp(A,st,RED,12,.84)); F=Fire(31)
    l=L(); ctr(l,846,"여기까지 온 나",156,3,.6); img=V.stamp(V.paper(),l,INK,11); r=np.sqrt(((xx-540)/456)**2+((yy-852)/200)**2); dd=(1-r)*230+30*V.noise(HH,W,120,41)+15*V.noise(HH,W,40,42)+5*V.noise(HH,W,11,43)
    lab=cv2.connectedComponents((dd>-6).astype(np.uint8))[1]; dd=np.where(lab==lab[852,540],dd,np.minimum(dd,-30)); f=img*.95; br=np.clip(1-dd/64,0,1)[...,None]; f*=1-br*np.array((.52,.70,.86),np.float32); ch=np.clip(1-dd/15,0,1)[...,None]; f=f*(1-ch)+np.array((14,9,7),np.float32)*ch; gn=np.clip(.5-dd/3,0,1)[...,None]; base=f*(1-gn)+BGU*gn
    emb=[np.exp(-((dd+1)/4.2)**2)*np.clip(.55+.5*V.noise(HH,W,26,70+q),0,1.2) for q in range(5)]; emb=[cv2.GaussianBlur(e,(0,0),1.2)[...,None]*np.array((255,112,24),np.float32)*1.1+cv2.GaussianBlur(e,(0,0),9)[...,None]*np.array((255,92,16),np.float32)*.5 for e in emb]
    c=L(); ctr(c,1200,"이건 2027년에 가져가요",108,2); cap=mono(c,(255,214,140)); ec=endcard("올해 같이 버틴 사람 있죠?",7); sp=sparks(150,TOT,B0,5); S=[.7+i*.56 for i in range(6)]
    def scrap(k,t): q=(k/6)%5; i=int(q); w=q-i; e=emb[i]*(1-w)+emb[(i+1)%5]*w; return base+e*(1-.62*ramp(t,B1+.6,E0-.6))
    def frame(k,t):
        g=V.light(t)
        if t<B1:
            f=a.copy()
            for i,s in enumerate(S): f=wipe(f,b,512+i*128-52,512+i*128+52,90,int(X[i])+36,ramp(t,s,s+.34))
            f=cv2.convertScaleAbs(f,alpha=g*.985); u=ramp(t,B0,B1); H1=F.lo+430; Hc=F.lo+(H1-F.lo)*ramp(t,0,B0)**.85 if t<B0 else H1+(F.top-H1)*u**1.35; f=F.on(f,scrap(k,t) if t>B0 else BGU,k,Hc,u,ramp(t,B0-.1,B0+.55)); f=sway(f,t,1-ease(u))
        elif t<E0+.5:
            z=scrap(k,t)*(1+(g-1)*1.4)+cap*ramp(t,B1+1.0,B1+1.5); u=ramp(t,E0-.15,E0+.45); f=u8(z*(1-u)+BGU*u); q=1+.035*ease(ramp(t,B1,E0)); M=np.float32([[q,0,540*(1-q)],[0,q,900*(1-q)]]); f=cv2.warpAffine(f,M,(W,HH),borderMode=cv2.BORDER_REPLICATE)
        else: f=u8(BGU*(.9+.6*(g-1)*8))
        if t>=E0: f=showend(f,ec,t,E0,g)
        return drawsp(f,sp,t)
    run(TOT,frame,(0,1.6,3.2,4.4,5.4,6.2,6.8,7.4,9.5,11.5,17.4)); return TOT,E0,[(s,"scratch",.30) for s in S]+[(B0,"whoosh",.22),(B1+.05,"chime",.50)],[(0,.10),(B0-.05,.17),(B0+.35,.45),(B0+1.3,.85),(B1,.55),(B1+.7,.10),(TOT,.03)],1
def month():
    TOT,Q0,B0,B1,E0=19.4,6.6,10.8,13.0,12.8; setf("a-ppageul",21,(248,241,224)); P=V.paper(); l=L(); V.hand(l,96,170,"이걸 받은 사람",66,1,.6); e=V.hand(l,96,284,"태어난 달만 보세요",134,3,.5); d=ImageDraw.Draw(l); d.line([(96+k*(e-96)/60,366+4*np.sin(k/9)) for k in range(61)],fill=235,width=7,joint="curve")
    R=["말 안 해도 다들 챙겨 줌","미루던 그 일, 드디어 끝냄","요즘 좋아 보인단 말 들음","먼저 사과받음","뜻밖의 사람이 밥을 삼","푹 잠. 그냥 푹 잠","참았던 말, 웃으면서 함","통장 보고 두 번 웃음","오랜 친구가 먼저 연락함","애쓴 일에 내 이름이 남음","여행 가방을 두 번 쌈","제일 늦게, 제일 크게 웃음"]; m=L(); X=[]
    for i,t in enumerate(R): y=452+i*92; V.hand(m,92 if i<9 else 66,y,f"{i+1}월생",80,2,.6); X.append(int(V.hand(l,316,y,t,82,1,.7)))
    A=V.stamp(V.stamp(P,l,INK,11),m,RED,12,.86); q=L(); ctr(q,1612,"옆 사람은 몇 월생이에요?",92,2); a,b=comp(A),comp(V.stamp(A,q,INK,14)); hm=[]
    for i in range(12):                              # 형광펜
        z=L(); d=ImageDraw.Draw(z); y=452+i*92; d.line([(70+k*(X[i]-40)/30,y+8+3*np.sin(k/4+i)) for k in range(31)],fill=255,width=62); hm.append(np.asarray(z.filter(__import__("PIL.ImageFilter").ImageFilter.GaussianBlur(1.6)),np.float32)[y-60:y+76]/255*(.82+.1*V.noise(136,W,30,i)))
    F=Fire(47); tx=np.asarray(l)>40; tx|=np.asarray(m)>40; tx|=np.asarray(q)>40; F.lo-=70; HS=max(F.lo+5,min(F.lo+120,float(F.h[tx].min())-60)); ec=endcard("우리 집은 몇 월생들이에요?",7); sp=sparks(150,TOT,B0,8); M0,DM=.7,.44
    def frame(k,t):
        g=V.light(t)
        if t<B1:
            f=wipe(a.copy(),b,1546,1680,150,960,ramp(t,Q0,Q0+.9))
            for i in range(12):
                s=M0+i*DM; u=ramp(t,s,s+.30); w=1-ramp(t,s+.62,s+1.05)
                if u<=0 or w<=0: continue
                y=452+i*92; h=hm[i].copy(); h[:,int(60+(X[i]+10)*u):]=0; h=(h*w*.9)[...,None]; z=f[y-60:y+76].astype(np.float32); f[y-60:y+76]=u8(z*(1-h)+z*np.array((1.0,.86,.36),np.float32)*h)
            f=cv2.convertScaleAbs(f,alpha=g*.985); u=ramp(t,B0,B1); Hc=F.lo+(HS-F.lo)*ramp(t,0,B0)**.8 if t<B0 else HS+(F.top-HS)*u**1.45; f=F.on(f,BGU,k,Hc,u,ramp(t,B0-.1,B0+.55)); f=sway(f,t)
        else: f=u8(BGU*(.9+.6*(g-1)*8))
        if t>=E0: f=showend(f,ec,t,E0,g)
        return drawsp(f,sp,t)
    run(TOT,frame,(0,1.0,3.4,5.8,7.6,10.6,11.8,12.6,14,19)); return TOT,E0,[(M0+i*DM,"tick",.16) for i in range(12)]+[(Q0,"scratch",.32),(B0,"whoosh",.18)],[(0,.10),(B0-.05,.16),(B0+.35,.45),(B0+1.3,.85),(B1-.1,.7),(B1+.7,.05),(TOT,.03)],1
def sound(TOT,E0,ev,env,crack):
    SR=48000; n=int(TOT*SR); r=np.random.default_rng(9); t=np.arange(n)/SR; f=np.fft.rfft(r.normal(0,1,n)); fr=np.fft.rfftfreq(n,1/SR); low=np.fft.irfft(f*(fr>40)*(1/(1+(fr/260)**2)),n); low/=np.abs(low).max(); mid=np.fft.irfft(f*(fr>500)*(1/(1+(fr/1900)**4)),n); mid/=np.abs(mid).max()
    lv=np.interp(t,[e[0] for e in env],[e[1] for e in env]); k=np.arange(0,TOT+.2,.07); out=(low*.55+mid*.22)*lv*(1+.35*np.interp(t,k,r.normal(0,1,len(k))))
    for _ in range(260 if crack else 0):
        u=r.uniform(0,TOT-.1); w=min(1,.2+float(np.interp(u,[e[0] for e in env],[e[1] for e in env]))*1.3)
        if r.uniform()>w: continue
        m=int(r.uniform(.003,.018)*SR); i=int(u*SR); out[i:i+m]+=r.normal(0,1,m)*np.exp(-np.arange(m)/(m/5))*r.uniform(.05,.22)*(.5+.5*w)
    fx=T/f"fire_{K}.wav"
    with wave.open(str(fx),"wb") as h: h.setnchannels(1); h.setsampwidth(2); h.setframerate(SR); h.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes())
    mu,mx=T/f"m_{K}.wav",T/f"x_{K}.wav"; hcs_music.make(TOT,[(0,TOT,"romance",dict(award="G",burn="F",month="G")[K])],str(mu),room=.22); sfx.mix(TOT,str(mx),music=str(mu),music_gain=.62,events=ev+[(E0+.35,"chime",.40),(E0+1.85,"bell",.20)])
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(T/f"s_{K}.mp4"),"-i",str(mx),"-i",str(fx),"-filter_complex",f"[1:a]aformat=channel_layouts=stereo[a];[2:a]aformat=channel_layouts=stereo,volume=0.9[b];[a][b]amix=inputs=2:normalize=0,afade=t=out:st={TOT-.5}:d=0.5,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.72:level=false,aresample=48000[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-map_metadata","-1","-movflags","+faststart","-shortest",str(H/f"pub/{K}2027.mp4")],check=True)
r=dict(award=award,burn=burn,month=month)[K]()
if not CHECK: sound(*r)
