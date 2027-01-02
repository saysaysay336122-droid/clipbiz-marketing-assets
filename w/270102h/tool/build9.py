import sys,os; sys.path.insert(0,'/home/claude/wk7'); os.chdir('/home/claude/wk7'); import mk; from mk import *; os.chdir('/home/claude/wk9'); sys.path.insert(0,'/home/claude/wk9'); from data9 import *
os.makedirs('pub',exist_ok=True); os.makedirs('w',exist_ok=True)
if not os.path.exists('bg'): os.symlink('/home/claude/wk7/bg','bg')
M=[([(38,57,62,66),(35,54,59,62),(43,55,59,66),(45,57,61,64)],[(0,.9,78),(1,.9,74),(2,1.4,71),(3.3,.7,73)]),
([(41,57,60,65),(38,53,57,62),(46,53,58,62),(43,55,58,62)],[(0,1.2,77),(1.25,.7,74),(2,1.1,70),(3.1,.9,72)]),
([(43,55,59,62),(40,52,55,59),(36,55,60,64),(38,54,57,62)],[(0,.7,74),(.75,.5,76),(1.5,1.2,71),(3,1,69)]),
([(45,57,60,64),(41,57,60,65),(36,55,60,64),(43,55,59,62)],[(0,1,76),(1,1,72),(2.25,.7,67),(3,1,71)])]
B=P_=mk.P
TOP,BOT=214,1448  # 위는 계정 줄, 아래는 제목과 소개글이 덮는 자리(페이스북에서 세로 78%부터)를 비운다
def letter_img(title,body,ps):
    ts,bs=60,47; im=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(im); x=120; body=body.split('\n'); n1=sum(1 for l in body if l); n0=len(body)-n1
    lh=66; tot=lambda lh: ts*1.34*len(title)+54+lh*n1+lh*.72*n0+52+2*52
    while tot(lh)>BOT-TOP: lh-=1
    h=tot(lh); y=TOP+(BOT-TOP-h)/2; y0=y
    for t in title: d.text((x,y),t,font=F(B+'Pretendard-Bold.otf',ts),fill=(244,244,244)); y+=ts*1.34
    y+=54; mw=0; fb=F(B+'Pretendard-Medium.otf',bs); fp=F(B+'Pretendard-SemiBold.otf',38)
    for l in body:
        if l: d.text((x,y),l,font=fb,fill=(220,220,220)); mw=max(mw,d.textlength(l,font=fb))
        y+=lh if l else lh*.72
    y+=52
    for l in ps: d.text((x,y),l,font=fp,fill=(206,206,206)); mw=max(mw,d.textlength(l,font=fp)); y+=52
    tw=max(d.textlength(t,font=F(B+'Pretendard-Bold.otf',ts)) for t in title); return np.array(im).astype(np.float32),dict(lh=lh,top=int(y0),bot=int(y),right=int(x+max(mw,tw)))
def page_img(title,items,tail,foot2,ts=62,bs=47,lh=86,x=140,cover=False):
    r=np.random.default_rng(2); nz=lambda c,sx=1: cv2.resize(r.normal(0,1,(H//c+2,W//(c*sx)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    gr=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.8); rel=1+gr*.016+nz(5)*.006+nz(3,6)*.005+nz(160)*.010
    X,Y=np.meshgrid(np.arange(W),np.arange(H)); sh=1-.46*np.exp(-X/70)-.13*np.exp(-X/260); sh*=1-.10*((X/W-.45)**2+(Y/H-.42)**2); sh*=1+.03*np.sin(X/W*np.pi)
    base=np.array([236,229,214],np.float32)*(rel*sh)[...,None]
    Sx=Image.new('L',(W,H),0); d=ImageDraw.Draw(Sx); R=0
    if cover:
        y=H/2-len(title)*71
        for l in title:
            d.text((x-10,y),l,font=SE('Bold',100),fill=255); y+=142
    else:
        n=len(items); h=ts*1.36*len(title)+60+lh*n+26+66+50; y=TOP+(BOT-TOP-h)/2
        for l in title: d.text((x,y),l,font=SE('Bold',ts),fill=255); R=max(R,x+d.textlength(l,font=SE('Bold',ts))); y+=ts*1.36
        y+=60
        for k,l in enumerate(items): d.text((x+44,y),f'{k+1}.',font=SE('Medium',bs),fill=225,anchor='ra'); d.text((x+66,y),l,font=SE('Medium',bs),fill=238); R=max(R,x+66+d.textlength(l,font=SE('Medium',bs))); y+=lh
        y+=26; d.text((x,y),tail,font=SE('Medium',40),fill=215); R=max(R,x+d.textlength(tail,font=SE('Medium',40))); y+=66; d.text((x,y),foot2,font=SE('SemiBold',37),fill=222); R=max(R,x+d.textlength(foot2,font=SE('SemiBold',37))); y+=50
    m=np.array(Sx).astype(np.float32)/255; m=cv2.GaussianBlur(m,(0,0),.55); dx=(10*np.exp(-X/180)).astype(np.float32)
    m=cv2.remap(m,(X+dx).astype(np.float32),(Y+6*np.exp(-X/220)*((Y-H/2)/H)).astype(np.float32),cv2.INTER_LINEAR); m=m*(.95+gr*.05)
    return base*(1-m[...,None])+np.array([44,38,34],np.float32)*(rel*sh)[...,None]*m[...,None],dict(right=int(R),bot=int(y))
PSF=['추신. 수요일과 일요일마다 한 통씩 써요.','팔로우해 두면 다음 편지도 받아 볼 수 있어요.']; PSS=['추신. 다음 편지도 쓰고 있어요.','구독해 두면 받아 볼 수 있어요.']
save=lambda a,p: Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p,quality=93)
def one(k,still=False):
    vs=['f']+(['s'] if k in YT else [])
    if k[0]=='L':
        dt,ti,bo=L[k]; i=int(k[1:])-1
        c=Image.new('RGB',(W,H)); d=ImageDraw.Draw(c); t=CV[k]; z=118; y=H/2-len(t)*z*.67
        for l in t: d.text((90,y),l,font=F(B+'Pretendard-Bold.otf',z),fill=(245,245,245)); y+=z*1.34
        c.save(f'pub/{k}.jpg',quality=93)
        for v in vs:
            b=bo.replace('모레면 혼자','내일이면 혼자') if (k,v)==('L14','s') else bo; im,q=letter_img(ti,b,PSF if v=='f' else PSS); save(im,f'w/{k}{v}.png'); print(k,v,q,flush=True)
            if not still: T=8.0; w=f'w/{k}.wav'; loud(piano(T,*M[i%4],seed=4+i),-18,w); enc((im for _ in range(int(T*FPS))),w,f'pub/{k}{v}.mp4',T,14)
    if k[0]=='P':
        dt,ti,it,ta=P[k]; i=int(k[1:])-1; save(page_img(CV[k],it,ta,'',cover=True)[0],f'pub/{k}.jpg')
        for v in vs:
            im,q=page_img(ti,it,ta,'금요일마다 한 장씩. 팔로우해 두면 다음 장이 와요.' if v=='f' else '구독해 두면 다음 장도 받아 볼 수 있어요.'); save(im,f'w/{k}{v}.png'); print(k,v,q,flush=True)
            if not still: T=7.0; w=f'w/{k}.wav'; loud(piano(T,*([([(41,57,60,64),(43,55,59,62),(40,55,59,64),(45,57,60,64)],[(0,.8,72),(.8,.5,74),(1.5,1,71),(2.5,.6,67),(3.2,.8,69)])]+M)[[0,2,3][i%3]],seed=7+i),-17,w); enc((im for _ in range(int(T*FPS))),w,f'pub/{k}{v}.mp4',T,14)
    if k[0]=='S':
        dt,cl,ti,sf_,ss_,_=S[k]; z=Z[k]; T=6.8; st=dict(S06=1,S07=1,S04=1).get(k,1); cy=222+20+len(ti)*int(z*1.21)/2+(60 if len(ti)==4 else 0); A=sticker(ti,z,cy); top=cy+len(ti)*int(z*1.21)/2
        for v in vs:
            B1=sticker([sf_ if v=='f' else ss_],66,top+92,font=B+'Pretendard-ExtraBold.otf',px=36,py=13); C1=sticker(['화요일마다 하나씩, 팔로우해 두세요' if v=='f' else '구독해 두면 다음 편도 와요'],47,top+212,font=B+'Pretendard-Bold.otf',px=30,py=12,fill=(20,20,20),ink=(255,255,255))
            fr=next(iter(foot(cl,st,T))); save(comp(comp(comp(fr,A),B1),C1),f'w/{k}{v}.png'); 
            if v=='f': save(comp(fr,A),f'pub/{k}.jpg')
            print(k,v,'bot',int(top+255),flush=True)
            if not still:
                def g():
                    for n,f in enumerate(foot(cl,st,T)):
                        o=comp(f,A); t=n/FPS
                        if t>=1.6: o=comp(o,B1)
                        if t>=3.2: o=comp(o,C1)
                        yield o
                w=f'w/{k}.wav'; loud(guitar(T,seed=3+int(k[1:])),-16,w); enc(g(),w,f'pub/{k}{v}.mp4',T,18)
if __name__=='__main__':
    st=sys.argv[1]=='still'; ks=sys.argv[2:] or list(L)+list(P)+list(S)
    for k in ks: one(k,st)
