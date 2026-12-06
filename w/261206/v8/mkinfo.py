import json,sys
R={r['c']:r for r in json.load(open('igfb8_rows.json'))}
G='https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/'
def info(c):
    r=R[c]
    med=[G+f'261206/out8/{c}_v8_1.jpg']+[(G+f'261206/out7/{c}_v7_{i}.png') if r['v7'] else (G+f'261205/out6/{c}_v6_{i}.png') for i in range(2,8)]
    d={"providers":[{"network":"instagram"},{"network":"facebook"}],"publicationDate":{"dateTime":r['dt'],"timezone":"Asia/Seoul"},"text":r['text'],"firstCommentText":r['fc'],"media":med,"mediaAltText":r['alt'],"autoPublish":True,"draft":False,"shortener":False,"hasNotReadNotes":False,"smartLinkData":{"ids":[]},"descendants":[],"facebookData":{"type":"POST"},"instagramData":{"type":"POST","showReelOnFeed":True,"isAiGenerated":False}}
    return r,json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    r,s=info(c); print('##',c,r['blog'],r['id'],r['uuid']); print(s)
