import os, numpy as np, soundfile as sf, pyloudnorm as pl, mido, subprocess, pathlib
from scipy.signal import butter, sosfiltfilt
H=pathlib.Path('/home/claude/wk5'); SR=48000
PIANO=str(next(H.glob('sf/Upright*/*.sf2'))); GTR=str(next(H.glob('sf/Spanish*/*.sf2')))
def ld(i): x,s=sf.read(H/f'fs/w/{i}.wav'); return x if x.ndim==1 else x.mean(1)
def filt(x,lo=None,hi=None):
    if lo: x=sosfiltfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
    if hi: x=sosfiltfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
    return x
def rms(x): return np.sqrt((x**2).mean()+1e-12)
def norm(x,db): return x*10**(db/20)/rms(x)
def fade(x,a=.012,b=.03):
    x=x.copy(); na,nb=int(a*SR),int(b*SR); na=min(na,len(x)//2); nb=min(nb,len(x)//2); x[:na]*=np.linspace(0,1,na); x[-nb:]*=np.linspace(1,0,nb); return x
_c={}
def src(k):
    if k not in _c:
        if k=='pen': a=filt(ld('234016')[int(.3*SR):int(17*SR)],220,12000); b=filt(ld('499189')[int(2.3*SR):int(24*SR)],200,12000); _c[k]=(norm(a,-26),norm(b,-26))
        elif k=='stamp':
            x=filt(ld('784653'),70); _c[k]=[x[int(t*SR):int((t+.42)*SR)] for t in (5.5,11.55,15.45,16.85)]
        elif k=='tap':
            x=filt(ld('445048'),200); e=np.abs(x); out=[]; i=0
            while i<len(x)-SR//5:
                if e[i]>.012: out.append(x[max(0,i-60):i+int(.07*SR)]); i+=int(.15*SR)
                else: i+=1
            _c[k]=out
        elif k=='dot': _c[k]=norm(filt(ld('181420')[int(1*SR):int(28*SR)],180,11000),-26)
        elif k=='rcp': _c[k]=norm(filt(ld('345057')[:int(6.4*SR)],180,11000),-26)
        elif k=='room': _c[k]=norm(filt(ld('129443')[3*SR:55*SR],60),-26)
        elif k=='paper': _c[k]=norm(filt(ld('550862')[int(.35*SR):int(.95*SR)],150),-26)
    return _c[k]
def midi(notes,sfont,T,gain=.9,rev=.35):
    """notes: (시각, 길이, 음, 세기). 실제 녹음 악기로 낸다"""
    m=mido.MidiFile(ticks_per_beat=1000); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=1000000)); ev=[]
    for t,d,p,v in notes: ev+= [(t,1,p,v),(t+d,0,p,0)]
    ev.sort(key=lambda e:(e[0],e[1])); now=0
    for t,on,p,v in ev: dt=max(0,int(round(t*1000))-now); now+=dt; tr.append(mido.Message('note_on' if on else 'note_off',note=int(p),velocity=int(v),time=dt))
    tr.append(mido.MetaMessage('end_of_track',time=2500)); p=H/f'tmp/m{os.getpid()}.mid'; m.save(p); w=H/f'tmp/m{os.getpid()}.wav'
    subprocess.run(['fluidsynth','-ni','-q','-g',str(gain),'-r',str(SR),'-o','synth.reverb.active=1','-o','synth.reverb.room-size=.45','-o',f'synth.reverb.level={rev}','-o','synth.reverb.damp=.5','-o','synth.chorus.active=0','-F',str(w),sfont,str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x,_=sf.read(w); n=int(T*SR); x=x[:n] if len(x)>=n else np.vstack([x,np.zeros((n-len(x),2))]); return x
def hum(r,t,s=.012): return max(0,t+r.normal(0,s))
def cue(kind,T,P,seed=1):
    """P: 마지막 한 줄이 시작되는 때. 그 앞에서 멈췄다가 짧게 맺는다"""
    r=np.random.default_rng(seed); N=[]
    if kind=='dry':      # 기타, 무뚝뚝한 걸음
        b=.60; prog=[(45,(60,64)),(40,(59,62)),(41,(57,60)),(43,(59,62))]; t=.05; i=0
        while t<P-.35:
            bass,ch=prog[i%4]; N.append((hum(r,t),b*.9,bass,62+r.integers(-5,6)))
            for o in (.5,1.5):
                if t+o*b<P-.35: [N.append((hum(r,t+o*b),.13,p,44+r.integers(-6,6))) for p in ch]
            if i%4==3 and t+1.75*b<P-.35: N.append((hum(r,t+1.75*b),.2,67,48))
            t+=2*b; i+=1
        f=P+.25; [N.append((hum(r,f+k*.055),T-f,p,54-2*k)) for k,p in enumerate((36,43,52,59,62,67))]
    elif kind=='warm':   # 피아노, 느린 펼침
        b=.47; prog=[(41,48,57,64),(40,48,55,62),(38,45,53,60),(34,41,50,57)]; mel={0:72,2:69,5:67,8:72,10:74,13:69}; t=.05; i=0
        while t<P-.1:
            c=prog[(i//4)%4]; N.append((hum(r,t),b*4.2 if i%4==0 else b*2.5,c[i%4],(42 if i%4==0 else 35)+r.integers(-4,5)))
            if i%16 in mel: N.append((hum(r,t+.01),b*3,mel[i%16],46+r.integers(-3,4)))
            t+=b; i+=1
        f=max(t,P)+.15; [N.append((hum(r,f+k*.09),T-f+1,p,44-k)) for k,p in enumerate((34,41,50,57,60,65))]; N.append((f+1.0,T-f,67,40)) if f+1.4<T else None
    elif kind=='still':  # 피아노, 낮은 음 하나와 화음 하나
        b=.62; prog=[(38,(54,57,61)),(43,(54,59,62)),(38,(54,57,61)),(42,(52,57,61))]; mel=[(3,69),(9,66),(15,64),(21,66)]; t=.05; i=0
        while t<P-.2:
            k=i%3; lo,ch=prog[(i//3)%4]
            if k==0: N.append((hum(r,t),b*2.8,lo,40+r.integers(-3,4)))
            elif k==1: [N.append((hum(r,t,.008),b*1.8,p,30+r.integers(-3,4))) for p in ch]
            for a,p in mel:
                if i==a: N.append((hum(r,t),b*2.4,p,42))
            t+=b; i+=1
        f=max(t,P)+.1; [N.append((hum(r,f+k*.1),T-f+1,p,42-k)) for k,p in enumerate((31,43,50,54,59,66))]
    return midi(N,GTR if kind=='dry' else PIANO,T)
def mix(T,foley,music=None,mdb=-29,room=-58,out=None,lufs=-15.5):
    """foley: (시각, 종류, 길이, 세기dB)"""
    n=int(T*SR); o=np.zeros(n); r=np.random.default_rng(5)
    def put(t,x):
        i=int(t*SR); j=min(n,i+len(x))
        if 0<=i<n: o[i:j]+=x[:j-i]
    for t,k,d,g in foley:
        if k=='pen': s=src('pen')[int(r.random()<.35)]; L=int((d+.03)*SR); a=r.integers(0,len(s)-L-1); put(t,fade(s[a:a+L],.01,.05)*10**((g+r.normal(0,1))/20))
        elif k in('dot','rcp'): s=src(k); L=int(d*SR); a=r.integers(0,len(s)-L-1); put(t,fade(s[a:a+L],.006,.03)*10**(g/20))
        elif k=='stamp': s=src('stamp')[r.integers(0,4)]; put(t,fade(s,.002,.08)*10**(g/20)/np.abs(s).max())
        elif k=='tap': s=src('tap')[r.integers(0,len(src('tap')))]; put(t,fade(s,.0005,.02)*10**((g+r.normal(0,1.6))/20)/np.abs(s).max())
        elif k=='paper': put(t,fade(src('paper'),.01,.1)*10**(g/20))
    x=np.repeat(o[:,None],2,1)
    if room: q=src('room'); x+= (fade(q[:n],.15,.4)*10**((room+26)/20))[:,None]
    if music is not None: L=pl.Meter(SR).integrated_loudness(music); m=music*10**((mdb-L)/20); fo=int(.7*SR); m=m.copy(); m[-fo:]*=(np.linspace(1,0,fo)**1.2)[:,None]; x+=m
    x=np.stack([filt(x[:,c],55) for c in(0,1)],1); L=pl.Meter(SR).integrated_loudness(x); x*=10**((lufs-L)/20); lim=10**(-5.5/20); k=lim*.55; x=np.where(np.abs(x)>k,np.sign(x)*(k+(lim-k)*np.tanh((np.abs(x)-k)/(lim-k))),x)
    if out: sf.write(out,x,SR,subtype='PCM_24')
    return x
