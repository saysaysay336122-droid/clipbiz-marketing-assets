import sys, json; from pathlib import Path
import numpy as np, soundfile as sf, librosa
H=Path(__file__).resolve().parent; R=H.parents[1]
sys.path[:0]=[str(R/"tools"),str(R/"w/261224"),str(R/"w/261219b"),str(R/"w/261213")]
import hcs_music, sfx, tbl6
END=17.8; L=.2
hcs_music.make(END,[(0,END,"theme","F")],str(H/"tmp_m.wav"),room=.2)
ev=[(0.02,"coin",.8),(1.90,"ding",.7),(2.88,"whoosh",.35),(4.80,"chime",.6),(6.36,"pop",.5),(9.2,"pop",.5),(11.5,"click",.9),(11.85,"ding",.55),(14.25,"coin",.7),(16.4,"logo",.55)]
sfx.mix(END,str(H/"tmp_b.wav"),music=str(H/"tmp_m.wav"),music_gain=.24,events=ev)
b,sr=sf.read(H/"tmp_b.wav"); b=np.stack([b,b],1) if b.ndim==1 else b
v,_=librosa.load(str(H/"voice.mp3"),sr=sr); v=v*(10**(-17/20)/np.sqrt(np.mean(v[np.abs(v)>.02]**2)))
m=b*.27; k=int(L*sr); n=min(len(v),len(m)-k); m[k:k+n]+=v[:n,None]
f=int(.7*sr); m[-f:]*=np.linspace(1,0,f)[:,None]; m=np.tanh(m/.95)*.95
sf.write(H/"tmp_x.wav",m,sr); tbl6.master(H/"tmp_x.wav",H/"a.wav")
