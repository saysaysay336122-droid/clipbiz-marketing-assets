import json,sys,collections,re
from data import *; from cap import *
SHA=sys.argv[1] if len(sys.argv)>1 else 'SHA'; R=f'https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{SHA}/w/270102g/p/'
mn=lambda t:int(t[:2])*60+int(t[3:5]); hm=lambda m:f'{m//60:02d}:{m%60:02d}'
old=collections.defaultdict(list)
for l in open('old.txt'):
    a=l.split()
    for i,c in enumerate(('ig','yt','tt','th')):
        if a[1+2*i]!='-': old[c].append((a[1+2*i],a[2+2*i],a[0]))
ou={u for v in old.values() for _,u,_ in v}
dr={'-5763247029753394650','-8046177804085539408','-2044711922722781559','-7726546995009534043','-8584339246335049145','-4001278362372716350','-3511489329753142860','-2091413060332731280','-5866189074261323889','-6108348275424473416','8955190667558080189'}
occ=collections.defaultdict(list)
for u,x in json.load(open('/home/claude/wk6/now.json')).items():
    if x.get('draft') or u in ou or u in dr: continue
    d=x['publicationDate']['dateTime']
    for p in x['providers']: occ[p['network'],d[5:10]].append(mn(d[11:16]))
# 다른 작업이 넣은 교통 편
for n,d,t in (('instagram','01-19','21:40'),('facebook','01-19','21:40'),('instagram','02-07','10:00'),('facebook','02-07','10:00')): occ[n,d].append(mn(t))
IGT={'L':'21:10','P':'18:40','S':'12:10'}; IGX={'S04':'20:00','S07':'20:00','L12':'16:10'}
TTC={'L':['22:10','21:40','14:10','12:10'],'P':['14:10','22:10','12:10'],'S':['14:10','12:10','22:10']}; THC={'L':['20:10','22:10','16:50'],'P':['15:10','16:50','20:10','13:40'],'S':['15:10','16:50','20:10','13:40']}
def pick(n,d,c,g):
    for t in c:
        if all(abs(mn(t)-x)>=g for x in occ[n,d]): occ[n,d].append(mn(t)); return t
    raise SystemExit((n,d,[hm(x) for x in occ[n,d]]))
ttl=lambda k: ' '.join(L[k][1]) if k[0]=='L' else ' '.join(P[k][1]) if k[0]=='P' else SY[k]
ks=sorted(list(L)+list(P)+list(S),key=lambda k:(L|P|S)[k][0]); nxt={}
for g in 'LPS':
    q=[k for k in ks if k[0]==g]
    for a,b in zip(q,q[1:]): nxt[a]=b
import datetime
wd=lambda d:'월화수목금토일'[datetime.date(2027,int(d[:2]),int(d[3:])).weekday()]+'요일'
G=dict(L='홍책사는 가상인물, 재미와 자기 성찰을 위한 글이에요.',P='홍책사는 가상인물, 재미와 자기 성찰을 위한 글이에요.',S='홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.')
ZS={'S02','S03','S05','S07'}
def prom(k,c):
    g=k[0]; i=int(k[1:]); n=nxt.get(k); T=f"'{ttl(n)}'" if n else ''; j=('예요' if T and (ord(ttl(n)[-1])-0xac00)%28==0 else '이에요') if n and '가'<=ttl(n)[-1]<='힣' else '예요'
    if g=='L':
        if not n: return {'ig':'편지는 수요일과 일요일마다 한 통씩 와요. 팔로우해 두면 3월에도 이어서 받아 볼 수 있어요.','tt':'편지는 수요일, 일요일마다 써요. 팔로우해 두면 3월 편지도 받아 볼 수 있어요.','th':'수요일, 일요일마다 한 통씩 써요. 팔로우해 두면 다음 편지도 보여요.'}[c]
        w=wd(L[n][0])
        return {'ig':[f'다음 편지는 {w}에 와요. {T}{j}. 팔로우해 두면 이어서 받아 볼 수 있어요.',f'편지는 수요일과 일요일마다 한 통씩 써요. 다음은 {T}{j}. 받아 보실 분은 팔로우해 두세요.',f'{w}에는 {T} 차례예요. 팔로우해 두면 그 편지도 받아 볼 수 있어요.'][i%3],
          'tt':[f'수요일, 일요일마다 한 통씩 써요. 팔로우해 두면 {w} 편지도 와요.',f'다음 편지는 {w}이에요. 팔로우하고 기다려 주세요.'][i%2],
          'th':[f'{w}에 다음 편지를 써요. 팔로우해 두면 보여요.',f'수요일, 일요일마다 한 통씩. 팔로우해 두면 다음 편지도 보여요.'][i%2]}[c]
    if g=='P':
        if not n: return {'ig':'금요일마다 한 장씩 올려요. 팔로우해 두면 3월 첫 금요일에도 만나요.','tt':'금요일마다 한 장씩. 팔로우해 두면 다음 장도 와요.','th':'금요일마다 한 장씩. 팔로우해 두면 다음 장도 보여요.'}[c]
        return {'ig':[f'금요일마다 한 장씩 올려요. 다음 장은 {T}{j}. 팔로우해 두면 그때 또 만나요.',f'다음 금요일에는 {T}{"을" if j=="이에요" else "를"} 올려요. 팔로우해 두면 이어서 볼 수 있어요.'][i%2],'tt':f'금요일마다 한 장씩 올려요. 다음은 {T}. 팔로우해 두세요.','th':'금요일마다 한 장씩. 팔로우해 두면 다음 장도 보여요.'}[c]
    if not n: return {'ig':'화요일마다 하나씩 올려요. 팔로우해 두면 다음 화요일에도 받아 볼 수 있어요.','tt':'화요일마다 하나씩. 팔로우해 두면 다음 편도 와요.','th':'화요일마다 하나씩. 팔로우해 두면 다음 편도 보여요.'}[c]
    return {'ig':[f'화요일마다 하나씩 올려요. 다음 주는 {T}{j}. 팔로우해 두면 받아 볼 수 있어요.',f'다음 화요일에는 {T}{"을" if j=="이에요" else "를"} 올려요. 팔로우하고 기다려 주세요.'][i%2],'tt':f'화요일마다 하나씩 올려요. 다음 주는 {T}. 팔로우해 두세요.','th':'화요일마다 하나씩. 팔로우해 두면 다음 편도 보여요.'}[c]
def split(t,m=470):
    out=[''];
    for p in t.split('\n\n'):
        if len(out[-1])+len(p)+2>m and out[-1]: out.append('')
        out[-1]=(out[-1]+'\n\n'+p).strip()
    return out
out=[]
for k in ks:
    g=k[0]; d=(L|P|S)[k][0]
    if g=='S': intro,ans=A[k]; fc=Q[k]; tag,tth=ST[k]; ig0=intro+'\n\n'+ans; tt0=STT[k]+'\n\n'+ans; alt='동네 풍경 위에 흰 바탕 큰 글씨로 '+ttl(k)+'라고 적힌 영상'
    else:
        c=C[k]; fc=c['fc']; tag=c['tag']; tth=c['th']; ig0=c['ig']; tt0=c['tt']
        alt=('검은 화면에 흰 글씨로 쓴 편지. ' if g=='L' else '책 한 쪽에 적힌 아홉 줄 목록. ')+ttl(k)
    z=('\n'+Z if k in ZS else '')
    # 인스타, 페이스북
    t=IGX.get(k,IGT[g])
    for n in('instagram','facebook'):
        x=[hm(a) for a in occ[n,d] if abs(a-mn(t))<60]
        if x: print('가까움',k,n,d,t,x)
        occ[n,d].append(mn(t))
    out.append([k,'ig',dict(text=f'{ig0}\n\n{prom(k,"ig")}\n\n{G[g]}{z}\n\n{tag}',publicationDate=dict(dateTime=f'2027-{d}T{t}:00',timezone='Asia/Seoul'),media=[R+k+'f.mp4'],mediaAltText=[alt],firstCommentText=fc,videoThumbnailUrl=R+k+'.jpg',providers=[dict(network='instagram'),dict(network='facebook')],instagramData=dict(type='REEL'),facebookData=dict(type='REEL',title=ttl(k)))])
    # 유튜브
    if k in YT:
        y=YT[k]; t='19:40' if y=='03-05' else '18:40'; x=[hm(a) for a in occ['youtube',y] if abs(a-mn(t))<55]; occ['youtube',y].append(mn(t))
        if x or len(occ['youtube',y])>(3 if y<'01-18' else 2): print('유튜브',k,y,[hm(a) for a in occ['youtube',y]])
        if g=='S': yd=STT[k]+'\n\n'+ans+'\n\n구독해 두면 다음 편도 받아 볼 수 있어요.'; yf=ans+'\n\n'+fc
        else: yd=c['yt'][1]+('\n\n편지는 계속 이어서 써요. 구독해 두면 다음 편지도 받아 볼 수 있어요.' if g=='L' else '\n\n한 장씩 이어서 올려요. 구독해 두면 다음 장도 받아 볼 수 있어요.'); yf=fc
        out.append([k,'yt',dict(text=f'{yd}\n\n{G[g]}{z}\n\n{tag}',publicationDate=dict(dateTime=f'2027-{y}T{t}:00',timezone='Asia/Seoul'),media=[R+k+'s.mp4'],mediaAltText=[alt],firstCommentText=yf,videoThumbnailUrl=R+k+'.jpg',providers=[dict(network='youtube')],youtubeData=dict(title=ttl(k),type='short',privacy='public',tags=[a[1:] for a in tag.split()]+['홍책사'],category='ENTERTAINMENT',madeForKids=False,isAiGeneratedContent=False))])
    t=pick('tiktok',d,['16:10'] if k=='L12' else TTC[g],50)
    out.append([k,'tt',dict(text=f'{tt0}\n\n{prom(k,"tt")}\n\n{G[g]}{z}\n\n{tag} #홍책사',publicationDate=dict(dateTime=f'2027-{d}T{t}:00',timezone='Asia/Seoul'),media=[R+k+'f.mp4'],mediaAltText=[alt],providers=[dict(network='tiktok')],tiktokData=dict(title=ttl(k)[:90]))])
    # 스레드는 글만
    t=pick('threads',d,['16:50'] if k=='L12' else THC[g],50); desc=[]
    if g=='L': b=ttl(k)+'\n\n'+L[k][2]+'\n\n'+prom(k,'th')+'\n#'+tth
    if g=='P': b=ttl(k)+'\n\n'+'\n'.join(f'{i+1}. {x}' for i,x in enumerate(P[k][2]))+'\n\n'+P[k][3]+' '+fc+'\n\n'+prom(k,'th')+'\n#'+tth
    if g=='S':
        ps=split(ans); b=ttl(k)+'\n\n'+intro+'\n\n'+prom(k,'th')+'\n#'+tth; ps[-1]+='\n\n'+(Z if k in ZS else fc); desc=[dict(text=x,media=[],providers=[dict(network='threads')],threadsData={}) for x in ps]
    o=dict(text=b,publicationDate=dict(dateTime=f'2027-{d}T{t}:00',timezone='Asia/Seoul'),media=[],mediaAltText=[],providers=[dict(network='threads')],threadsData={})
    if desc: o['descendants']=desc
    out.append([k,'th',o])
bad=['·','・','‧','∙','•','→','←','…','—','–','✓','★','※','!','올해','내년','작년','결론부터','핵심은','단순','특히 주목','매우 중요','효과적','혁신','획기','최적','강력한','솔루션','시너지','인사이트','놓치지','지금 바로','총정리','반드시','무조건','대박','확실히','보장','클립비즈','안심클립','하이클립','클립마켓','보내 주세요','보내 보세요','절대']
for k,c,o in out:
    t=json.dumps(o,ensure_ascii=False).replace('clipbiz','')
    for b in bad:
        if b in t: print('금지',k,c,b)
    if c=='th':
        for x in [o['text']]+[q['text'] for q in o.get('descendants',[])]:
            if len(x)>495: print('스레드 길이',k,len(x))
    if c=='ig' and len(o['text'])>2150: print('인스타 길이',k,len(o['text']))
    if c=='yt' and len(o['youtubeData']['title'])>40: print('제목',k,len(o['youtubeData']['title']))
# 옛 예약에 짝짓기
it={c:iter(v) for c,v in old.items()}; res=[]
for k,c,o in out: s=next(it[c],None); res.append([k,c,s,o])
json.dump(res,open('pay.json','w'),ensure_ascii=False)
print(len(res),'고침',sum(1 for r in res if r[2]),'새로',[(r[0],r[1]) for r in res if not r[2]],'남은',{c:len(list(i)) for c,i in it.items()})
for k in ks: print(k,(L|P|S)[k][0],wd((L|P|S)[k][0])[0],{c:o['publicationDate']['dateTime'][5:16] for q,c,s,o in res if q==k})
if 'show' in sys.argv:
    for k,c,s,o in res: print('\n=====',k,c,o['publicationDate']['dateTime'][5:16]); print(o['text']); [print('  [이어]',q['text']) for q in o.get('descendants',[])]
