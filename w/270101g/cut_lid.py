import numpy as np, json
from PIL import Image
from scipy import ndimage as nd
from rembg import new_session, remove
S=new_session("isnet-general-use"); im=Image.open('src/s2.jpg')
B={'a00':(634,151,822,400),'a01':(319,294,474,515),'a02':(106,580,288,798),'a03':(839,728,970,931),'a04':(391,751,569,972),'a05':(620,818,785,1027),'a06':(1008,865,1178,1067),'a07':(785,939,954,1166),'a10':(1208,1032,1391,1235),'a11':(379,1105,569,1315),'a12':(657,1160,795,1363),'a13':(987,1163,1136,1366),'a14':(1077,1320,1275,1514),'a15':(845,1342,1029,1554),'a16':(335,1348,519,1564),'a17':(608,1416,776,1621),'a18':(512,560,668,764),'a19':(78,968,250,1170),'a20':(215,1110,395,1306),'a21':(912,1545,1100,1725),'a22':(495,1548,680,1760),'lid':(841,326,1486,969)}
info={}
for k,(x0,y0,x1,y1) in B.items():
    p=45 if k!='lid' else 60; c=(max(0,x0-p),max(0,y0-p),min(1536,x1+p),min(2752,y1+p)); cr=im.crop(c)
    m=np.asarray(remove(cr.resize((cr.width*3 if k!='lid' else cr.width,cr.height*3 if k!='lid' else cr.height),Image.LANCZOS),session=S,only_mask=True).resize(cr.size,Image.LANCZOS)).astype(float)/255
    L,n=nd.label(m>.3)
    if n>1:  # 가운데에 있는 덩어리만
        cy,cx=(y0+y1)/2-c[1],(x0+x1)/2-c[0]; s=nd.sum(m>.3,L,range(1,n+1)); keep=1+int(np.argmax(s)); m=m*nd.binary_dilation(L==keep,iterations=6)
    m=np.clip((m-.12)/.76,0,1); rgba=np.dstack([np.asarray(cr),(m*255).astype('uint8')]); Image.fromarray(rgba).save(f'spr/{k}.png'); info[k]=c
json.dump(info,open('spr/pos.json','w'))
g=Image.new('RGB',(1500,1300),(70,120,200)); x=y=0
for k in B:
    s=Image.open(f'spr/{k}.png'); s.thumbnail((240,300)); 
    if x+240>1500: x=0;y+=310
    g.paste(s,(x,y),s); x+=245
g.save('tmp/spr.jpg')
