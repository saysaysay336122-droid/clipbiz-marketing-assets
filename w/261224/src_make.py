import sys,subprocess,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/"261220")]
import drama
drama.PIC=HERE.parent/"261221/pic"
for f in Path("/home/claude/v2/stock").glob("pexels_*.mp4"):
    t=HERE/"src"/f.name
    if not t.exists(): os.symlink(f,t)
P=dict(P20=(640,520),P28=(560,300),P08=(620,400),P62=(500,500),P44=(600,560),P04=(560,480),P09=(560,560),P03=(430,620))
for k,vl in P.items():
    out=HERE/"src"/f"pexels_{k}.mp4"
    if out.exists(): continue
    x,y=(vl[0]-90)/1080,(vl[1]+90)/1920; x=.5+(x-.5)*.35; y=min(.52,y+.06); p="b"+k[1:]
    drama.shots([dict(pic=p,d=1.6,a=(.5,.5,1.0),b=(x,y,1.07),vig=.45),dict(pic=p,d=12.4,a=(x,y,1.07),b=(x,y,1.15),vig=.45)],[],out); print(k,flush=True)
