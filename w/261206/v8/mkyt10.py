import json,sys
src=open('mkyt9.py').read().rsplit('for c in sys.argv',1)[0]
exec(src)
ids={}
for f in ('yt8_done.txt','yt9_done.txt'):
    for l in open(f):
        if l.strip(): p=l.split(); ids[p[0]]=p[1:]
def info10(c):
    d=json.loads(info9(c))
    d['media']=[f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261206/short10/{c}_v10_short.mp4"]
    return json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    i,u=ids[c]; print('##',c,i,u); print(info10(c))
