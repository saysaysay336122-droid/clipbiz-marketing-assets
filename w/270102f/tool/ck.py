import subprocess,sys,glob,os,numpy as np,soundfile as sf,pyloudnorm as pl
for p in sys.argv[1:] or sorted(glob.glob('pub/*.mp4')):
    subprocess.run(['ffmpeg','-v','quiet','-y','-i',p,'-ar','48000','/tmp/a.wav']); x,sr=sf.read('/tmp/a.wav'); m=x.mean(1); X=np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; f=np.fft.rfftfreq(len(m),1/sr); tot=X.sum()
    n=sr//2; e=[round(20*np.log10(np.sqrt((m[i:i+n]**2).mean())+1e-9)) for i in range(0,len(m)-n,n)]
    print(os.path.basename(p),f'{len(m)/sr:.1f}s {pl.Meter(sr).integrated_loudness(x):.1f}LUFS 최고 {20*np.log10(np.abs(x).max()+1e-9):.1f}',[int(X[(f>=a)&(f<c)].sum()/tot*100) for a,c in((20,120),(120,500),(500,2000),(2000,6000),(6000,20000))],e)
