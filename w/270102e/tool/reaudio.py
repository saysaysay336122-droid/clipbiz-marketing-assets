import sys, subprocess, pathlib; sys.path.insert(0,'/home/claude/wk5'); import doc, rec
H=pathlib.Path('/home/claude/wk5')
def go(k):
    if k[0]=='D': w=doc.sound(k,doc.scene(k)[1])
    else: c,seg,snd,T,P=rec.compile(k); w=H/f'tmp/{k}.wav'; rec.sound(k,snd,T,P,w)
    v=H/f'pub/{k}.mp4'; o=H/f'tmp/{k}_x.mp4'
    import soundfile as sf, numpy as np
    for _ in range(3):
        subprocess.run(['ffmpeg','-v','quiet','-y','-i',str(w),'-c:a','aac','-b:a','192k','/tmp/z.m4a']); subprocess.run(['ffmpeg','-v','quiet','-y','-i','/tmp/z.m4a','-c:a','pcm_f32le','/tmp/z.wav']); pk=20*np.log10(np.abs(sf.read('/tmp/z.wav')[0]).max()+1e-9)
        if pk<-1: break
        x,sr=sf.read(w); sf.write(w,x*10**((-1.4-pk)/20),sr,subtype='PCM_24')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(v),'-i',str(w),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-map_metadata','-1','-movflags','+faststart','-shortest',str(o)],check=True); o.replace(v)
for k in sys.argv[1:]: go(k)
