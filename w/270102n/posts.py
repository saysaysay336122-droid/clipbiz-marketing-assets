"""집안 교통 상황 세 편의 예약 글. 사용: python3 posts.py 커밋 [직접 녹음한 편 이름 ...] > posts.json (Metricool createScheduledPost의 date, info. blogId 7637847)
직접 녹음한 편은 합성 음성 문장과 AI 표시를 뺀다"""
import json, sys
RAW = f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{sys.argv[1]}/w/270102n/"
END = "\n\n웃자고 적은 이야기예요. 읽는 목소리는 합성 음성이에요."
P = dict(
 am=dict(ig="지금 화장실 앞에 누가 서 있나요?\n\n아침 7시 20분, 우리 집 길은 매일 같은 데서 막혀요. 그런데 특이 사항 없다고 나오는 길이 하나 있어요. 혼자 다니니까 막힐 일이 없었던 거예요.\n\n오늘도 여섯 시부터 움직인 사람에게 보내 주세요." + END + "\n\n#홍책사 #아침풍경 #우리집",
  fb="평일 아침 7시 20분, 댁에서는 어디가 제일 막히나요?\n\n우리 집은 화장실 앞이에요. 물소리도 안 나는데 사람이 안 나와요. 막내는 일어났다고 대답만 다섯 번 했고요.\n\n끝까지 들으면 새벽부터 제일 많이 다닌 한 대가 누구인지 나와요." + END,
  cm="댁에서는 아침에 누가 제일 많이 다니나요?", yt="평일 아침 7시 20분, 우리 집 교통 상황", ytd="화장실 앞은 두 명이 밀려 있고, 막내방에서는 이동이 확인되지 않아요. 주방 쪽은 특이 사항이 없다고 하는데 끝까지 보면 달라요.",
  tt="화장실 앞 두 명 밀림. 막내방은 이동이 확인되지 않아요.\n\n우리 집 아침 7시 20분이에요. 마지막에 나오는 한 대, 누군지 아시겠어요?" + END + "\n\n#홍책사 #우리집 #아침", th="우리 집 아침 7시 20분 교통 상황.\n화장실 앞 두 명 밀림, 안에서 물소리는 안 남. 막내는 일어났다고 다섯 번 대답했는데 아직 이불 속.\n댁에서는 어디가 제일 막혀요?",
  alt="집 평면도를 도로 지도처럼 그리고 아침 시간 식구들의 움직임을 교통 정보로 알려 주는 영상", at=dict(ig="2027-01-12T07:20", th="2027-01-12T07:20", tt="2027-01-12T07:20", yt="2027-01-19T20:00")),
 night=dict(ig="밤 11시 40분에 현관 불이 켜지는 집이 있어요.\n\n저녁은 먹었다고 해 놓고 밥솥을 열어요. 아이 방 앞에 한참 서 있다가 들어가고요. 아침에 물어보면 별일 없었다고 해요.\n\n오늘도 늦게 들어오는 사람에게 보내 주세요." + END + "\n\n#홍책사 #퇴근길 #우리집",
  fb="식구들이 다 잠든 뒤에 집에 들어와 본 적 있으세요?\n\n현관 불이 켜지면 신발부터 소리 안 나게 내려놓게 돼요. 밥은 먹었다고 했는데 밥솥 앞에 서 있고요.\n\n밤 11시 40분, 그 시간에 집 안을 다니는 한 대가 있어요." + END,
  cm="늦게 들어오면 제일 먼저 어느 방 문을 열어 보세요?", yt="밤 11시 40분, 우리 집에 들어온 한 대", ytd="모두 잠든 시간, 현관 불이 켜지고 한 대가 들어와요. 주방에 잠시 섰다가 아이 방 앞에서 한참을 서 있어요.",
  tt="저녁 먹었다면서 밥솥은 왜 열어요.\n\n밤 11시 40분, 우리 집에 한 대가 들어왔어요. 아이 방 앞에서 1분째 서 있네요." + END + "\n\n#홍책사 #퇴근 #우리집", th="늦게 들어온 날, 신발을 소리 안 나게 내려놓아 본 사람?\n저녁 먹었다고 해 놓고 밥솥 열어 본 사람도 손.",
  alt="불 꺼진 집 평면도 위로 늦게 들어온 한 사람의 움직임을 교통 정보로 알려 주는 영상", at=dict(ig="2027-01-02T22:10", th="2027-01-02T22:20", tt="2027-01-02T22:10", yt="2027-01-21T20:00")),
 seol=dict(ig="큰집 현관에 신발이 몇 켤레예요?\n\n설날 오전 10시, 화장실 앞은 여섯 명이 밀려 있고 소파는 전면 통제예요. 큰아버지가 주무시는데 텔레비전을 끄면 깨시거든요.\n\n새벽 다섯 시부터 쉬지 않고 다닌 분에게 오늘은 먼저 커피 한 잔 타 드리세요. 그분에게 이 영상도 보내 주시고요." + END + "\n\n#홍책사 #설날 #큰집",
  fb="설날 오전 10시, 지금 계신 집은 어디가 제일 막히나요?\n\n큰집은 화장실 앞에 여섯 명이에요. 세뱃돈은 아이한테 갔다가 바로 엄마한테 넘어가고요.\n\n끝까지 들으면 새벽 다섯 시부터 다닌 한 대가 누구인지 나와요." + END,
  cm="지금 그 집에서 제일 많이 움직이는 분은 누구예요?", yt="설날 오전 10시, 큰집 교통 상황", ytd="화장실 앞 여섯 명, 현관에는 신발 스물세 켤레, 소파는 전면 통제. 설날 큰집의 길이 어디서 막히는지 교통 정보로 알려 드려요.",
  tt="소파 구간 전면 통제. 큰아버지가 주무시는데 텔레비전을 끄면 깨세요.\n\n설날 큰집은 여기저기 다 막히는데 딱 한 군데만 특이 사항이 없대요." + END + "\n\n#홍책사 #설날 #큰집", th="설날 큰집 교통 상황.\n화장실 앞 여섯 명, 현관 신발 스물세 켤레, 소파는 전면 통제.\n지금 그 집은 어디가 막혀요?",
  alt="큰집 평면도를 도로 지도처럼 그리고 설날 아침 식구들의 움직임을 교통 정보로 알려 주는 영상", at=dict(ig="2027-02-07T10:00", th="2027-02-07T10:00", tt="2027-02-08T14:10", yt="2027-02-08T20:00")))
out = []
for k, p in P.items():
    ai = k not in sys.argv[2:]; n0 = len(out)
    v = dict(media=[RAW + f"traffic_{k}.mp4"], videoThumbnailUrl=RAW + f"traffic_{k}.jpg", mediaAltText=[p["alt"]]); q = lambda n, t, tx, **a: out.append(dict(key=f"{k}-{n}", date=t + ":00+09:00", info=dict(autoPublish=True, draft=False, text=tx, providers=[dict(network=n)], publicationDate=dict(dateTime=t + ":00", timezone="Asia/Seoul"), **a))); A = p["at"]
    q("instagram", A["ig"], p["ig"], firstCommentText=p["cm"], instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=ai), **v)
    q("facebook", A["ig"], p["fb"], firstCommentText=p["cm"], facebookData=dict(type="REEL", title=p["yt"]), **v)
    q("youtube", A["yt"], p["ytd"] + END + "\n\n#홍책사 #우리집 #가족", firstCommentText=p["cm"], youtubeData=dict(title=p["yt"], type="short", privacy="public", category="COMEDY", madeForKids=False, isAiGeneratedContent=ai, tags=["홍책사", "우리집", "가족", "공감", "집안일"] + (["설날", "명절", "큰집"] if k == "seol" else ["엄마", "아침"] if k == "am" else ["아빠", "퇴근"])), **v)
    q("tiktok", A["tt"], p["tt"], tiktokData=dict(privacyOption="PUBLIC_TO_EVERYONE", isAigc=ai, disableComment=False, disableDuet=False, disableStitch=False, autoAddMusic=False), **v)
    q("threads", A["th"], p["th"], threadsData=dict(isAiGenerated=False))
    for o in out[n0:]: o["info"]["text"] = o["info"]["text"] if ai else o["info"]["text"].replace(" 읽는 목소리는 합성 음성이에요.", "")
if __name__ == "__main__": print(json.dumps(out, ensure_ascii=False, indent=1))
