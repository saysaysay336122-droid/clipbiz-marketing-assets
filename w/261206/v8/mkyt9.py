import json,sys
src=open('mkyt.py').read().split('for c in sys.argv')[0]
exec(src)
ids={l.split()[0]:l.split()[1:] for l in open('yt8_done.txt') if l.strip()}
AC01={"providers":[{"network":"youtube"}],"publicationDate":{"dateTime":"2026-12-07T16:10:00","timezone":"Asia/Seoul"},
 "text":"직원 100명 이상인 회사라면, 1월에 나가는 부담금을 줄이는 법이 세 가지 있습니다.\n\n1월에 나가는 장애인고용부담금은 한 번에 내기(3% 공제), 거래처 바꾸기(연계고용 감면), 중증장애인 고용 2배 계산으로 줄일 수 있습니다.\n감면 한도는 부담금의 90%와 거래액의 50% 가운데 작은 금액입니다.\n\nhttps://ansimclip.kr/?utm_source=youtube&utm_medium=social&utm_campaign=w2612&utm_content=ac01\n채널 이름을 누르면 바로 가는 링크가 있습니다.\n계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다.\n문의 070-8098-9342, clipbiz@clipbiz.kr, 카카오톡 채널 클립비즈\n\n#안심클립 #장애인고용부담금 #비용절감",
 "firstCommentText":"우리 회사 부담금, 한 번에 내시나요, 나눠 내시나요?\n1월 신고 전에 인사팀, 재무팀 동료에게 보내 두세요.",
 "autoPublish":True,"draft":False,"shortener":False,"hasNotReadNotes":False,"smartLinkData":{"ids":[]},"descendants":[],
 "youtubeData":{"title":"직원 100명 이상이면, 1월 부담금 줄이는 법 세 가지","type":"short","privacy":"public","tags":["안심클립","장애인고용부담금","비용절감","인사담당자","연계고용"],"category":"EDUCATION","madeForKids":False,"isAiGeneratedContent":False}}
def info9(c):
    if c=='AC01': d=dict(AC01)
    else:
        r,s=info(c); d=json.loads(s)
    d['media']=[f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261206/short9/{c}_v9_short.mp4"]
    if c=='MC01':
        t=d['text']
        for a,b in [('창고 속 계륵 같은 설비, 팔아서 송년회비로 바꿔 보세요.','창고 속 계륵 같은 설비, 12월에 팔면 이용료 0원입니다.'),
                    ('버리긴 아깝고 쓰긴 애매한 설비, 12월 31일 체결분까지 클립마켓 이용료는 0원입니다.','1년 넘게 안 돌린 설비라면 12월 31일 체결분까지가 이용료 없이 파는 기간입니다.')]:
            assert t.count(a)==1,a; t=t.replace(a,b)
        d['text']=t
        d['youtubeData']['title']='창고 속 계륵 설비, 12월에 팔면 이용료 0원'
        d['youtubeData']['tags']=['클립마켓','유휴설비','중고설비','연말결산','설비매각']
    return json.dumps(d,ensure_ascii=False,separators=(',',':'))
for c in sys.argv[1:]:
    i,u=ids[c]; print('##',c,i,u); print(info9(c))
