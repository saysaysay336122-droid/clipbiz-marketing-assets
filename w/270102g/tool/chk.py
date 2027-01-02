import glob,subprocess,json,numpy as np,soundfile as sf,pyloudnorm as pl
n=0
for p in sorted(glob.glob('pub/*.mp4')):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout); v=[s for s in j['streams'] if s['codec_type']=='video'][0]
    subprocess.run(['ffmpeg','-y','-v','error','-i',p,'/tmp/x.wav']); x,sr=sf.read('/tmp/x.wav'); L=pl.Meter(sr).integrated_loudness(np.vstack([x]*2)); pk=20*np.log10(abs(x).max()); X=abs(np.fft.rfft(x.mean(1)))**2; f=np.fft.rfftfreq(len(x),1/sr); lo=X[f<120].sum()/X.sum()*100; D=float(j['format']['duration']); n+=1
    ok=v['width']==1080 and v['height']==1920 and -20<=L<=-15.5 and pk<-1 and lo<20 and 6.5<D<8.3
    print(p[4:-4],round(D,2),round(L,1),round(pk,1),round(lo,1),'' if ok else '<<<',end=' | ')
print(n)
