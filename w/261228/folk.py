# 홍책사 옛 풍습 연작: greet(덕담), door(1월 1일 청소), shoes(설날 밤 신발), good(대보름 적선). 실사 사진과 영상만 사용(2026-12-28)
import subprocess, sys, json, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import light1 as Z
from light1 import S,T,H,W,HH,SE,SA,SB,WH,GO,SM,rd,u8,grid,night,text,put,zoom,fl,rp,shade,hcs_music,sfx,F
X=.28; xx,yy=grid(W,HH); G=lambda cx,cy,sx,sy:np.exp(-(((xx-cx)/sx)**2+((yy-cy)/sy)**2))[...,None]
def vid(name,ss,n,vf="",pts=1.0):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-i",str(S/name),"-vf",f"setpts=PTS*{pts},fps=30,{vf}scale=1080:1920:flags=area","-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout; return np.frombuffer(p,np.uint8).reshape(-1,HH,W,3)
def crop(f,x0,y0,x1): 
    im=rd(S/f"L/{f}.jpg"); h,w=im.shape[:2]; a,b,c=int(x0*w),int(y0*h),int(x1*w); hh=int((c-a)*HH/W); return cv2.resize(im[b:min(h,b+hh),a:c],(W,int(HH*(min(h,b+hh)-b)/hh)),interpolation=cv2.INTER_AREA)
def below(c,top,sky=(9,12,24),feather=160):
    f=np.zeros((HH,W,3),np.uint8); h=min(c.shape[0],HH-top); f[top:top+h]=c[:h]; a=np.clip((yy-top)/feather,0,1)[...,None]; return f,a,np.array(sky,np.float32)
def kb(img,d,z0=1.0,z1=1.05,cx=540,cy=1200): return lambda t:zoom(img,z0+(z1-z0)*t/d,cx,cy)
def film(v,k=1.0,off=0): return lambda t:cv2.convertScaleAbs(v[min(len(v)-1,int(t*30)+off)],alpha=k)
def lamp(base,lit,d,t0=.3,t1=.8,lo=0.0,**z):
    def f(t): k=lo+(1-lo)*rp(t,t0,t1); a=cv2.add(base,cv2.convertScaleAbs(lit,alpha=float(k*fl(t)))); return zoom(a,1.0+.05*t/d,z.get("cx",540),z.get("cy",1200))
    return f
# 손글씨
HAND=glob.glob("/home/claude/fonts/ttf/*eommasalang*")[0]
def paper():
    g=cv2.cvtColor(cv2.imread(str(S/"p7598248.jpg")),cv2.COLOR_BGR2GRAY).astype(np.float32); g=cv2.resize(g,(1280,1920))[:,:1080]; g=g/cv2.GaussianBlur(g,(0,0),60); l=1+(g-1)*.45
    for y0,s in((706,1),(1270,-1)): d=yy-y0-3*np.sin(xx/170); l*=1+.05*s*np.exp(-np.abs(d)/60)*np.sign(d); l*=1-.12*np.exp(-(d/2.2)**2); l*=1+.07*np.exp(-((d-5)/3)**2)
    l=l[...,None]*(.80+.24*G(540,820,760,1000)); return np.clip(l*np.array((248,238,216),np.float32),0,255)
class Pen:
    """한 글자씩 써 나간다. lines: (글, x, y, 크기, 색, 시작, 걸리는 초, 줄 긋기 시작 또는 None)"""
    def __init__(s,lines,seed=5):
        r=np.random.default_rng(seed); s.P=paper(); s.ev=[]; s.c={}
        for t,x,y,z,col,t0,du,st in lines:
            f0=ImageFont.truetype(HAND,z); L=sum(f0.getlength(c) if c!=" " else z*.27 for c in t)
            if x is None: x=540-L/2
            if x+L>1010: z=int(z*(1010-x)/L); f0=ImageFont.truetype(HAND,z)
            cx=x; m=len(t); dr=0
            for i,c in enumerate(t):
                if c==" ": cx+=z*.27; continue
                q=int(z*(1+r.normal(0,.03))); g=Image.new("L",(q*2,q*2),0); ImageDraw.Draw(g).text((q,q),c,font=ImageFont.truetype(HAND,q),fill=255,anchor="mm",stroke_width=2); g=g.rotate(r.normal(0,1.4),Image.BICUBIC); dr=dr*.7+r.normal(0,1.4)
                s.ev.append((t0+du*i/m,"g",(int(cx+f0.getlength(c)/2-q),int(y-q+dr),np.asarray(g,np.float32)/255*.92),col)); cx+=f0.getlength(c)
            if st is not None:
                pts=[(x-14+(cx-x+30)*u,y+6*np.sin(u*3+1)-6*u) for u in np.linspace(0,1,16)]
                for k in range(15): s.ev.append((st+.022*k,"l",(pts[k],pts[k+1]),(176,40,34)))
        s.ev.sort(key=lambda e:e[0]); s.T=[e[0] for e in s.ev]
    def at(s,t):
        n=int(np.searchsorted(s.T,t,side="right"))
        if n not in s.c:
            k=max([j for j in s.c if j<n],default=0); im=(s.c[k] if k in s.c else s.P).copy()
            for _,a,b,col in s.ev[k:n]:
                C=np.array(col,np.float32)/255
                if a=="g": x,y,g=b; h,w=g.shape; x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(HH,y+h); a2=g[y0-y:y1-y,x0-x:x1-x,None]; im[y0:y1,x0:x1]*=1-a2*(1-C)
                else:
                    m=np.zeros((HH,W),np.uint8); cv2.line(m,tuple(int(v*16) for v in b[0]),tuple(int(v*16) for v in b[1]),255,8,cv2.LINE_AA,4); im*=1-(m[...,None]/255*.86)*(1-C)
            s.c={n:im}
        return u8(s.c[n])
def pen(lines,d,seed=5):
    p=Pen(lines,seed); return lambda t:zoom(p.at(t),1.0+.025*t/d,540,900)
# 마지막 화면
def endcard(kind):
    im=rd(S/f"L/am-{'in' if kind=='hall' else 'out'}-261110b.jpg"); h=int(im.shape[0]*W/im.shape[1]); c=cv2.resize(im,(W,h),interpolation=cv2.INTER_AREA)
    if h>760: o=(h-760)//2; c=c[o:o+760]; h=760
    f=np.zeros((HH,W,3),np.float32)+np.array((13,15,22),np.float32); y0=870-h; f[y0:870]=c; k=np.clip((yy-834)/36,0,1)[...,None]*(yy<870)[...,None]; f=f*(1-k*.95)+np.array((13,15,22),np.float32)*k*.95; g=Image.fromarray(u8(f)); d=ImageDraw.Draw(g,"RGBA"); d.rounded_rectangle((30,776,148,818),10,fill=(0,0,0,110)); d.text((89,797),"AI 제작",font=F(SA,27),fill=(235,232,226,255),anchor="mm"); return np.asarray(g)
def endtext(head,lamp_=False,note=None):
    r=[(head,952,94,GO,SE,.28),("홍책사 안 가상 절, 일수사 오는 법",1060,46,SM,SA,.28),("1. hongchaksa.kr 열기",1180,60,WH,SB,.8),("2. 화면을 내려 일수사 누르기",1272,60,WH,SB,1.2)]
    if lamp_: r+=[("3. 연등 색 골라 달기, 30일 990원",1364,60,WH,SB,1.6),(note or "소원지 태우기는 무료예요",1474,48,GO,SB,2.1),("연등 값은 시주가 아닌 홍책사 이용료예요",1544,36,SM,SA,2.1)]
    else: r+=[("3. 소원 한 줄 적고 태우기",1364,60,WH,SB,1.6),("가입 없이 무료예요",1474,50,GO,SB,2.1),("적은 글은 저장하지 않아요",1544,38,SM,SA,2.1)]
    return r
# 대문
BOX=(180,0,800); s_=1080/620; dx=lambda x:(x-180)*s_
def gate():
    im=rd(S/"L/b37821291.jpg"); k=im.shape[1]/1000; c=cv2.resize(im[0:int(1920/s_*k),int(180*k):int(800*k)],(W,HH),interpolation=cv2.INTER_AREA); J=json.load(open("/home/claude/fonts/npm/yuji-boku_ttf.json")); tex=rd(S/"p7598248.jpg"); tex=cv2.resize(cv2.cvtColor(tex,cv2.COLOR_RGB2GRAY),(1280,1920)).astype(np.float32); tex/=cv2.GaussianBlur(tex,(0,0),40)
    m=np.zeros((HH,W),np.float32); f=c.astype(np.float32)
    for cx,t,tilt in((dx(589),"掃地黃金出",.8),(dx(391),"開門萬福來",-.7)):
        w,h=158,790; g=Image.new("L",(w,h),0); d=ImageDraw.Draw(g)
        for i,ch in enumerate(t): d.text((w/2,92+i*151),ch,font=ImageFont.truetype(J[ch],140),fill=255,anchor="mm")
        ink=np.asarray(g,np.float32)/255; p=(1+(tex[200:200+h,300:300+w]-1)*.8)[...,None]*np.array((246,236,212),np.float32); p*=1-.05*np.clip(np.abs(np.linspace(-1,1,w))-.7,0,1)[None,:,None]*3; p=p*(1-ink[...,None]*.93)+np.array((24,20,20),np.float32)*ink[...,None]*.93
        M=cv2.getRotationMatrix2D((w/2,h/2),tilt,1); M[:,2]+=(cx-w/2,1180-h/2); a=cv2.warpAffine(np.ones((h,w),np.float32),M,(W,HH),flags=cv2.INTER_LINEAR); q=cv2.warpAffine(p,M,(W,HH),flags=cv2.INTER_LINEAR); sh=cv2.GaussianBlur(cv2.warpAffine(np.ones((h,w),np.float32),M+np.float32([[0,0,5],[0,0,8]]),(W,HH)),(0,0),6)
        f*=1-.45*sh[...,None]*(1-a[...,None]); f=f*(1-a[...,None])+q; m=np.maximum(m,a)
    return f,m[...,None]
def gatelook():
    f,m=gate(); n=night(f,(.46,.50,.66),1.25,.62); wm=np.power(f/255,1.1)*(.25+.95*G(540,1180,430,620))*np.array((255,206,150),np.float32)*.42; b=n*.72+wm; strip=np.power(f/255,1.0)*np.array((236,224,198),np.float32); b=b*(1-m)+strip*m; return u8(b*np.clip((yy+260)/700,.38,1)[...,None])
def opening(img,d):
    y=rd(S/"L/b37436293.jpg"); k=y.shape[1]/1500; b=cv2.resize(y[int(230*k):int(985*k),int(700*k):int(1240*k)],(760,1190),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),2.2).astype(np.float32); b=np.clip(np.power(b/255,.72)*np.array((285,262,214),np.float32)+12,0,255); inn=np.zeros((HH,W,3),np.uint8); inn[680:680+1190,160:920]=u8(b)
    l,r,mid,t0,t1=int(dx(301)),int(dx(679)),int(dx(489.5)),int(411*s_),int(1031*s_); hz=1230; D=1500
    glow=cv2.GaussianBlur(cv2.resize(((np.abs(xx-540)<150)&(yy>t0)&(yy<t1)).astype(np.float32),(W//4,HH//4)),(0,0),46); glow=cv2.resize(glow,(W,HH))[...,None]*np.array((255,196,110),np.float32)
    def f(t):
        u=rp(t,.35,2.3); u=u*u*(3-2*u); th=np.radians(76)*u; o=img.copy()
        if u>0:
            o[t0:t1,l:r]=inn[t0:t1,l:r]
            for hx,ix,sg in((l,mid,1),(r,mid,-1)):
                w=abs(ix-hx); z=w*np.sin(th); q=D/(D+z); xi=hx+sg*w*np.cos(th)*q; v=lambda y:hz+(y-hz)*q
                A=np.float32([[hx,t0],[ix,t0],[ix,t1],[hx,t1]]); C=np.float32([[hx,t0],[xi,v(t0)],[xi,v(t1)],[hx,t1]]); M=cv2.getPerspectiveTransform(A,C); src=img; mk=np.zeros((HH,W),np.uint8); cv2.fillConvexPoly(mk,np.int32(A),255); a=cv2.warpPerspective(mk,M,(W,HH)); p=cv2.warpPerspective(src,M,(W,HH)); p=cv2.convertScaleAbs(p,alpha=float(1-.38*u)); o=np.where(a[...,None]>127,p,o)
            o=cv2.add(o,u8(glow*(.75*u)))
        return zoom(o,1.0+.07*t/d,540,1230)
    return f
# 편 구성
def greet():
    v=vid("v32905764.mp4",6,130,"",1.0); v2=vid("v32905764.mp4",24,150); K=(38,34,44); R=(150,34,30); d2=10.6; pr=[("건강하세요","건강해지셨다면서요"),("돈 많이 버세요","통장이 두둑해지셨다면서요"),("좋은 사람 만나","좋은 사람 만났다면서")]; ls=[]
    for i,(a,b) in enumerate(pr): y=360+i*452; q=.35+3.35*i; ls+=[(a,120,y,104,K,q,.7,q+.95),(b,120,y+165,126,R,q+1.35,1.0,None)]
    dk=u8(np.repeat(np.clip(1-.35*np.exp(-((yy-450)/420)**2),0,1)[...,None]*255,3,2)); sun=lambda v:(lambda t:cv2.multiply(v[min(len(v)-1,int(t*30))],dk,scale=1/255))
    return dict(name="greet2027",music=("theme","F"),end=("hall","소원도 이뤄진 것처럼 한 줄"),sc=[
     (3.9,sun(v),[("옛 어른들 덕담은 이랬대요",236,46,SM,SA,-1),("새해 인사 보낼 때",356,100,WH,SE,-1),("'하세요' 말고",494,116,GO,SE,-1),("'하셨다면서요'",640,116,GO,SE,-1)],0),
     (d2,pen(ls,d2),[],0),
     (4.2,sun(v2),[("벌써 이뤄진 것처럼",318,92,WH,SE,.28),("축하해 주는 말이",434,92,WH,SE,.28),("옛 덕담이래요",566,112,GO,SE,.7),("한국민족문화대백과 '덕담', 최남선의 풀이",684,42,SM,SA,1.2)],0),
     (5.0,pen([("그대로 베껴 보내셔도 돼요",None,330,90,(120,104,92),.3,.7,None),("2027년에 좋은 일이",110,600,122,K,1.0,.8,None),("참 많으셨다면서요.",110,775,122,K,1.9,.7,None),("축하드려요.",110,950,122,R,2.7,.5,None)],5.0,9),[],0)],
     sfx=[(3.9+.35+3.35*i+z,"scratch",g) for i in range(3) for z,g in((.0,.26),(.95,.40),(1.4,.30))]+[(3.9+10.6+.7,"chime",.28),(3.9+10.6+4.2+1.0,"scratch",.28),(3.9+10.6+4.2+1.9,"scratch",.26)],cover=(0,3.0))
def door():
    g=gatelook(); br=crop("15213501",.10,.0,.90); br=night(cv2.resize(br,(W,br.shape[0])),(.88,.70,.52),1.25,.55); f,a,s=below(u8(br),300,(20,13,10),220); brm=u8(f*a+s*(1-a)); dy=rd(S/"L/b37436293.jpg"); k=dy.shape[1]/1500; c=cv2.resize(dy[0:int(960*k),int(660*k):int(1200*k)],(W,1920),interpolation=cv2.INTER_AREA).astype(np.float32); c=u8(np.power(c/255,1.12)*np.array((246,236,222),np.float32)*(1-.62*np.exp(-((yy-440)/330)**2))[...,None])
    return dict(name="door2027",music=("theme","G"),end=("hall","문 열었으면 소원 하나"),sc=[
     (4.2,kb(g,4.2,1.0,1.05,540,1180),[("1월 1일에 청소하면",250,92,WH,SE,-1),("복이 나간다고요?",364,92,WH,SE,-1),("옛 대문엔 반대로",502,104,GO,SE,1.1),("적혀 있었어요",626,104,GO,SE,1.1)],1),
     (3.8,kb(g,3.8,1.46,1.54,1053,950),[("땅을 쓸면",330,100,WH,SE,.28),("황금이 나오고",462,116,GO,SE,.28),("소지황금출",582,48,SM,SA,.8)],1),
     (4.4,opening(g,4.4),[("문을 열면",330,100,WH,SE,.28),("만복이 들어온다",462,116,GO,SE,.28),("개문만복래",582,48,SM,SA,.8)],1),
     (4.0,kb(brm,4.0,1.0,1.05,540,1300),[("입춘이면 대문에",300,92,WH,SE,.28),("써 붙이던 글귀예요",418,100,GO,SE,.28),("한국민족문화대백과 '춘축'",532,42,SM,SA,.9)],0),
     (4.4,kb(c,4.4,1.0,1.05,540,1200),[("1월 1일 아침엔",318,92,WH,SE,.28),("현관 한 번 쓸고",440,108,GO,SE,.28),("창문 활짝 여세요",570,108,GO,SE,.7)],0)],
     sfx=[(1.1,"chime",.28),(4.2+3.8+.35,"whoosh",.40),(4.2+3.8+1.6,"chime",.34),(4.2+3.8+4.4+4.0+.3,"chime",.22)],cover=(0,2.0))
def shoes():
    c=crop("1909014",.585,.0,.96); c=cv2.resize(c,(W,HH)); n=night(c,(.20,.26,.42),1.25,.5); wm=np.power(c.astype(np.float32)/255,1.15)*G(560,1240,560,470)*np.array((255,190,120),np.float32); a=u8(n*np.clip((yy+100)/800,.35,1)[...,None]); hk=Z.hanok(508,1183,868,"a"); sn,sl=Z.snow()
    dm=Z.hanok(770,1240,800,"b"); hs=lambda p,on,lo:(lambda t:cv2.add(zoom(cv2.add(p[0],cv2.convertScaleAbs(p[1][1],alpha=float(lo*fl(t)))) if lo else p[0],1.0+.05*t/4.2,540,1200),cv2.merge([cv2.LUT(sn[int(t*30+on)%len(sn)],sl)]*3)))
    s1=crop("30723398",.37,.0,.745); s1=cv2.resize(s1,(W,int(s1.shape[0]*1.0))); f,al,sk=below(s1,520,(10,12,22),260); f2=night(f,(.34,.32,.36),1.25,.7)+np.power(f.astype(np.float32)/255,1.2)*G(560,1120,520,430)*np.array((255,186,110),np.float32)*.62; sv=u8(f2*al+sk*(1-al)); ms=crop("30772801",.20,.505,.62); ms=cv2.resize(ms,(W,ms.shape[0])); fm,am,skm=below(ms,560,(12,11,14),300); mesh=u8((np.power(fm.astype(np.float32)/255,.92)*np.array((272,214,150),np.float32)*(.35+.9*G(560,1130,620,460)))*am+skm*(1-am))
    return dict(name="shoes2027",lim=.42,music=("comedy","G"),end=("hall","식구 다 모인 밤, 소원 하나"),sc=[
     (4.0,lamp(a,u8(wm*.55),4.0,.2,.8,.35,cy=1240),[("설날 밤엔",300,100,WH,SE,-1),("식구들 신발을",430,108,GO,SE,-1),("방에 들여놓으세요",560,108,GO,SE,-1),("2027년 설날은 2월 7일이에요",676,44,SM,SA,.6)],1),
     (4.4,hs(hk,0,0),[("야광이라는 귀신이",318,88,WH,SE,.28),("밤에 몰래 내려와",432,88,WH,SE,.28),("맞는 신발을 신고 간대요",552,96,GO,SE,1.0)],1),
     (3.8,kb(sv,3.8,1.0,1.05,560,1150),[("그래서 대문에",318,92,WH,SE,.28),("체를 걸어 뒀는데",438,104,GO,SE,.28)],0),
     (4.2,kb(mesh,4.2,1.0,1.10,560,1120),[("구멍을 세다 잊고",300,88,WH,SE,.28),("또 세다 잊고 하다가",412,88,WH,SE,1.0),("날이 새 버린대요",540,108,GO,SE,1.9)],1),
     (4.6,lamp(a,u8(wm*1.05),4.6,.1,.5,.6,cy=1240),[("이번 설엔 모인 신발이",300,88,WH,SE,.28),("몇 켤레인지",420,104,GO,SE,.28),("한번 세어 보세요",546,104,GO,SE,.28),("다 모인 게 제일 큰 복이에요",664,48,SM,SA,1.4)],1)],
     sfx=[(.3,"click",.3),(4.0+1.0,"pop",.22),(4.0+4.4+3.8+1.0,"tick",.28),(4.0+4.4+3.8+1.3,"tick",.28),(4.0+4.4+3.8+1.6,"tick",.28),(4.0+4.4+3.8+1.9,"pop",.22),(4.0+4.4+3.8+4.2+.2,"chime",.28)],cover=(0,2.5))
def good():
    def stone(f,x0,x1,top,mx):
        c=crop(f,x0,.0,x1); fr,al,sk=below(c,top,(8,12,26),280); n=night(fr,(.30,.38,.60),1.35,.35)*(.72+1.05*G(mx,1300,460,600)); return u8(n*al+sk*(1-al))
    p1=stone("37387313",.22,1.0,260,640); p2=stone("39155404",.02,.98,300,600); co=crop("7272219",.24,.0,.76); fr,al,sk=below(co,596,(9,8,8),240); co=u8(fr.astype(np.float32)*1.05*al+sk*(1-al)); mv=vid("v4154929.mp4",5,150,"crop=1280:1080:420:0,scale=1080:912,pad=1080:1920:0:760:black,"); ln=Z.lantern()
    moon=film(mv,1.05)
    return dict(name="good2027",music=("romance","G"),end=("yard","이름 없이 연등 하나"),lamp=1,note="연등에는 이름이 남지 않아요",sc=[
     (4.0,kb(p1,4.0,1.0,1.06,560,1300),[("정월대보름엔",300,96,WH,SE,-1),("아무도 모르게",430,112,GO,SE,-1),("착한 일 하나 하세요",564,108,GO,SE,-1),("2027년 대보름은 2월 21일이에요",682,44,SM,SA,.6)],0),
     (3.8,kb(p2,3.8,1.0,1.06,540,1300),[("남들 건너라고",318,92,WH,SE,.28),("개울에 돌을 놓아 주고",436,96,GO,SE,.28)],0),
     (4.0,kb(co,4.0,1.0,1.05,540,1250),[("길에 돈주머니를 놓아",318,88,WH,SE,.28),("누가 주워 쓰게 했대요",434,96,GO,SE,.28)],0),
     (4.2,moon,[("그러면 한 해 액을",318,92,WH,SE,.28),("때운다고 믿었거든요",436,100,GO,SE,.28),("한국민족문화대백과 '적선'",552,42,SM,SA,.9)],0),
     (4.0,lamp(*ln,4.0,.2,.9,.25,cy=1150),[("누가 했는지는",318,92,WH,SE,.28),("안 밝혀도 돼요",436,104,GO,SE,.28)],1)],
     sfx=[(4.0+3.8+.3,"coin",.35),(4.0+3.8+4.0+4.2+.25,"chime",.30)],cover=(0,2.5))
def run(cfg,check):
    n=cfg["name"]; E=6.2; ec=endcard(cfg["end"][0]); sc=list(cfg["sc"])+[(E,kb(ec,E,1.0,1.03,540,500),endtext(cfg["end"][1],cfg.get("lamp"),cfg.get("note")),0)]; D=[s[0] for s in sc]; B=np.cumsum([0]+D); TOT=float(B[-1]); TX=[text(s[2]) for s in sc]; sh=shade()
    def scene(i,t):
        f=sc[i][1](t); f=cv2.multiply(f,sh,scale=1/255) if sc[i][3] else f; f=f.copy(); put(f,TX[i],t); return f
    ci,ct=cfg["cover"]; f=sc[ci][1](ct); f=(cv2.multiply(f,sh,scale=1/255) if sc[ci][3] else f).copy(); put(f,[r for r in TX[ci] if r[1].shape[0]>90],9); Image.fromarray(f).save(H/f"pub/{n}_cover.jpg",quality=93)
    sil=T/f"{n}_s.mp4"; stills={0}|{int((B[i]+x)*30) for i in range(len(D)) for x in(1.0,D[i]-.4)}; p=None if check else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{HH}","-r","30","-i","-","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p",str(sil)],stdin=subprocess.PIPE)
    for k in range(int(TOT*30)):
        if check and k not in stills: continue
        t=k/30; i=int(np.searchsorted(B,t,side="right")-1); f=scene(i,t-B[i])
        if i>0 and t-B[i]<X: e=(t-B[i])/X; f=cv2.addWeighted(scene(i-1,t-B[i-1]),1-e,f,e,0)
        if check: Image.fromarray(f).save(T/f"q_{n}_{k:04d}.jpg",quality=88)
        else: p.stdin.write(f.tobytes())
    if check: return
    p.stdin.close(); p.wait(); mu,mx=T/f"{n}_m.wav",T/f"{n}_x.wav"; st,ky=cfg["music"]; c=float(B[-2]); hcs_music.make(TOT,[(0,c,st,ky),(c,TOT,"theme",ky)],str(mu),room=.22); sfx.mix(TOT,str(mx),music=str(mu),music_gain=.72,events=[(float(a),b,g) for a,b,g in cfg["sfx"]]+[(c+.25,"bell",.32)])
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(sil),"-i",str(mx),"-filter_complex",f"[1:a]aformat=channel_layouts=stereo,afade=t=out:st={TOT-.7}:d=0.7,loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit={cfg.get("lim",.72)}:level=false,aresample=48000[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-map_metadata","-1","-movflags","+faststart","-shortest",str(H/f"pub/{n}.mp4")],check=True); print(n,round(TOT,1))
if __name__=="__main__":
    a=[v for v in sys.argv[1:] if v!="check"]
    for v in a or ["door","greet","shoes","good"]: run(globals()[v](),"check" in sys.argv)
