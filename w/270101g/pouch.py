"""복주머니에 생긴 글자 같은 자국을 주머니 색으로 메운다."""
import cv2, numpy as np
from PIL import Image
spec={'ba0':(160,1144,10),'ba1':(376,1142,290),'ba2':(733,1144,570),'ba3':(934,1134,850)}; g=Image.new('RGB',(1500,400),(60,110,200))
for n,(k,(x,y,ox)) in enumerate(spec.items()):
    a=np.asarray(Image.open(f'tmp/spr_bak/{k}.png')).copy(); q=min(270/a.shape[1],480/a.shape[0]); cx,cy=(x-ox)/q,(y-990)/q; rgb=a[...,:3].astype(np.float32)
    gd=((rgb[...,1]>90)&(rgb[...,0]-rgb[...,1]<95)).astype(np.uint8); gd=cv2.morphologyEx(gd,cv2.MORPH_OPEN,np.ones((5,5))); gold=cv2.dilate(gd,np.ones((11,11)))>0; ok=((~gold)&(a[...,3]>250)).astype(np.float32)
    Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]]; r=np.sqrt(((X-cx)/86)**2+((Y-cy)/98)**2); m=(np.clip((1.3-r)/.35,0,1)*ok)
    w=cv2.GaussianBlur(ok,(0,0),16)[...,None]+1e-4; f=cv2.GaussianBlur(rgb*ok[...,None],(0,0),16)/w; m=m[...,None]
    a[...,:3]=np.clip(rgb*(1-m)+f*m,0,255); Image.fromarray(a).save(f'spr/{k}.png'); z=Image.fromarray(a[:560]).resize((360,int(560*360/a.shape[1]))); g.paste(z,(n*370,0),z)
s=np.asarray(Image.open('spr/ba0.png')).copy()[:590]; o=np.asarray(Image.open('tmp/spr_bak/po.png')).copy(); o[...,:3]=s[...,:3]; Image.fromarray(o).save('spr/po.png'); g.save('tmp/po.jpg')
