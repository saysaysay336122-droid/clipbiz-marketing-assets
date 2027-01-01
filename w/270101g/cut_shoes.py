import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
from rembg import new_session, remove
U='/mnt/user-data/uploads/Downloads/Wool_lambs_climbing_from_giftbox_f02444cf_2K.png'; Image.open(U).convert('RGB').save('src/p6.jpg',quality=95)
S=new_session("isnet-general-use")
L=lambda n: np.asarray(Image.open(f'src/{n}.jpg')).astype(np.float32)
def diff(a,b,t0,t1):
    d=np.abs(cv2.GaussianBlur(L(a),(0,0),2)-cv2.GaussianBlur(L(b),(0,0),2)).max(2); return np.clip((d-t0)/(t1-t0),0,1)
def isn(n,box):
    im=Image.open(f'src/{n}.jpg').crop(box); return np.asarray(remove(im,session=S,only_mask=True)).astype(float)/255
def save(n,box,m,out):
    im=np.asarray(Image.open(f'src/{n}.jpg').crop(box)); Image.fromarray(np.dstack([im,(np.clip(m,0,1)*255).astype('uint8')])).save(f'spr/{out}.png'); print(out,box)
def solid(m,mn=1500):
    b=m>.5; b=nd.binary_closing(b,iterations=7); b=nd.binary_fill_holes(b); l,n=nd.label(b); s=nd.sum(b,l,range(1,n+1)) if n else []; k=np.isin(l,[i+1 for i in range(n) if s[i]>mn]); return cv2.GaussianBlur(np.maximum(k*1.,0).astype(np.float32),(0,0),1.6)
# 현관: 신발마다 양과 선물
d=diff('s4c','p4',16,40)
for k,b in {'d0':(0,1690,520,2130),'d1':(560,1480,1000,1790),'d2':(1060,1540,1380,1850)}.items():
    save('s4c',b,solid(d[b[1]:b[3],b[0]:b[2]]),k)
# 낡은 신발: 왼쪽 양, 오른쪽 양
for k,b in {'e0':(170,1560,620,2240),'e1':(1000,1560,1480,2240)}.items():
    save('s5',b,isn('s5',b),k)
b=(300,1180,1380,2330); save('s6',b,isn('s6',b),'f0')
g=Image.new('RGB',(1800,900),(50,110,210)); x=0
for k in ('d0','d1','d2','e0','e1','f0'):
    s=Image.open(f'spr/{k}.png'); s.thumbnail((295,880)); g.paste(s,(x,0),s); x+=300
g.save('tmp/parts.jpg')
