import sys,os; sys.path.insert(0,'/home/claude/wk5'); os.chdir('/home/claude/wk5')
import numpy as np, types
_s=open('/home/claude/wk5/doc.py').read()
i=_s.index('def d06():'); j=_s.index('def d07():'); a=_s[i:j]
a=a.replace('y += 106','y += 97').replace('y += 128; d.text((84, y), "이자"','y += 112; d.text((84, y), "이자"').replace('y + 190, "안 갚아도 된다.", font=MOM, z=170','y + 150, "안 갚아도 된다.", font=MOM, z=150').replace('y + 380, "밥은 먹었니.", font=MOM, z=170','y + 312, "밥은 먹었니.", font=MOM, z=150'); assert a!=_s[i:j]; _s=_s[:i]+a+_s[j:]
i=_s.index('def d14():'); j=_s.index('def d01():'); a=_s[i:j]; b=a.replace('y = 388 + i * 164','y = 380 + i * 152').replace('y + 82, 1316, y + 82','y + 76, 1316, y + 76').replace('ys[7] + 52','ys[7] + 50').replace('ys[9] + 52','ys[9] + 50'); assert a!=b; _s=_s[:i]+b+_s[j:]
doc=types.ModuleType('doc'); doc.__file__='/home/claude/wk5/doc.py'; sys.modules['doc']=doc; exec(compile(_s,'doc.py','exec'),doc.__dict__)
from PIL import Image
SH={'D06':3.6,'D07':3.2,'D14':.8}   # 화면 높이의 %만큼 종이를 위로
def patch(k,p):
    c=doc.S[k]; import cv2; ph=cv2.imread(f'/home/claude/wk5/ph/{c["ph"]}.jpg').shape; f=c['w']/100*ph[1]/1080*1920*p/100/ph[0]*100; c['c']=(c['c'][0],c['c'][1]+f); return f
if __name__=='__main__':
    for k,p in SH.items(): print(k,patch(k,p))
    if sys.argv[1]=='build':
        import subprocess
        for k in sys.argv[2:]:
            D=doc.scene(k)[1]; w=doc.sound(k,D); out=f'/home/claude/wk9/pub/{k}.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-nostats','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(w),'-c:v','libx264','-preset','medium','-crf','19','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-map_metadata','-1','-movflags','+faststart',out],stdin=subprocess.PIPE)
            for t,D,f in doc.frames(k): p.stdin.write(f.tobytes())
            p.stdin.close(); p.wait(); D2=doc.scene(k)[1]
            for _,_,f in doc.frames(k,[D2.cover()]): Image.fromarray(f).save(f'/home/claude/wk9/pub/{k}.jpg',quality=93)
            print('OK',k,D.T,flush=True)
    if sys.argv[1]=='still':
        W=Image.new('RGB',(9*310,552),'#933'); i=0
        for k in SH:
            T=doc.scene(k)[1].T
            for t in (0.0,T*.5,-1):
                for _,D,f in doc.frames(k,[t]):
                    im=Image.fromarray(f).resize((304,540)); im.paste((255,0,0),(0,421,304,423)); W.paste(im,(i*310,6)); i+=1
        W.save('/home/claude/wk9/s_D.jpg',quality=88)
