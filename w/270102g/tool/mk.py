import sys,subprocess,numpy as np,cv2,soundfile as sf,os
sys.path.insert(0,'/home/claude/wk5'); import aud
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; P='/home/claude/wk3/font/'; MB='/home/claude/wk7/f/kfonts-maruburi-0.1.0/src/MaruBuri-'
F=lambda p,s: ImageFont.truetype(p,s)
SE=lambda w,z: ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSerifCJK-{w}.ttc',z,index=1)
def sticker(lines,size,cy,font=P+'Pretendard-Black.otf',px=40,py=13,fill=(255,255,255),ink=(12,12,12),gap=1.21):
    """인스타 기본 글씨처럼 줄마다 붙는 흰 바탕"""
    f=F(font,size); S=2; lh=int(size*gap); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); n=len(lines); top=cy-lh*n/2
    ws=[d.textlength(l,font=f) for l in lines]
    for i,w in enumerate(ws): d.rectangle((W/2-w/2-px,top+i*lh-py,W/2+w/2+px,top+(i+1)*lh+py),fill=255)
    a=cv2.GaussianBlur(np.array(m).astype(np.float32),(0,0),15); a=np.clip((a-127.5)/9+.5,0,1)
    im=Image.new('RGBA',(W,H),(0,0,0,0)); im=Image.fromarray(np.dstack([np.full((H,W,3),fill,np.uint8),(a*255).astype(np.uint8)])); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((W/2,top+(i+.5)*lh),l,font=f,fill=ink+(255,),anchor='mm')
    return np.array(im).astype(np.float32)
def comp(bg,o): a=o[...,3:]/255; return bg*(1-a)+o[...,:3]*a
def guitar(T,seed=3):
    r=np.random.default_rng(seed); ch=[(41,53,57,60,64),(43,55,59,62,67),(40,52,55,59,64),(45,52,57,60,64)]; b=T/4/8; N=[]
    for rep in range(3):
        for k,c in enumerate(ch):
            for i,p in enumerate((0,2,3,4,3,2,3,1)): N.append((rep*T+(k*8+i)*b+abs(r.normal(0,.006)),b*(6 if i==0 else 3.2),c[p],(56 if i==0 else 42)+r.integers(-5,6)))
    x=aud.midi(N,aud.GTR,3*T,rev=.45); n=int(T*aud.SR); return x[n:2*n]
def piano(T,prog,mel,seed=4,v=38):
    r=np.random.default_rng(seed); bar=T/len(prog); N=[]
    for rep in range(3):
        for k,c in enumerate(prog):
            t=rep*T+k*bar; N.append((t,bar*1.05,c[0],v+4))
            for i,p in enumerate(c[1:]): N.append((t+bar*(.25+.25*(i%3))+abs(r.normal(0,.01)),bar*.8,p,v-6+r.integers(-3,4)))
        for t,d,p in mel: N.append((rep*T+t*bar,d*bar,p,v+6+r.integers(-3,4)))
    x=aud.midi(N,aud.PIANO,3*T,rev=.5); n=int(T*aud.SR); return x[n:2*n]
def loud(x,lufs,out):
    import pyloudnorm as pl; m=pl.Meter(aud.SR); y=np.vstack([x]*3); x=x*10**((lufs-m.integrated_loudness(y))/20); pk=np.abs(x).max(); x=x*min(1,10**(-2/20)/pk); q=int(.006*aud.SR); x[:q]*=np.linspace(0,1,q)[:,None]; x[-q:]*=np.linspace(1,0,q)[:,None]; sf.write(out,x,aud.SR,subtype='PCM_24')
def enc(frames,wav,out,T,crf=17):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-t',f'{T}','-c:v','libx264','-preset','medium','-crf',str(crf),'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-map_metadata','-1','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
def foot(i,ss,T,zoom=1.0):
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-i',f'bg/{i}.mp4','-t',str(T+.2),'-r',str(FPS),'-vf',f'scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=increase,crop={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    for _ in range(int(T*FPS)):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    p.kill()
def street(name,i,ss,T,title,sub,size,cy=800,t2=2.0,sc=1400,dark=False):
    A=sticker(title,size,cy); B=sticker(sub,54,sc,font=P+'Pretendard-Bold.otf',px=34,py=12)
    def g():
        for k,f in enumerate(foot(i,ss,T)):
            o=comp(f,A); yield comp(o,B) if k/FPS>=t2 else o
    loud(guitar(T),-16,f'w_{name}.wav'); enc(g(),f'w_{name}.wav',f'o_{name}.mp4',T)
def letter(name,T,title,body,ts=56,bs=43,lh=64,x=132):
    im=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(im); n=len(body); h=ts+92+sum(lh if l else lh*.78 for l in body); y=(H-h)/2-30
    d.text((x,y),title,font=F(P+'Pretendard-Bold.otf',ts),fill=(240,240,240)); y+=ts+92
    for l in body:
        if l: d.text((x,y),l,font=F(P+'Pretendard-Medium.otf',bs),fill=(214,214,214))
        y+=lh if l else lh*.78
    d.text((x,y+54),'홍책사',font=F(P+'Pretendard-Medium.otf',30),fill=(120,120,120)); f=np.array(im).astype(np.float32)
    loud(piano(T,[(38,57,62,66),(35,54,59,62),(43,55,59,66),(45,57,61,64)],[(0,.9,78),(1,.9,74),(2,1.4,71),(3.3,.7,73)]),-18,f'w_{name}.wav'); enc((f for _ in range(int(T*FPS))),f'w_{name}.wav',f'o_{name}.mp4',T,14)
def page(name,T,title,items,tail,ts=60,bs=45,lh=99,x=150):
    r=np.random.default_rng(2); nz=lambda c,sx=1: cv2.resize(r.normal(0,1,(H//c+2,W//(c*sx)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    gr=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.8); rel=1+gr*.016+nz(5)*.006+nz(3,6)*.005+nz(160)*.010
    X,Y=np.meshgrid(np.arange(W),np.arange(H)); sh=1-.46*np.exp(-X/70)-.13*np.exp(-X/260); sh*=1-.10*((X/W-.45)**2+(Y/H-.42)**2); sh*=1+.03*np.sin(X/W*np.pi)
    base=np.array([236,229,214],np.float32)*(rel*sh)[...,None]
    S=Image.new('L',(W,H),0); d=ImageDraw.Draw(S); n=len(items); h=ts*1.3*len(title)+96+lh*n+110; y=(H-h)/2-20
    for l in title: d.text((x,y),l,font=SE('Bold',ts),fill=255); y+=ts*1.36
    y+=88
    for k,l in enumerate(items): d.text((x+44,y),f'{k+1}.',font=SE('Medium',bs),fill=225,anchor='ra'); d.text((x+66,y),l,font=SE('Medium',bs),fill=238); y+=lh
    d.text((x,y+46),tail,font=SE('Regular',39),fill=205); d.text((W/2+20,H-150),'글 홍책사',font=SE('Regular',29),fill=150,anchor='mm')
    m=np.array(S).astype(np.float32)/255; m=cv2.GaussianBlur(m,(0,0),.55)
    # 책등 쪽으로 살짝 휘게
    dx=(10*np.exp(-X/180)).astype(np.float32); m=cv2.remap(m,(X+dx).astype(np.float32),(Y+6*np.exp(-X/220)*((Y-H/2)/H)).astype(np.float32),cv2.INTER_LINEAR)
    m=m*(.95+gr*.05); f=base*(1-m[...,None])+np.array([44,38,34],np.float32)*(rel*sh)[...,None]*m[...,None]
    loud(piano(T,[(41,57,60,64),(43,55,59,62),(40,55,59,64),(45,57,60,64)],[(0,.8,72),(.8,.5,74),(1.5,1,71),(2.5,.6,67),(3.2,.8,69)],7),-17,f'w_{name}.wav'); enc((f for _ in range(int(T*FPS))),f'w_{name}.wav',f'o_{name}.mp4',T,14)
