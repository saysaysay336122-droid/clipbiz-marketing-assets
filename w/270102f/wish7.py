# 홍책사 소원지: 2027년 우리 집에 생길 일. 손글씨, 종이 사진, 실제 불꽃(2026-12-28)
import subprocess, sys, wave
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/"tools")); import hcs_music, sfx
S=Path("/home/claude/stock261228"); T=H/"tmp"; W,HH,FPS,TOT=1080,1920,30,17.6
HAND=None; SERIF="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
rg=np.random.default_rng(27); INK=(34,32,46); RED=(168,34,34)
K=next((a for a in sys.argv[1:] if a not in("check","early")),"parent")
CFG=dict(
 feb=dict(font="eommasalang",title="이걸 받은 사람의 2월",ts=154,fs=93,sw=1,ink=(34,32,46),tint=(247,239,220),rule=0,seed=31,rg=27,key="F",e1="명절에 고생할 사람 떠올랐죠?",note="이 줄은 진짜임",early=1,
  lab=[1,3,5,6,7,9,12,14,19,21,25,28],
  rows=["월요일인데 안 피곤함","뛰었더니 버스가 기다려 줌","짐 쌌는데 빠뜨린 게 없음","전 부치는데 셋이나 거듦","설거지하러 가니 다 해 놓음","출근하려다 보니 아직 연휴","겨울 코트에서 오만 원 나옴","초콜릿, 그냥 생각나서 샀대","미룬 전화, 저쪽에서 먼저 옴","보름달 보러 다 같이 나감","카드값 빠졌는데 돈이 남음","일요일 밤인데 내일도 쉼"]),
 all=dict(font="eommasalang",title="이걸 받은 사람의 2027년",ts=128,fs=87,sw=1,ink=(34,32,46),tint=(247,239,220),rule=0,seed=31,rg=27,key="F",e1="읽다가 떠오른 사람 있죠?",note="이게 제일 큰 복",
  rows=["걱정하던 일이 싱겁게 끝남","세뱃돈, 나간 만큼 들어옴","작년 바지가 그냥 들어감","빌려준 돈이 먼저 연락 옴","자식이 전화함, 용건 없음","자다가 한 번도 안 깸","장마인데 무릎이 조용함","휴가 다녀왔는데 돈이 남음","명절인데 아무도 안 다툼","로또 맞춰 보고 조용히 방문 닫음","드디어 들음, 고생했다는 말","별일 없이 한 해가 감"]),
 parent=dict(font="oehalmeonigeul",title="이걸 받은 부모님의 2027년",ts=112,fs=82,sw=2,ink=(36,28,28),tint=(250,240,216),rule=0,seed=71,rg=33,key="F",e1="읽다가 부모님 생각났죠?",note="이게 제일 큰 복",
  rows=["병원에서 내년에 보자고 함","손주가 집에 안 간다고 함","계단을 올랐는데 숨이 안 참","꽃구경 사진이 잘 나옴","꽃 말고 자식이 직접 옴","새벽에 안 깨고 푹 주무심","비 오는데 무릎이 모르고 지나감","더운데 안 참고 에어컨 켜심","명절 끝나고도 전화가 옴","수상한 전화를 먼저 끊으심","엄마 김치가 제일이란 말 들으심","한 명도 안 빠지고 다 모임"]),
 family=dict(font="a-ppageul",title="이걸 받은 우리 가족의 2027년",ts=108,fs=84,sw=1,ink=(30,34,44),tint=(249,242,226),rule=0,seed=53,rg=58,key="F",e1="읽다가 우리 집 생각났죠?",note="이게 제일 큰 복",
  rows=["떡국 먹는데 나이 얘기 안 나옴","설날 윷놀이, 아무도 안 삐짐","아침에 깨우면 한 번에 일어남","가족사진에 눈 감은 사람 없음","외식 메뉴가 한 번에 정해짐","건강검진, 온 식구 이상 없음","에어컨 온도로 안 싸움","여행 간 날만 비가 안 옴","추석 설거지, 서로 하겠다고 함","단톡방 글에 전원 답장함","김장 날 한 명도 안 도망감","내년 떡국도 이 식구 그대로"]),
 coworker=dict(font="gangbujangnimche",title="이걸 받은 직장 동료의 2027년",ts=98,fs=78,sw=1,ink=(30,34,44),tint=(249,247,240),rule=1,seed=17,rg=62,key="G",e1="읽다가 옆자리 생각났죠?",note="이게 제일 큰 복",early=1,
  rows=["첫 회의가 10분 만에 끝남","설 연휴에 단톡방이 조용함","'잠깐 시간 돼요?'가 좋은 소식","최종 파일이 진짜 최종임","연차 사유를 안 물어봄","회식이 1차에서 끝남","메일 답장에 고맙다는 말이 옴","휴가 뒤에도 일이 안 쌓임","점심 메뉴를 3초 만에 정함","월요일 아침이 덜 무서움","평가 면담이 칭찬으로 끝남","버틴 게 아니라, 같이 다녔음"]),
 husband=dict(font="a-ppageul",title="이걸 받은 남편의 2027년",ts=118,fs=84,sw=1,ink=(26,40,92),tint=(249,243,228),rule=0,seed=83,rg=71,key="G",e1="읽다가 한 사람 떠올랐죠?",note="이거 하나면 됨",early=1,
  rows=["양말을 똑바로 벗어 놓음","설날에 먼저 일어나 전 부침","'내가 뭐 잘못했어?' 묻기 전에 앎","아무 날도 아닌데 꽃 사 옴","장모님 생신을 먼저 말함","'아무거나' 말고 메뉴를 말함","에어컨 필터를 혼자 닦음","휴가 계획을 짜 옴","리모컨을 넘겨줌","건강검진을 스스로 예약함","코 골다가 스스로 돌아누움","'당신 덕분이야' 소리 내서 말함"]),
 wife=dict(font="eommasalang",title="이걸 받은 아내의 2027년",ts=124,fs=86,sw=1,ink=(52,34,46),tint=(250,240,228),rule=0,seed=39,rg=88,key="F",e1="읽다가 그 사람 생각났죠?",note="이게 제일 큰 복",early=1,
  rows=["떡국을 남이 끓여 줌","설날에 제일 먼저 앉음","머리 자른 걸 하루 만에 알아봄","혼자 카페에 두 시간 앉아 있음","어버이날에 손이 안 젖음","장바구니를 안 들고 걸음","낮잠 자는데 아무도 안 깨움","휴가지에서도 밥을 안 함","추석 전날에 친구를 만남","사진에 찍사 말고 주인공임","김장이 '올해는 사 먹자'로 끝남","'고생했어' 말고 '고마워'를 들음"]),
 friend=dict(font="pen-script",title="이걸 받은 친구의 2027년",ts=122,fs=86,sw=1,ink=(24,44,108),tint=(250,250,246),rule=1,seed=91,rg=44,key="G",e1="읽다가 떠오른 친구 있죠?",note="이게 제일 큰 복",
  rows=["작심삼일을 서른 번 함","세뱃돈, 아직 받는 쪽임","월급이 카드값을 이김","벚꽃을 둘이 보러 감","답 없던 사람이 먼저 연락함","퇴근 5분 전에 아무도 안 부름","소개팅에 사진 그대로 나옴","휴가 내내 회사 전화 안 옴","추석에 아무도 결혼 안 물어봄","물려 있던 주식이 본전 옴","같이 일해서 좋다는 말 들음","이걸 보낸 사람이 아직 옆에 있음"]))[K]
ROWS=CFG["rows"]; import glob; HAND=glob.glob(f"/home/claude/fonts/ttf/*{CFG['font']}*")[0]; rg=np.random.default_rng(CFG["rg"]); INK=CFG["ink"]
R0,R1,N0,N1,B0,B1,E0=5.7,6.5,6.6,7.2,9.0,11.2,11.0
EARLY="early" in sys.argv or CFG.get("early")
if EARLY: R0,R1,N0,N1=2.3,3.0,3.1,3.7          # 평균 5초에 나가므로 제일 좋은 줄을 3초 안에
ROW0=402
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
    out=l[...,None]*np.array(CFG["tint"],np.float32)
    if CFG["rule"]:                                   # 줄 공책
        for q in range(ROW0+42,1772,83): d=np.exp(-((yy-q-1.5*np.sin(xx/260))/1.5)**2)[...,None]*.34; out=out*(1-d)+np.array((120,160,205),np.float32)*d
        d=np.exp(-((xx-78-1.2*np.sin(yy/300))/1.6)**2)[...,None]*.40; out=out*(1-d)+np.array((214,110,110),np.float32)*d
    return np.clip(out,0,255)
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
    e=hand(L,96,268,CFG["title"],CFG["ts"],CFG["sw"]+1,.6); wid.append(e)
    for i,t in enumerate(ROWS):
        y=402+i*83+(16 if i==11 else 0); n_=CFG["lab"][i] if "lab" in CFG else i+1; hand(L,(100 if n_<10 else 72)+rg.normal(0,3),y,f"{n_}{'일' if 'lab' in CFG else '월'}",CFG["fs"],CFG["sw"]+1,.8,track=7 if "lab" in CFG else 0); wid.append(hand(L,226+rg.normal(0,4),y+rg.normal(0,1.6),t,CFG["fs"],CFG["sw"],.8))
    print("줄 끝",[int(v) for v in wid]); d=ImageDraw.Draw(L)
    u=[(96+k*(wid[0]-96)/60,340+4*np.sin(k/9)+rg.normal(0,.5)) for k in range(61)]; d.line(u,fill=235,width=6,joint="curve")
    base=stamp(P,L,INK,11); N=Image.new("L",(W,HH),0); hand(N,250,1424,CFG["note"],CFG["fs"]+6,2,.7); full=stamp(base,N,RED,21,.86)
    pts=ring(50,1284,wid[-1]+(84 if "lab" in CFG else 46),1380); E=edge()[...,None]; yy,xx=np.mgrid[0:HH,0:W].astype(np.float32)
    bg=np.zeros((HH,W,3),np.float32)+np.array((13,9,7),np.float32); bg+=np.exp(-(((xx-540)/620)**2+((yy-1980)/760)**2))[...,None]*np.array((74,34,10),np.float32)
    lit=.90+.13*np.exp(-(((xx-540)/760)**2+((yy-1250)/900)**2)); lit=lit[...,None]
    sh=cv2.GaussianBlur(E[...,0],(0,0),22)[...,None]; back=np.clip(bg*(1-.6*sh),0,255)
    A=(base*lit)*E+back*(1-E); C=(full*lit)*E+back*(1-E); A,C=[np.clip(v,0,255).astype(np.uint8) for v in(A,C)]
    # 타는 차례: 왼쪽 아래에서 위로
    h=(1790-yy)+.30*xx+72*noise(HH,W,230,CFG["seed"])+26*noise(HH,W,64,CFG["seed"]+1)+7*noise(HH,W,13,CFG["seed"]+2)+2.5*noise(HH,W,4,CFG["seed"]+3); h0,h1=float(h[1700:1772,30:200].min())-20,float(h.max())+70
    tx=np.asarray(L)>40; tx|=np.asarray(N)>40; HS=float(h[tx].min())-112; hb=float(np.percentile(h[1755:1772,40:140],55)); print("천천히 타는 끝",round(hb),round(HS)); FL=flames(); fx=[(60,.50,0,0),(160,.74,3,21),(285,.80,1,9),(430,.62,2,3),(590,.92,3,15),(760,.70,0,21),(920,.84,1,30),(1030,.58,2,26)]
    sp=[dict(t=rg.uniform(.2,B0) if n<34 else rg.uniform(B0+.2,TOT-1),x=rg.uniform(40,420) if n<34 else rg.uniform(60,1020),v=rg.uniform(170,420),r=rg.uniform(1.1,3.0),l=rg.uniform(.9,1.5),p=rg.uniform(0,6),s=rg.uniform(10,46)) for n in range(170)]
    def front(x,Hc):
        c=h[:,min(W-1,max(0,int(x)))]; k=np.nonzero(c>Hc)[0]; return int(k[-1]) if len(k) else -400
    def layer(fn,col):
        l=Image.new("L",(W,HH),0); fn(l); return np.asarray(l,np.float32)[...,None]/255*np.array(col,np.float32)
    def width(t,size): f=ImageFont.truetype(HAND,size); return sum(f.getlength(c) if c!=" " else size*.27 for c in t)
    def ctr(l,y,t,size,sw=1,tr=0):
        k=len(t.replace(" ",""))*tr; size=int(min(size,size*(880-k)/width(t,size))); hand(l,540-(width(t,size)+k)/2,y,t,size,sw,track=tr)
    CR=(248,236,212); GO=(240,206,150)
    t1=layer(lambda l:ctr(l,520,CFG["e1"],118,2),CR); t2=layer(lambda l:ctr(l,668,"소원은 많이 나눌수록 잘 이뤄진대요",124,2,5),(255,214,140))
    def adr(l):
        d=ImageDraw.Draw(l); d.text((540,906),"소원 비는 곳, 가상 절 일수사 오는 법",font=ImageFont.truetype(SERIF,42,index=1),fill=215,anchor="mm"); d.line((210,956,870,956),fill=110,width=2)
        z=int(min(88,88*720/width("3. 소원 한 줄 적고 태우기, 무료",88))); x=hand(l,200,1032,"1.",z,2,.3); d.text((x+z*.3,1034),"hongchaksa.kr",font=ImageFont.truetype(SERIF,62,index=1),fill=255,anchor="lm"); hand(l,x+z*.3+ImageFont.truetype(SERIF,62,index=1).getlength("hongchaksa.kr")+z*.3,1032,"열기",z,2,.4)
        for n,t in enumerate(("2. 화면을 내려 일수사 누르기","3. 소원 한 줄 적고 태우기, 무료")): hand(l,200,1138+n*106,t,z,2,.6)
    t3=layer(adr,CR)
    bgu=np.clip(bg+np.random.default_rng(3).normal(0,1.7,(HH,W,1)),0,255).astype(np.float32)
    sil=T/f"s_{K}.mp4"; stills={0,60,int(4*30),int(6.8*30),int(8.7*30),int(9.6*30),int(10.2*30),int(10.8*30),int(12*30),int(TOT*30)-1}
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
            z=f.astype(np.float32)+(t1*ramp(t,E0+.3,E0+.6)+t2*ramp(t,E0+.8,E0+1.2)+t3*ramp(t,E0+1.7,E0+2.1))*g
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
        if k in stills: Image.fromarray(f).save(T/f"k_{K}_{k:03d}.jpg",quality=92)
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
    fx=T/f"fire_{K}.wav"; d=(np.clip(out,-1,1)*32767).astype(np.int16)
    with wave.open(str(fx),"wb") as h: h.setnchannels(1); h.setsampwidth(2); h.setframerate(SR); h.writeframes(d.tobytes())
    mu=T/f"m_{K}.wav"; hcs_music.make(TOT,[(0,TOT,"romance",CFG["key"])],str(mu),room=.22); mx=T/f"x_{K}.wav"
    sfx.mix(TOT,str(mx),music=str(mu),music_gain=.62,events=[(R0,"scratch",.42),(N0+.05,"scratch",.25),(E0+.35,"chime",.40),(E0+1.85,"bell",.20)])
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(T/f"s_{K}.mp4"),"-i",str(mx),"-i",str(fx),"-filter_complex",f"[1:a]aformat=channel_layouts=stereo[a];[2:a]aformat=channel_layouts=stereo,volume=0.9[b];[a][b]amix=inputs=2:normalize=0,afade=t=out:st={TOT-.5}:d=0.5,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.72:level=false,aresample=48000[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",str(H/("pub/tmp_"+K+".mp4"))],check=True)
if __name__=="__main__":
    main("check" in sys.argv)
    if "check" not in sys.argv: sound()
