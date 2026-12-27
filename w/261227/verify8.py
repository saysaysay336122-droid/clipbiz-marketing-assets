# 예약 26건을 다시 받아 posts8.json과 맞춰 본다. 사용: python3 verify8.py 받은파일...
import json, sys, re
G=[]
for f in sys.argv[1:]: G+=json.load(open(f))['data']
P=json.load(open('posts8.json')); bad=0; new=[]
for p in P:
    i=p['info'] if isinstance(p['info'],dict) else json.loads(p['info'])
    nets={x['network'] for x in i['providers']}; dt=i['publicationDate']['dateTime']
    m=[g for g in G if g['publicationDate']['dateTime']==dt and {x['network'] for x in g['providers']}==nets and g['text']==i['text']]
    if len(m)!=1: bad+=1; print('개수',p['key'],len(m)); continue
    g=m[0]; t=lambda o:(o.get('youtubeData') or {}).get('title')
    chk=dict(draft=not g['draft'],auto=g['autoPublish'],title=t(g)==t(i),cmt=g.get('firstCommentText','')==i.get('firstCommentText',''),media=len(g.get('media',[]))==len(i.get('media',[])),cover=bool(g.get('videoThumbnailUrl'))==bool(i.get('videoThumbnailUrl')),uuid=p['op']=='create' or str(g['uuid'])==str(p['uuid']),desc=[d['text'] for d in g.get('descendants',[])]==[d['text'] for d in i.get('descendants',[])])
    b=[k for k,v in chk.items() if not v]; bad+=bool(b); print('OK ' if not b else 'BAD',p['key'],g['id'],b); new.append((p['key'],g['id'],(g.get('media') or [''])[0]))
json.dump(new,open('new_ids.json','w'),ensure_ascii=False,indent=0)
yt={}
for g in G:
    for x in g['providers']:
        yt.setdefault((g['publicationDate']['dateTime'],x['network']),[]).append(g['id'])
print('문제',bad,'같은 시각 같은 채널 겹침',[(k,v) for k,v in yt.items() if len(v)>1])
print('유튜브 창 밖',[k for k in yt if k[1]=='youtube' and not '17:10'<=k[0][11:16]<='21:00'])
