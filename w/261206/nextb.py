import json,sys,os
o=json.load(open('upd8.json',encoding='utf-8'))
done={l.split()[0] for l in open('done8.txt')} if os.path.exists('done8.txt') else set()
order=sorted(o.values(),key=lambda x:(x['date'],x['time']))
n=int(sys.argv[1]) if len(sys.argv)>1 else 10
k=0
for x in order:
    if x['code'] in done: continue
    info={"providers":[{"network":"threads"}],"publicationDate":{"dateTime":f"{x['date']}T{x['time']}:00","timezone":"Asia/Seoul"},"text":x['text'],"media":[],"autoPublish":True,"draft":False,"threadsData":{},"mediaAltText":[],"firstCommentText":"","shortener":False,"smartLinkData":{"ids":[]},"descendants":[{"text":x['reply'],"media":[],"providers":[{"network":"threads"}],"threadsData":{}}]}
    print(f"## {x['code']} blog={x['blog']} id={x['id']} uuid={x['uuid']}")
    print(json.dumps(info,ensure_ascii=False))
    k+=1
    if k>=n: break
print('remaining',len(o)-len(done))
