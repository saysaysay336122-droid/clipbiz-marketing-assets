import sys; from v14 import *; from data14 import T,U
ids=sys.argv[2:] or list(U); tt=[float(x) for x in sys.argv[1].split(',')]
im=[Image.fromarray(Scene(U[k]).frame(t, False)).resize((432,768),Image.LANCZOS) for k in ids for t in tt]; c=6
o=Image.new('RGB',(c*438,(len(im)+c-1)//c*774),'white'); [o.paste(x,(i%c*438,i//c*774)) for i,x in enumerate(im)]; o.save('/home/claude/wk9/s_U.jpg',quality=90)
for k in ids:
    if k[0]=='N': print(k,U[k]['rows'])
