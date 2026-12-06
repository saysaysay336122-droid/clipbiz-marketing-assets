import json,sys
R={r['c']:r for r in json.load(open('igfb9_rows.json'))}
V9=set('MC02 MN02 IC01 AN05 HC01 HC09 HC05 HC03 HC04 HC07 HC02 HC06 HC10 HC08 HN01 HN02 HN03 HN04 HN05 HN06 HN07 HN08 HN09 HN10 AC01 AC03 AC04 AC05 IC02 MC01 MN01 AN01 AN02 AN04'.split())
G='https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/'
def info(c):
    r=R[c]
    med=[(G+f'261206/out9/{c}_v9_1.jpg') if c in V9 else (G+f'261206/out8/{c}_v8_1.jpg')]+[(G+f'261206/out7/{c}_v7_{i}.png') if r['v7'] else (G+f'261205/out6/{c}_v6_{i}.png') for i in range(2,8)]
    d={"providers":[{"network":"instagram"},{"network":"facebook"}],"publicationDate":{"dateTime":r['dt'],"timezone":"Asia/Seoul"},"text":r['text'],"firstCommentText":r['fc'],"media":med,"mediaAltText":r['alt'],"autoPublish":True,"draft":False,"shortener":False,"hasNotReadNotes":False,"smartLinkData":{"ids":[]},"descendants":[],"facebookData":{"type":"POST"},"instagramData":{"type":"POST","showReelOnFeed":True,"isAiGenerated":False}}
    return r,json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    r,s=info(c); print('##',c,r['blog'],r['id'],r['uuid']); print(s)
