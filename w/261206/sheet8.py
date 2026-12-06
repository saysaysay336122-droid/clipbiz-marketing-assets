import json
d=json.load(open('upd8.json'))
new={l.split()[0]:l.split()[1] for l in open('done8.txt') if l.strip()}
def body_tag(t):
    b,tag=t.rsplit("\n#",1); return b,"#"+tag
# rows
r4=["AC01","AC02","HC01","IC01","AC03","HC09","MC01","HC05","HC03","AC04","HC04","AC05","HC07","IC02","AC06","HC02","HC06","MC02","HC10","HC08"]
r5=["HN01","MN01","AN01","HN02","AN02","HN03","HN04","HN05","AN03","HN06","AN04","HN07","IN01","AN05","HN08","HN09","HN10","AN06","IN02","MN02"]
r6=["H01","H06","H04","H11","H13","H14","H03","H18","H07","H02","H05","H21","H20","H19","C01","C06","C03","C07","C05","C10"]
r7=["R08","R21","R05","R25","R07","R10","R03","R19","R22","R06","R01","R23","R18","R04","R14","R20","R12","R15","R26","R09","R28","R30","R02","K01","K06","K10","K03","K04","K12","K08","K02","K11"]
assert len(r6)==20 and len(r7)==32
allc=r4+r5+r6+r7
assert sorted(allc)==sorted(d), set(d)-set(allc)
ig={"HC03":"22:10"}; yt={"HC05":", 유튜브 12-20 16:07","HC03":", 유튜브 12-13 16:07","HN05":", 유튜브 12-27 16:07","HN10":", 유튜브 01-03 16:07"}
def cmulti(c):
    v=d[c]; dt=v['date']
    if c[0]=='H':
        return f"{dt} 인스타와 페북 {ig.get(c,'21:40')}, 스레드 {v['time']}{yt.get(c,'')}"
    return f"{dt} 인스타와 페북 10:07, 스레드 08:47, 유튜브 {dt[5:]} 16:10"
def q(c):
    v=d[c]; b,tag=body_tag(v['text'])
    return f"스레드 {v['date']} {v['time']}, Metricool {new[c]}(앞 {v['id']}), 태그 {tag}, 본문 {len(b)}자. 줄인 설명은 답글 첫 줄"
out={}
out['C222:C241']=[[cmulti(c)] for c in r4]
out['C295:C314']=[[cmulti(c)] for c in r5]
out['Q222:Q241']=[[q(c)] for c in r4]
out['Q295:Q314']=[[q(c)] for c in r5]
single=[]
for c in r6+r7:
    v=d[c]; b,tag=body_tag(v['text'])
    single.append([f"{v['date']} {v['time']}", b, None, tag, None, None, None, f"Metricool {new[c]} uuid {v['uuid']} (12-06 개편, 앞 id {v['id']})"])
out['C333:C384']=[[s[0]] for s in single]
out['H333:H384']=[[s[1]] for s in single]
out['J333:J384']=[[s[3]] for s in single]
out['N333:N384']=[[s[7]] for s in single]
out['Q333:Q384']=[[q(c)] for c in r6+r7]
json.dump(out,open('sheet8.json','w'),ensure_ascii=False)
for k,v in out.items(): print(k,len(v),v[0][0][:80])
