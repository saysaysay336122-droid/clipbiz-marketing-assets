# '이걸 받은' 시리즈 다음 편 시안 세 장(상장, 태어난 달, 태우고 가요)
import sys, glob; from pathlib import Path
H=Path(__file__).resolve().parent; sys.argv=["x","all"]; sys.path.insert(0,str(H.parent/"261228")); import wish7 as V, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,HH=1080,1920; TT=lambda n:glob.glob(f"/home/claude/fonts/ttf/*{n}*")[0]; BOKU="/home/claude/fonts/npm/yuji-boku_ttf.json"
yy,xx=np.mgrid[0:HH,0:W].astype(np.float32)
def setf(font,rg,tint=(247,239,220),rule=0): V.HAND=TT(font); V.rg=np.random.default_rng(rg); V.CFG=dict(V.CFG,tint=tint,rule=rule)
def L(): return Image.new("L",(W,HH),0)
def width(t,size): f=ImageFont.truetype(V.HAND,size); return sum(f.getlength(c) if c!=" " else size*.27 for c in t)
def ctr(l,y,t,size,sw=1,jit=.7): V.hand(l,540-width(t,size)/2,y,t,size,sw,jit)
def scene(img,E):
    bg=np.zeros((HH,W,3),np.float32)+np.array((13,9,7),np.float32); bg+=np.exp(-(((xx-540)/620)**2+((yy-1980)/760)**2))[...,None]*np.array((74,34,10),np.float32)
    lit=(.90+.13*np.exp(-(((xx-540)/760)**2+((yy-1000)/900)**2)))[...,None]; sh=cv2.GaussianBlur(E[...,0],(0,0),22)[...,None]; back=bg*(1-.6*sh)
    return (img*lit)*E+back*(1-E),bg
def save(a,n): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(H/f"tmp/{n}.png")
def award():
    setf("eommasalang",5,(250,243,224)); P=V.paper(); E=V.edge()[...,None]
    fr=L(); d=ImageDraw.Draw(fr)
    for i,w in((70,9),(92,3)): d.rectangle((i,i+72,W-i,HH-i-138),outline=255,width=w)
    for x,y in((70,142),(W-70,142),(70,1712),(W-70,1712)): d.ellipse((x-17,y-17,x+17,y+17),fill=255)
    P=V.stamp(P,fr,(176,132,58),3,.86); l=L(); d=ImageDraw.Draw(l); f=ImageFont.truetype(V.SERIF,176,index=1)
    d.text((372,318),"상",font=f,fill=255,anchor="mm"); d.text((708,318),"장",font=f,fill=255,anchor="mm")
    ctr(l,486,"올해 제일 애쓴 사람 상",92,2); V.hand(l,560,612,"이걸 받은 분",84,2,.6)
    for i,t in enumerate(("위 사람은 2026년 한 해 동안","힘들어도 '괜찮아' 하고","아파도 '별거 아니야' 하고","제일 늦게 앉아 제일 먼저 일어났기에","이 상을 드립니다")): ctr(l,756+i*108,t,84 if i!=3 else 78,1)
    img=V.stamp(P,l,(38,32,36),11); r=L(); ctr(r,1330,"부상  2027년엔 먼저 앉아서 쉬기",80,2); img=V.stamp(img,r,(168,34,34),9,.86)
    b=L(); ctr(b,1476,"2026년 12월 31일",66,1); V.hand(b,392,1602,"홍 책 사",92,2,.5); img=V.stamp(img,b,(38,32,36),13)
    s=L(); d=ImageDraw.Draw(s); d.rounded_rectangle((706,1532,846,1672),14,outline=255,width=10); g=ImageFont.truetype(V.SERIF,54,index=1)
    for t,x,y in(("책",742,1572),("사",742,1634),("홍",810,1572),("인",810,1634)): d.text((x,y),t,font=g,fill=255,anchor="mm")
    s=s.rotate(-4,Image.BICUBIC,center=(776,1602)); m=np.asarray(s,np.float32)*np.clip(.93+.16*V.noise(HH,W,7,4),.35,1); img=V.stamp(img,Image.fromarray(m.astype(np.uint8)),(190,30,28),17,.9)
    a,_=scene(img,E); save(a,"award")
def month():
    setf("a-ppageul",21,(248,241,224)); P=V.paper(); E=V.edge()[...,None]; l=L()
    V.hand(l,96,170,"이걸 받은 사람",66,1,.6); e=V.hand(l,96,284,"태어난 달만 보세요",134,3,.5); d=ImageDraw.Draw(l); d.line([(96+k*(e-96)/60,366+4*np.sin(k/9)) for k in range(61)],fill=235,width=7,joint="curve")
    R=["말 안 해도 다들 챙겨 줌","미루던 그 일, 드디어 끝냄","요즘 좋아 보인단 말 들음","먼저 사과받음","뜻밖의 사람이 밥을 삼","푹 잠. 그냥 푹 잠","참았던 말, 웃으면서 함","통장 보고 두 번 웃음","오랜 친구가 먼저 연락함","애쓴 일에 내 이름이 남음","여행 가방을 두 번 쌈","제일 늦게, 제일 크게 웃음"]
    m=L(); w=[]
    for i,t in enumerate(R): y=452+i*92; V.hand(m,92 if i<9 else 66,y,f"{i+1}월생",80,2,.6); w.append(V.hand(l,316,y,t,82,1,.7))
    print([int(v) for v in w]); img=V.stamp(P,l,(34,32,46),11); img=V.stamp(img,m,(168,34,34),12,.86); q=L(); ctr(q,1640,"옆 사람은 몇 월생이에요?",88,2); img=V.stamp(img,q,(34,32,46),14); a,_=scene(img,E); save(a,"month")
def burn():
    setf("eommasalang",9,(247,239,220)); T=["괜찮은 척","답 없는 연락 기다리기","새벽 두 시의 걱정","'내가 하고 말지'","남의 말 세 번 곱씹기","먼저 미안하다고 하던 버릇"]
    P=V.paper(); E=V.edge()[...,None]; l=L(); V.hand(l,96,196,"2026년,",92,2,.6); e=V.hand(l,96,322,"여기서 태우고 가요",134,3,.5); st=L(); d=ImageDraw.Draw(st)
    for i,t in enumerate(T):
        y=512+i*128; x=V.hand(l,130,y,t,104,1,.7)
        if i<4: d.line([(118+k*(x-104)/40,y+6*np.sin(k/5+i)+(k-20)*-.25) for k in range(41)],fill=255,width=9,joint="curve")
    img=V.stamp(V.stamp(P,l,(34,32,46),11),st,(168,34,34),12,.84); a,bg=scene(img,E)
    # 아래에서 불이 올라오는 장면
    h=(1790-yy)+.25*xx+72*V.noise(HH,W,230,31)+26*V.noise(HH,W,64,32)+7*V.noise(HH,W,13,33); dd=h-560
    def char(f,dd,E):
        br=np.clip(1-dd/64,0,1)[...,None]*E; f=f*(1-br*np.array((.52,.70,.86),np.float32)); ch=np.clip(1-dd/15,0,1)[...,None]*E; f=f*(1-ch)+np.array((14,9,7),np.float32)*ch
        g=np.clip(.5-dd/3,0,1)[...,None]; f=f*(1-g)+bg*g; em=np.exp(-((dd+1)/4.2)**2)*E[...,0]*np.clip(.55+.5*V.noise(HH,W,26,60),0,1.2); return f+cv2.GaussianBlur(em,(0,0),1.2)[...,None]*np.array((255,112,24),np.float32)*1.1+cv2.GaussianBlur(em,(0,0),9)[...,None]*np.array((255,92,16),np.float32)*.5
    f=np.clip(char(a,dd,E),0,255).astype(np.uint8); FL=V.flames()
    for x,s,i,o in((70,.55,0,4),(200,.7,3,21),(340,.6,1,9),(480,.55,2,3),(620,.72,3,15),(770,.6,0,21),(910,.65,1,30),(1020,.5,2,26)):
        k=np.nonzero(h[:,x]>560)[0]; y=int(k[-1]); v=FL[i][o]; v=cv2.resize(v,None,fx=s,fy=s); V.add(f,v,int(x-v.shape[1]*.5),int(y-v.shape[0]*.9+16))
    save(f,"burn1")
    # 타고 남은 한 조각
    P=V.paper(); l=L(); ctr(l,860,"여기까지 온 나",150,3,.6); img=V.stamp(P,l,(34,32,46),11); r=np.sqrt(((xx-540)/452)**2+((yy-866)/196)**2); dd=(1-r)*230+30*V.noise(HH,W,120,41)+15*V.noise(HH,W,40,42)+5*V.noise(HH,W,11,43)
    E1=np.ones((HH,W,1),np.float32); f=char(img*.93,dd,E1); c=L(); ctr(c,1206,"이건 2027년에 가져가요",104,2); f=f+np.asarray(c,np.float32)[...,None]/255*np.array((255,214,140),np.float32); save(f,"burn2")
award(); month(); burn()
A=[Image.open(H/f"tmp/{n}.png").resize((648,1152),Image.LANCZOS) for n in("award","burn1","burn2","month")]
o=Image.new("RGB",(648*4+60,1152),(255,255,255)); [o.paste(a,(i*668,0)) for i,a in enumerate(A)]; o.save(H/"tmp/sheet.jpg",quality=90)
