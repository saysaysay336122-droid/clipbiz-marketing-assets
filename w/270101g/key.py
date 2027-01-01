"""초록 배경 양 모음 사진에서 한 마리씩 오려 낸다. a, b는 같은 양의 두 동작."""
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as nd
U='/mnt/user-data/uploads/Downloads/Wool_lambs_climbing_from_giftbox_%s_2K.png'
def key(im):
    a=np.asarray(im.convert('RGB')).astype(float)/255; r,g,b=a[...,0],a[...,1],a[...,2]
    d=g-np.maximum(r,b)*1.0                      # 초록이 남는 정도
    al=1-np.clip((d-.10)/.32,0,1); lim=np.maximum(r,b)*.98+.005; g2=np.minimum(g,lim)          # 초록 물 빼기
    return np.dstack([r,g2,b,al])
def cut(h,cols,rows,tag,info,ref=None):
    im=Image.open(U%h); W,H=im.size; A=key(im)
    for j in range(rows):
        for i in range(cols):
            x0,x1,y0,y1=W*i//cols,W*(i+1)//cols,H*j//rows,H*(j+1)//rows; c=A[y0:y1,x0:x1].copy(); al=c[...,3]
            L,n=nd.label(al>.25); s=nd.sum(al>.25,L,range(1,n+1)); big=[k+1 for k in range(n) if s[k]>s.max()*.02 and s[k]>2500]; keep=nd.binary_dilation(np.isin(L,big),iterations=5); al=al*keep; c[...,3]=al
            if ref is None or (i,j) not in ref:
                ys,xs=np.where(al>.05); bx=(max(0,xs.min()-25),max(0,ys.min()-25),min(x1-x0,xs.max()+25),min(y1-y0,ys.max()+25))
            else: bx=ref[(i,j)]
            info[(i,j)]=bx; q=(np.clip(c[bx[1]:bx[3],bx[0]:bx[2]],0,1)*255).astype('uint8'); Image.fromarray(q,'RGBA').save(f'spr/{tag}{j*cols+i}.png')
if __name__=='__main__':
    I={}; cut('809ef32a',2,3,'fa',I); cut('1d916479',2,3,'fb',{},None); cut('c5203880',2,2,'ba',{})
    import glob; g=Image.new('RGB',(1700,1500),(60,110,200)); 
    for n,t in enumerate([f'fa{k}' for k in range(6)]+[f'fb{k}' for k in range(6)]+[f'ba{k}' for k in range(4)]):
        s=Image.open(f'spr/{t}.png'); print(t,s.size); s.thumbnail((270,480)); g.paste(s,(10+(n%6)*280,10+(n//6)*490),s)
    g.save('tmp/key.jpg')
