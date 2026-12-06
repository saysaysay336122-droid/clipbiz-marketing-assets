import json,sys
R={r['c']:r for r in json.load(open('yt8_rows.json'))}
first={"AC04":"복사용지 거래처만 바꿨을 뿐인데 부담금이 줄어든다면, 연계고용 감면 이야기입니다.",
"MC02":"안 돌리는 설비도 돈은 계속 나갑니다. 적자 회사라면 사람보다 창고부터 열어 보세요.",
"MN01":"비싸게 산 설비라 못 판다는 생각, 그 생각이 손해입니다.",
"AN05":"우리가 낸 부담금, 다른 회사 장려금으로 갑니다. 벌금도 세금도 아닌 이 돈이 어디로 가는지 따라가 봤습니다.",
"MN02":"같은 기계인데 누구는 제값을 받고 누구는 깎입니다. 사는 쪽이 모르면 깎습니다."}
title={"MC02":"안 돌리는 설비도 돈은 계속 나갑니다","AN05":"우리가 낸 부담금, 다른 회사 장려금으로 갑니다"}
def info(c):
    r=R[c]; i=dict(r['info'])
    t=i['text'].split('\n')
    if c in first: t[0]=first[c]
    t='\n'.join(t).replace("세 살 버릇 여든 간다는 말처럼, 한 번 복사한 자격 요건은 몇 년이 지나도 그대로 남습니다.","한 번 복사한 자격 요건은 몇 년이 지나도 그대로 남습니다. 직무에 꼭 필요한 것만 남겨도 지원자가 달라집니다.")
    y=dict(i['youtubeData'])
    if c in title: y['title']=title[c]
    d={"providers":[{"network":"youtube"}],"publicationDate":i['publicationDate'],"text":t,"firstCommentText":i.get('firstCommentText',''),
       "media":[f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261206/short8/{c}_v8_short.mp4"],
       "autoPublish":True,"draft":False,"shortener":False,"hasNotReadNotes":False,"smartLinkData":{"ids":[]},"descendants":[],"youtubeData":y}
    return r,json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    r,s=info(c); print('##',c,r['blog'],r['id'],r['uuid']); print(s)
