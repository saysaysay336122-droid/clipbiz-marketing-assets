import json,sys,re,datetime
sys.path.insert(0,'.'); sys.path.insert(0,'../261205')
from th8 import NEW,BASIS7,REDATE
from th6 import P as P6
from th7 import P as P7
LEGAL="계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다."
posts={}  # code -> dict(blog,date,reply,id,uuid,ver)
# 4판
for x in json.load(open('../261205/v4_v6_updates.json',encoding='utf-8')):
    if x['kind']!='th': continue
    i=json.loads(x['info']); posts[x['cid']]=dict(ver=4,blog=x['blog'],date=i['publicationDate']['dateTime'][:10],reply=i['descendants'][0]['text'],uuid=x['uuid'])
for l in open('../261205/th_v6_newids.txt'):
    p=l.split()
    if p[0]=='v4' and p[1].endswith('th'): posts[p[1][:-2]]['id']=p[2]
# 5판
U5={l.split()[0]:l.split()[2] for l in open('uuid5.txt')}
D5={"HN01":"12-22","MN01":"12-22","AN01":"12-23","HN02":"12-23","AN02":"12-24","HN03":"12-24","HN04":"12-25","HN05":"12-27","AN03":"12-28","HN06":"12-28","AN04":"12-29","HN07":"12-30","IN01":"12-30","AN05":"12-31","HN08":"12-31","HN09":"01-01","HN10":"01-03","AN06":"01-04","IN02":"01-05","MN02":"01-06"}
f5=json.load(open('../261205/th_v6_final.json',encoding='utf-8'))
ids5={l.split()[0]:l.split()[1] for l in open('../261205/th_v6_newids.txt') if l.split()[0] in D5}
ids5['AN01']='456038216'
for c,md in D5.items():
    y='2027' if md.startswith('01') else '2026'
    posts[c]=dict(ver=5,blog='7637847' if c[0]=='H' else '7638337',date=f"{y}-{md}",reply=f5[c]['reply'],id=ids5[c],uuid=U5[c])
# 6판, 7판
for ver,P,fn in ((6,P6,'ids6.txt'),(7,P7,'ids7.txt')):
    ids={l.split()[0]:(l.split()[1],l.split()[2]) for l in open(fn)}
    for c,b,d,t,r,x in P:
        rr=r.format(d=d[5:7]+d[8:10]) if '{d}' in r else r
        posts[c]=dict(ver=ver,blog='7637847' if b=='hcs' else '7638337',date=d,reply=rr,id=ids[c][0],uuid=ids[c][1])
# 6판 AN01 같은 예외 없음. 7판 K10, K12 답글 교체
for c in ("K10","K12"):
    url=re.search(r'https://\S+',posts[c]['reply']).group(0)
    lead={"K10":"거래처별, 달별 예상 감면액은 안심클립에서 계산해 볼 수 있습니다.","K12":"감면 서류와 예상 감면액은 안심클립에서 함께 볼 수 있습니다."}[c]
    posts[c]['reply']=f"{lead} {url}\n근거: {BASIS7[c]}\n{LEGAL}"
for c,nd in REDATE.items():
    od=posts[c]['date']; posts[c]['olddate']=od; posts[c]['date']=nd
    posts[c]['reply']=posts[c]['reply'].replace('ref=th'+od[5:7]+od[8:10],'ref=th'+nd[5:7]+nd[8:10])
SPECIAL={"H01","HN01","H02","R01","R02"}
def ntime(c,p):
    if p['blog']=='7638337': return "08:47"
    d=datetime.date.fromisoformat(p['date'])
    if c in SPECIAL or d.weekday() in (1,3): return "12:30"
    return "21:10"
out={}
for c,(tag,text,tip) in NEW.items():
    p=posts[c]; body=f"{text}\n#{tag}"
    reply=(tip+"\n"+p['reply']) if tip else p['reply']
    out[c]=dict(p,code=c,time=ntime(c,p),text=body,reply=reply,len=len(text))
json.dump(out,open('upd8.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
bad_sym=re.compile('[·・‧∙•…—–※!←-⇿✀-➿\U0001F300-\U0001FAFF★☆✓✔]')
bad=['결론부터','핵심은','최적','혁신','솔루션','시너지','인사이트','보장','확정','최초','실화','지금 바로','놓치지 마세요','총정리','단순히','반드시','무조건','확실히','효과적','강력한','획기적','완벽','취업지원','취업추천','취업상담','안전결제','대금 보관','검수 완료','AI']
viol=0
for c,o in out.items():
    s=o['text']+o['reply']; e=bad_sym.findall(s)+[w for w in bad if w in s]
    lim=110 if o['blog']=='7637847' else 125
    if o['len']>lim: e.append(f"len{o['len']}")
    if o['blog']=='7637847' and '습니다' in o['text']: e.append('tone')
    if o['blog']=='7638337' and re.search(r'(해요|예요|어요)[.?]',o['text']): e.append('tonecb')
    if not o['text'].split('\n#')[0].rstrip().endswith('?'): e.append('noq')
    if e: viol+=1; print(c,e)
print('n',len(out),'viol',viol,'missing id',[c for c,o in out.items() if not o.get('id')],'no uuid',[c for c,o in out.items() if not o.get('uuid')])
from collections import Counter
print(Counter(o['time'] for o in out.values() if o['blog']=='7637847'))
import statistics
print('hcs len med',statistics.median(o['len'] for o in out.values() if o['blog']=='7637847'),'cb',statistics.median(o['len'] for o in out.values() if o['blog']=='7638337'))
