import sys,cv2,numpy as np
n=sys.argv[1]; a=cv2.imread(f'tmp/c0_{n}.png'); b=cv2.GaussianBlur(cv2.imread(f'tmp/c1_{n}.png'),(0,0),25)
s=.84; f=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=f.shape[:2]; x=(1080-w)//2; y=172; r=b[y:y+h,x:x+w].copy(); m=np.zeros((h,w),np.float32); m[int(70*s):int(1790*s),6:w-6]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]
b[y:y+h,x:x+w]=(np.maximum(r,f)*m+r*(1-m)).astype(np.uint8); cv2.imwrite(f'pub/wish2027_{n}_cover.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,93])
