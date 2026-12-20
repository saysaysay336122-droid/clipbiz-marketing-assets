# 새 콩트 세 편 예약 글(2026-12-21, 옛 콩트 자리 교체)
import json, re
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261220/pub/"
U = "?utm_source=metricool&utm_medium=social&utm_campaign=w2701&utm_content="
P = [
 dict(id="K1_missing", at="2027-01-15T18:10:00", title="매년 1월 1억 2천이 사라지는 회사",
  text=f"""대표는 전기세인 줄 알았고, 재무팀장은 인사팀이 아는 줄 알았고, 인사팀장은 재무팀이 아는 줄 알았습니다. 두 팀장은 6년째 옆자리입니다.

사라진 돈은 장애인고용부담금이었습니다. 외부에 맡기던 인쇄, 청소, 사무용품 같은 일을 장애인 표준사업장에 1년 이상 도급계약으로 맡기면 연계고용 감면을 신청할 수 있습니다. 우리 회사도 되는지는 계산부터 해 보면 됩니다.

예상 감면액 계산 https://ansimclip.kr/{U}K01

계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다. 지어낸 이야기이고 영상 속 인물은 모두 가상인물입니다.

#장애인고용부담금 #인사팀 #안심클립""",
  first="어쩌다 담당자가 된 동료에게 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="어두운 사무실에서 대표와 두 팀장이 사라진 1억 2천만 원을 서로 모른다고 인터뷰하고, 신입사원이 답을 찾은 뒤 담당자가 되어 서류 더미에 앉아 있는 다큐 형식 영상.",
  tags=["장애인고용부담금", "인사팀", "직장인공감", "연계고용", "안심클립", "클립비즈"]),
 dict(id="K2_interview", at="2027-01-20T18:10:00", title="채용 공고가 압박 면접을 봤다",
  text=f"""급여는 회사 내규에 따름. 내규는 읽어 보셨습니까? 이번에는 공고를 쓴 인사팀장이 면접 의자에 앉았습니다.

공고를 읽는 사람이 먼저 찾는 것은 하는 일, 근무시간, 출근하는 곳, 지원환경입니다. 하이클립은 공고마다 직무, 근무조건, 지원환경을 함께 적는 채용정보 서비스입니다. 기업 공고 이용료는 2027년 1월 31일까지 받지 않습니다.

https://hiclip.kr/{U}K02

지어낸 이야기이고 영상 속 인물은 모두 가상인물입니다.

#채용공고 #인사담당자 #하이클립""",
  first="우리 회사 공고는 이 면접을 통과할까요? 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="면접관 세 명이 채용 공고를 쓴 인사팀장에게 급여와 근무시간을 왜 비워 두었는지 묻고, 인사팀장이 굳은 얼굴로 대답하는 영상.",
  tags=["채용공고", "인사담당자", "면접", "직장인공감", "하이클립", "클립비즈"]),
 dict(id="K3_resign", at="2027-01-27T18:10:00", title="퇴사한다고 했더니 팀장이 울었다",
  text=f"""박 대리 없으면 못 산다던 팀장님, 우는 이유는 따로 있었습니다.

올해 장애인고용부담금 신고 마감인 1월 31일은 일요일입니다. 결재까지 생각하면 1월 29일 금요일 전에 예상 금액을 맞춰 두는 편이 안전합니다. 담당자가 바뀌어도 자료가 남아 있으면 다음 사람이 이어서 볼 수 있습니다.

우리 회사 예상 부담금 https://ansimclip.kr/{U}K03

계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다. 지어낸 이야기이고 영상 속 인물은 모두 가상인물입니다.

#장애인고용부담금 #퇴사 #안심클립""",
  first="인수인계 중인 동료에게 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="퇴사 봉투를 안고 울던 팀장이 부담금 신고 자료가 다 정리돼 있다는 말을 듣자 바로 눈물을 거두는 사무실 드라마 영상.",
  tags=["장애인고용부담금", "퇴사", "직장인공감", "인수인계", "안심클립", "클립비즈"]),
]
out = {}
for p in P:
    out[p["id"]] = dict(autoPublish=True, draft=False, text=p["text"], firstCommentText=p["first"], media=[RAW + p["id"] + ".mp4"],
        videoThumbnailUrl=RAW + p["id"] + "_cover.jpg", shortener=False, hasNotReadNotes=False, descendants=[], mediaAltText=[p["alt"]],
        publicationDate=dict(dateTime=p["at"], timezone="Asia/Seoul"), providers=[{"network": n} for n in ("youtube", "instagram", "facebook")],
        youtubeData=dict(title=p["title"], type="short", privacy="public", category="COMEDY", tags=p["tags"], madeForKids=False, isAiGeneratedContent=True),
        instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=True), facebookData=dict(type="REEL", title=p["title"]))
s = json.dumps(out, ensure_ascii=False) + open("skit_v2.py").read()
bad = re.findall(r"[·・‧∙•…—–→←↑↓※★☆✓✔!]|[\U0001F300-\U0001FAFF]", s.replace("!=", ""))
ban = [w for w in "결론부터 핵심은 단순히 특히 혁신 획기 최적 강력한 솔루션 시너지 인사이트 완벽 총정리 놓치지 지금 바로 취업지원 취업추천 취업상담 보장 HD현대".split() if w in s]
print("기호", bad, "표현", ban, [len(p["title"]) for p in P])
json.dump(out, open("posts5.json", "w"), ensure_ascii=False, indent=1)
for k, i in out.items():
    print(json.dumps(i, ensure_ascii=False)); print()
