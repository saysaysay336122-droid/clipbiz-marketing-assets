import json,glob,collections,subprocess
P=[]; seen=set()
for f in glob.glob('/tmp/claude-tool-results/9d3ef998-f3ab-573b-b8f4-849127c4674f/*.txt'):
    try: d=json.load(open(f))
    except Exception: continue
    d=d.get('data') if isinstance(d,dict) else None
    if isinstance(d,list):
        for p in d:
            if isinstance(p,dict) and 'publicationDate' in p and p['id'] not in seen and p['creationDate']['dateTime']: seen.add(p['id']); P.append(p)
cur={}
for p in P: # 같은 uuid는 가장 큰 id만
    if p['uuid'] not in cur or p['id']>cur[p['uuid']]['id']: cur[p['uuid']]=p
P=sorted(cur.values(),key=lambda p:p['publicationDate']['dateTime'])
json.dump(P,open('/home/claude/up/after.json','w'),ensure_ascii=False)
W={**json.load(open('posts7.json')),**json.load(open('titles7.json'))}; bad=0
for k,v in W.items():
    p=cur[v['uuid']]; i=v['info']
    for q,a,b in (('글',p['text'],i['text']),('댓글',p['firstCommentText'],i['firstCommentText']),('시각',p['publicationDate']['dateTime'],i['publicationDate']['dateTime']),('제목',p['youtubeData']['title'],i['youtubeData']['title']),('페북 제목',p['facebookData']['title'],i['facebookData']['title']),('태그',p['youtubeData']['tags'],i['youtubeData']['tags']),('채널',sorted(x['network'] for x in p['providers']),['facebook','youtube'])):
        if a!=b: print('다름',k,q,a,b); bad+=1
    if p['draft'] or not p['autoPublish'] or not p.get('videoThumbnailUrl') or p['id']==int(v['id']): print('확인',k); bad+=1
print('대조',len(W),'다름',bad)
yt=collections.defaultdict(list)
for p in P:
    if p['draft']: continue
    d=p['publicationDate']['dateTime']; n=[x['network'] for x in p['providers']]
    if 'youtube' in n: yt[d[:10]].append((d[11:16],p['youtubeData']['title']))
import datetime as D
a=D.date(2026,12,25)
while a<=D.date(2027,3,3):
    y=yt.get(str(a),[])
    if len(y)!=1 or not('17:10'<=y[0][0]<='21:00'): print('유튜브',a,y)
    a+=D.timedelta(1)
print('유튜브 날짜',len(yt),min(yt),max(yt))
for p in P:
    n=[x['network'] for x in p['providers']]; t=(p.get('instagramData') or {}).get('type')
    if 'instagram' in n and t=='REEL' and p['publicationDate']['dateTime']>='2026-12-25': print(p['publicationDate']['dateTime'][5:16],p['id'],p['uuid'],'D' if p['draft'] else '',p['text'].split('\n')[0][:44])
