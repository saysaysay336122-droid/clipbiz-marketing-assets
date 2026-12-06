import json,sys,os
R={r['c']:r for r in json.load(open('igfb9_rows.json'))}
G='https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/'
ids={}
for f in ['igfb8_done.txt','igfb9_done.txt']:
    for l in open(f):
        if l.strip(): a=l.split(); ids[a[0]]=(a[1],a[2])
def info(c):
    r=R[c]
    cov = G+f'261206/out9/{c}_v9_1.jpg' if os.path.exists(f'../out9/{c}_v9_1.jpg') else G+f'261206/out8/{c}_v8_1.jpg'
    med=[cov]+[G+f'261206/out10/{c}_v10_{i}.jpg' for i in range(2,8)]
    alt=list(r['alt'])
    if c=='IN01': alt[0]="1/7 채용 전에 '장애가 있는지' 검사부터 하자고요?"
    d={"providers":[{"network":"instagram"},{"network":"facebook"}],"publicationDate":{"dateTime":r['dt'],"timezone":"Asia/Seoul"},"text":r['text'],"firstCommentText":r['fc'],"media":med,"mediaAltText":alt,"autoPublish":True,"draft":False,"shortener":False,"hasNotReadNotes":False,"smartLinkData":{"ids":[]},"descendants":[],"facebookData":{"type":"POST"},"instagramData":{"type":"POST","showReelOnFeed":True,"isAiGenerated":False}}
    return json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    i,u=ids[c]; print('##',c,R[c]['blog'],i,u); print(info(c).replace(G,'@'))
