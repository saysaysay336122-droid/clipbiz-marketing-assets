# 표지: 종이 화면을 조금 줄여 격자 화면에서도 글이 잘리지 않게 한다
import sys,cv2,numpy as np,subprocess
n=sys.argv[1]; t=dict(burn=4.35,award=6.0,month=7.8)[n]; subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",f"pub/{n}2027.mp4","-frames:v","1",f"tmp/c0_{n}.png"],check=True)
a=cv2.imread(f'tmp/c0_{n}.png'); b=cv2.GaussianBlur(cv2.imread('../261228/tmp/c1_friend.png'),(0,0),25)
s=.84; f=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=f.shape[:2]; x=(1080-w)//2; y=172; r=b[y:y+h,x:x+w].copy(); m=np.zeros((h,w),np.float32); m[int(70*s):int(1790*s),6:w-6]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]
b[y:y+h,x:x+w]=(np.maximum(r,f)*m+r*(1-m)).astype(np.uint8); cv2.imwrite(f'pub/{n}2027_cover.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,93])
