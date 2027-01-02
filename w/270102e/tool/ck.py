import subprocess,glob,os,numpy as np,soundfile as sf,pyloudnorm as pl
for p in sorted(glob.glob('/home/claude/wk5/pub/*.mp4')):
    if os.path.getsize(p)<2000: continue
    subprocess.run(['ffmpeg','-v','quiet','-y','-i',p,'-ar','48000','/tmp/a.wav']); x,sr=sf.read('/tmp/a.wav'); m=x.mean(1); X=np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; f=np.fft.rfftfreq(len(m),1/sr); tot=X.sum()
    print(os.path.basename(p),f'{len(m)/sr:.1f}s {pl.Meter(sr).integrated_loudness(x):.1f}LUFS 최고 {20*np.log10(np.abs(x).max()+1e-9):.1f}',[int(X[(f>=a)&(f<c)].sum()/tot*100) for a,c in((20,120),(120,500),(500,2000),(2000,6000),(6000,20000))], 'NaN' if np.isnan(x).any() else '')
