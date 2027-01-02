"""예약에 넣을 글 꾸러미를 찍는다. Metricool createScheduledPost의 date와 info에 그대로 넣는다. blogId 7638337
사용: python3 post.py 270112                 표 편(11:20, 스레드 11:50)
      python3 post.py n270103a [커밋] [틱톡]   목소리 편. 번호 끝 글자가 나가는 때다: a 아침 07:40, b 낮 11:20, c 저녁 19:40(인스타, 페이스북, 스레드). 유튜브는 a 17:20, b 19:00, c 20:30
      python3 post.py m001 커밋 틱톡 270104     돈 소식('내 돈에 생긴 일' 계정. blogId 9550957에 넣는다. 클립비즈 7638337에 넣지 않는다. 틱톡 계정이 생기기 전에는 '틱톡'을 빼고 찍는다). 18:40, 유튜브 18:50. 매일 만드는 편은 번호가 m270110 꼴이라 날짜를 따로 적지 않는다
      python3 post.py r001 커밋 틱톡 270104     예비 편. 적은 날의 저녁 19:45(유튜브 20:40)에 건다. 저녁 새 편이 예약되면 updateScheduledPost로 하루씩 민다
커밋 번호를 붙이면 그 번호 주소로 적는다. '틱톡'을 붙이면 틱톡 꾸러미도 찍는다(클립비즈 틱톡이 Metricool에 연결된 뒤에만).
합성 음성이라 인스타, 유튜브, 틱톡의 AI 표시를 켠다. 페이스북도 켜서 보내되(2027-01-02 밤 Metricool이 페이스북 AI 표시를 받기 시작함) 저장됐는지 다시 읽어 본다. 꺼져 있으면 그날 20:43 작업이 화면에서 켠다."""
import json, sys, pathlib, re
AT = dict(a=("07:40", "17:20"), b=("11:20", "19:00"), c=("19:40", "20:30"), r=("19:45", "20:40"), m=("18:40", "18:50"))
def packs(e, ref="main", tiktok=False, day=""):
    RAW = f"https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/{ref}/lunch/pub/"; i = e["id"]; spare = i[0] == "r" or (i[0] == "m" and len(i) == 4); voice = i[0] in "rnm"; n = day if spare else re.sub(r"[^0-9]", "", i); d = f"20{n[:2]}-{n[2:4]}-{n[4:]}"; A, Y = AT[i[0] if i[0] in "rm" else i[-1]] if voice else ("11:20", ""); B = A if voice else "11:50"
    b = lambda t, w, tx, **k: (f"{d}T{t}:00+09:00", dict(autoPublish=True, draft=False, text=tx, providers=[dict(network=w)], publicationDate=dict(dateTime=f"{d}T{t}:00", timezone="Asia/Seoul"), **k))
    v = dict(media=[RAW + i + ".mp4"], videoThumbnailUrl=RAW + i + ".jpg", mediaAltText=[e["alt"]]); o = [b(A, "instagram", e["ig"], instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=voice), **v), b(A, "facebook", e["fb"], facebookData=dict(type="REEL", title=e["fbtitle"], isAiGenerated=voice), firstCommentText=e.get("fbc") or e.get("fbq", ""), **v), b(B, "threads", e["threads"], threadsData=dict(isAiGenerated=False))]
    if voice: o.append(b(Y, "youtube", e["yt"]["text"], firstCommentText=e["yt"]["q"], youtubeData=dict(title=e["yt"]["title"], type="short", privacy="public", category="EDUCATION", madeForKids=False, isAiGeneratedContent=True, tags=e["yt"]["tags"]), **v))
    if voice and tiktok: o.append(b(A, "tiktok", e.get("tt") or e["threads"] + "\n\n읽는 목소리는 합성 음성입니다.", tiktokData=dict(title=e.get("ttitle") or e["fbtitle"], privacyOption="PUBLIC_TO_EVERYONE", isAigc=True, disableComment=False, disableDuet=False, disableStitch=False, autoAddMusic=False), **v))
    return o
if __name__ == "__main__":
    sp = [x for x in sys.argv[1:] if re.fullmatch(r"[rm]\d{3}", x)]; day = [x for x in sys.argv[1:] if re.fullmatch(r"\d{6}", x)] if sp else [""]; ids = sp or [x for x in sys.argv[1:] if re.fullmatch(r"n\d{6}[abc]|m\d{6}|\d{6}", x)]; rest = [x for x in sys.argv[1:] if x not in ids + day]
    if sp and not day: sys.exit("예비 편은 날짜(YYMMDD)를 함께 적는다")
    ref = ([x for x in rest if x != "틱톡"] or ["main"])[0]
    for i in ids:
        for d, x in packs(json.loads((pathlib.Path(__file__).parent / "data" / f"{i}.json").read_text()), ref, "틱톡" in rest, day[0] if day else ""): print(d); print(json.dumps(x, ensure_ascii=False))
