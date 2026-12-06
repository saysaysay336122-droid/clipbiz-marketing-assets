import json,sys
sys.path.insert(0,'.')
from th9 import P
out=[]
for code,b,d,t,tag,txt,rep in P:
    blog='7637847' if b=='hcs' else '7638337'
    dt=f"{d}T{t}:00"
    info={"providers":[{"network":"threads"}],"publicationDate":{"dateTime":dt,"timezone":"Asia/Seoul"},
          "text":txt+"\n"+tag,"media":[],"autoPublish":True,"draft":False,"threadsData":{},
          "mediaAltText":[],"firstCommentText":"","shortener":False,"smartLinkData":{"ids":[]},
          "descendants":[{"text":rep,"media":[],"providers":[{"network":"threads"}],"threadsData":{}}]}
    out.append({"cid":code,"blog":blog,"date":dt+"+09:00","info":json.dumps(info,ensure_ascii=False)})
json.dump(out,open('creates9.json','w'),ensure_ascii=False,indent=0)
print(len(out))
