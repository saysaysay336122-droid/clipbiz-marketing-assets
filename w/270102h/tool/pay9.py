import json,sys
SHA=sys.argv[1] if len(sys.argv)>1 else 'SHA'; R=f'https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{SHA}/w/270102h/p/'
X=json.load(open('X.json')); pay=json.load(open('/home/claude/wk8/pay.json')); ids=json.load(open('/home/claude/wk8/ids.json')); out=[]
for k,c,s,o in pay:
    if c=='th': continue
    i,u,_=ids[k][c]; o=dict(o); o['media']=[R+k+('s' if c=='yt' else 'f')+'.mp4']
    if 'videoThumbnailUrl' in o: o['videoThumbnailUrl']=R+k+'.jpg'
    out.append([f'{k} {c}',i,u,o])
def keep(x,m,cov=None,date=None):
    n=[p['network'] for p in x['providers']]; o=dict(text=x['text'],publicationDate=x['publicationDate'] if not date else dict(dateTime=date,timezone='Asia/Seoul'),media=[m] if m else x['media'])
    a=[z for z in x.get('mediaAltText') or [] if z]
    if a: o['mediaAltText']=a
    if x.get('firstCommentText'): o['firstCommentText']=x['firstCommentText']
    if x.get('videoThumbnailUrl') or cov: o['videoThumbnailUrl']=cov or x['videoThumbnailUrl']
    o['providers']=[dict(network=q) for q in n]
    for q,f in (('facebook','facebookData'),('instagram','instagramData'),('youtube','youtubeData'),('tiktok','tiktokData'),('threads','threadsData')):
        if q not in n: continue
        d=dict(x.get(f) or {}); [d.pop(z,None) for z in ('autoPublish','isPaidPartnership','replyControl','shareAsInstagramStory')]
        for z in list(d):
            if d[z] in (False,None,'') and z!='madeForKids': d.pop(z)
        if f=='threadsData': d.pop('type',None)
        if d.get('privacyOption')=='PUBLIC_TO_EVERYONE': d.pop('privacyOption')
        if f=='instagramData': d.pop('showReelOnFeed',None)
        o[f]=d
    if x.get('descendants'): o['descendants']=[dict(text=q['text'],media=[],providers=[dict(network='threads')],threadsData={}) for q in x['descendants']]
    return o
T={'T16':'T16_money0108','T24':'T24_week0111','T32':'T32_money0115','T41':'T41_week0118','T45':'T45_money0122','T50':'T50_week0125','T54':'T54_money0129','T58':'T58_week0201','T61':'T61_money0205','T69':'T69_week0208','T73':'T73_money0212','T78':'T78_week0215','T82':'T82_money0219','T86':'T86_week0222','T90':'T90_money0226','T96':'T96_week0301'}
U='''T16 8323871045639225944 8899899643317341827
T24 3834692288055559867 -1317536797558357361
T32 9213591624846952825 -5273767040176471760
T41 -6794566766086304690 -8993168972178373458
T45 226022364124171106 1795372718968949493
T50 3466382076979922818 -7041079102316526207
T54 261045425166828571 -9135525799502853817
T58 6190773457530274594 -6652800200897117377
T61 7384816999100729206 -3256947199058229673 447521782348859148
T69 6500960105835742298 -7792021087563463849
T73 4722958541896958506 483444011844978614
T78 5667630029970492563
T82 8208971689574091521 -8938009882289550828
T86 -8022540803905401906
T90 8735445706547872165 -5338132524943653293
T96 8258408422247711785
D06 7516473455223130347 2073528276249627333 4396007886863943234 260471396689462584
D07 880379804487664956 3130070046561027696 -5158276570634369674 4927379883480794330
D14 7693104449716306269 -4521661192759129098 2999053641666743893 -2178148640466055831'''
for l in U.split('\n'):
    k,*us=l.split()
    for u in us:
        x=X[u]; n=[p['network'] for p in x['providers']]; out.append([f"{k} {'+'.join(q[:2] for q in n)}",str(x['id']),u,keep(x,R+k+'.mp4',R+k+'.jpg' if k[0]=='D' and x.get('videoThumbnailUrl') else None)])
out.append(['T98 날짜','498882829','6404210439939049525',keep(X['6404210439939049525'],None,date='2027-03-03T17:17:00')])
out.append(['인연 날짜','498882843','8604584908671176697',keep(X['8604584908671176697'],None,date='2027-03-02T17:17:00')])
out.sort(key=lambda r:r[3]['publicationDate']['dateTime'])
json.dump(out,open('pay9.json','w'),ensure_ascii=False); print(len(out))
if 'show' in sys.argv:
    a,b=int(sys.argv[3]),int(sys.argv[4])
    for n,(k,i,u,o) in enumerate(out[a:b],a): print(f'#{n} {k} | {i} | {u}\n{json.dumps(o,ensure_ascii=False,separators=(",",":"))}')
