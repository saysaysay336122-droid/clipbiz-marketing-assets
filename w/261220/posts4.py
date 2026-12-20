# 콩트 세 편 예약 글(2026-12-20)
import json, re
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261220/pub/"
U = "?utm_source=metricool&utm_medium=social&utm_campaign=w2701&utm_content="
P = [
 dict(id="K1_allhands", at="2027-01-15T18:10:00", ai=False, title="전사 단톡방에 숫자를 잘못 보낸 팀장", cat="COMEDY",
  text=f"""팀장이 전사 단톡방에 1억 2천을 잘못 보냈습니다. 그 숫자가 무엇인지는 신입이 먼저 알고 있었습니다.

장애인고용부담금 이야기입니다. 원래 맡기던 인쇄, 청소, 사무용품 같은 일을 장애인 표준사업장에 1년 이상 도급계약으로 맡기면 연계고용 감면을 신청할 수 있습니다. 우리 회사도 되는지는 계산부터 해 보면 됩니다.

예상 감면액 계산 https://ansimclip.kr/{U}K01

계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다. 등장인물은 모두 가상인물입니다.

#장애인고용부담금 #인사팀 #안심클립""",
  first="우리 팀장님께는 말고, 옆자리 동료에게만 조용히 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="전사 단톡방에 잘못 보낸 메시지를 두고 팀장, 대표, 신입이 주고받는 메신저 대화 영상.",
  tags=["장애인고용부담금", "인사팀", "직장인공감", "연계고용", "안심클립", "클립비즈"]),
 dict(id="K2_tbd", at="2027-01-20T18:10:00", ai=False, title="추후 협의만 일곱 번 쓴 채용 공고", cat="COMEDY",
  text=f"""급여도, 근무시간도, 회사 이름까지 추후 협의. 팀장이 쓴 공고에 박 대리가 휴가 신청으로 답했습니다.

공고를 읽는 사람이 먼저 보는 것은 하는 일, 근무시간, 출근하는 곳, 지원환경입니다. 하이클립은 공고마다 직무, 근무조건, 지원환경을 함께 적는 채용정보 서비스입니다. 기업 공고 이용료는 2027년 1월 31일까지 받지 않습니다.

https://hiclip.kr/{U}K02

등장인물은 모두 가상인물입니다.

#채용공고 #인사담당자 #하이클립""",
  first="우리 회사 공고에는 추후 협의가 몇 번 나오나요? 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="채용 공고의 모든 칸에 추후 협의를 적던 팀장이 박 대리의 메시지를 받고 내용을 고치는 화면 영상.",
  tags=["채용공고", "인사담당자", "직장인공감", "근무조건", "하이클립", "클립비즈"]),
 dict(id="K3_birthday", v="_v2", at="2027-01-27T18:10:00", ai=True, title="생일 케이크를 결재판 위에 올린 이유", cat="COMEDY",
  text=f"""생일이 하필 장애인고용부담금 신고 마감 날인 팀장이 있습니다. 작년에도 재작년에도 서류와 함께 초를 불었는데, 올해는 책상이 비어 있었습니다.

올해는 1월 31일이 일요일입니다. 결재까지 생각하면 1월 29일 금요일 전에 예상 금액을 맞춰 두는 편이 안전합니다.

우리 회사 예상 부담금 https://ansimclip.kr/{U}K03

계산 결과는 예상 참고액이고, 최종 인정은 한국장애인고용공단이 합니다. 영상 속 인물은 모두 가상인물입니다.

#장애인고용부담금 #부담금신고 #안심클립""",
  first="1월이 생일인 인사팀 동료에게 보내 주세요. 문의 070-8098-9342, 카카오톡 채널 클립비즈",
  alt="어두운 사무실에서 결재판 위 케이크를 보던 팀장이, 불이 켜진 뒤 축하하는 동료들 사이에서 빈 책상을 더듬는 영상.",
  tags=["장애인고용부담금", "부담금신고", "직장인공감", "인사팀", "안심클립", "클립비즈"]),
]
out = {}
for p in P:
    out[p["id"]] = ["7638337", dict(autoPublish=True, draft=False, text=p["text"], firstCommentText=p["first"], media=[RAW + p["id"] + p.get("v", "") + ".mp4"],
        videoThumbnailUrl=RAW + p["id"] + p.get("v", "") + "_cover.jpg", shortener=False, hasNotReadNotes=False, descendants=[], mediaAltText=[p["alt"]],
        publicationDate=dict(dateTime=p["at"], timezone="Asia/Seoul"), providers=[{"network": n} for n in ("youtube", "instagram", "facebook")],
        youtubeData=dict(title=p["title"], type="short", privacy="public", category=p["cat"], tags=p["tags"], madeForKids=False, isAiGeneratedContent=p["ai"]),
        instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=p["ai"]), facebookData=dict(type="REEL", title=p["title"]))]
s = json.dumps(out, ensure_ascii=False)
bad = re.findall(r"[·・‧∙•…—–→←↑↓※★☆✓✔!]|[\U0001F300-\U0001FAFF]", s)
ban = [w for w in "결론부터 핵심은 단순히 특히 혁신 획기 최적 강력한 솔루션 시너지 인사이트 완벽 총정리 놓치지 지금 바로 취업지원 취업추천 취업상담 보장 HD현대".split() if w in s]
print("기호", bad, "표현", ban, [len(p["title"]) for p in P])
json.dump(out, open("posts4.json", "w"), ensure_ascii=False, indent=1)
for k, (b, i) in out.items():
    json.dump(i, open(f"tmp/{k}.info.json", "w"), ensure_ascii=False)
