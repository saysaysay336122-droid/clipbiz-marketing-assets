import sys
from PIL import Image,ImageDraw
def sh(fs,out,n=7,w=300):
    h=int(w*16/9); R=(len(fs)+n-1)//n; W=Image.new('RGB',(n*(w+6),R*(h+6)),'#933')
    for i,f in enumerate(fs):
        im=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(im).line((0,int(h*.78),w,int(h*.78)),fill='red'); W.paste(im,(i%n*(w+6),i//n*(h+6)))
    W.save(out,quality=88)
if __name__=='__main__':
    sh([f'w/L{i:02d}f.png' for i in range(1,15)],'s_L.jpg'); sh([f'w/P{i:02d}f.png' for i in range(1,8)]+[f'w/S{i:02d}f.png' for i in range(1,8)],'s_PS.jpg')
