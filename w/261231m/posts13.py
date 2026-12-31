# 저승사자 두 편 예약 글. 사용: python3 posts13.py
import json, re
B = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261231m/pub/"
END = "내 생일로 보는 2027 흐름은 hongchaksa.kr/2027 에서 무료로 먼저 봐요."; GO = "영상 속 인물은 모두 가상인물이에요. 재미로 만든 이야기예요."
P = []
def add(date, nets, f, text, first, title, tags, alt, draft=False):
    i = dict(autoPublish=True, draft=draft, providers=[{"network": n} for n in nets], publicationDate=dict(dateTime=f"2027-{date}:00", timezone="Asia/Seoul"), text=text, firstCommentText=first, media=[B + f + "_v2.mp4"], videoThumbnailUrl=B + f + "_cover2.jpg", mediaAltText=[alt])
    if "facebook" in nets: i["facebookData"] = dict(type="REEL", title=title, isAiGenerated=True)
    if "instagram" in nets: i["instagramData"] = dict(autoPublish=True, type="REEL", showReelOnFeed=True, isAiGenerated=True)
    if "youtube" in nets: i["youtubeData"] = dict(title=title, type="short", privacy="public", tags=tags, category="COMEDY", madeForKids=False, isAiGeneratedContent=True)
    P.append((f"2027-{date}:00+09:00", i))
def ep(d, f, r, text, q, title, tags, ht, alt, hm="12:10"):
    t = f"{text}\n\n{END}\n\n{GO}\n{ht}"
    add(f"{d}T{hm}", ["facebook", "instagram"], f, t, f"{q} 내 생일로 보기 hongchaksa.kr/2027?ref={r}f", title, tags, alt)
    add(f"{d}T18:20", ["youtube"], f, t, f"{q} 내 생일로 보기 hongchaksa.kr/2027?ref={r}y", title, tags, alt)
ep("01-01", "reaper2027", "rp0101", "저승사자가 할머니를 데리러 왔는데, 해마다 혼자 돌아간대요.\n\n이유는 떡국 한 그릇이에요. 조선 선비 이덕무는 떡국을 '첨세병'이라고 불렀어요. 나이를 더하는 떡이라는 뜻이에요.\n\n해마다 떡국 끓여 주시는 분께 보내 주세요. 올해도 오래오래 같이 먹자고요.",
   "우리 집에서 떡국 제일 맛있게 끓이는 사람은 누구예요?", "저승사자를 이긴 할머니, 무기는 떡국 한 그릇", ["저승사자", "떡국", "할머니", "새해", "코미디", "숏드라마", "홍책사"], "#저승사자 #떡국 #할머니 #새해",
   "눈 오는 밤 저승사자가 아흔여섯 할머니를 데리러 왔다가 떡국을 얻어먹고, 할머니가 아흔일곱이 됐다고 하자 김치통을 안고 돌아가는 이야기.", hm="10:10")
ep("01-04", "meeting2027", "mt0104", "월요일 아침, 저승에서도 회의가 열려요. 안건은 삼십 년째 미결인 아흔일곱 살 김말순 할머니예요.\n\n부장님이 단단히 화가 났는데, 마지막에 딱 하나만 물어봐요. 뭘 물어봤는지는 끝까지 보면 나와요.\n\n오늘 첫 회의 있는 동료한테 보내 주세요. 할머니가 해 주신 밥 생각나는 분께도요.",
   "떡국, 팥죽, 수제비 가운데 뭐에 넘어가요?", "저승사자들의 월요 회의, 30년째 못 데려온 할머니", ["저승사자", "월요일", "회의", "직장인", "코미디", "숏드라마", "홍책사"], "#저승사자 #월요일 #직장인 #회의",
   "촛불 켜진 저승 회의실에서 부장 저승사자가 할머니를 못 데려온 이유를 따지다가, 할머니가 싸 준 김치를 다 같이 나눠 먹는 이야기.")
def thr(date, f, text, reply):
    ai = dict(isAiGenerated=True); i = dict(autoPublish=True, draft=False, providers=[{"network": "threads"}], publicationDate=dict(dateTime=f"2027-{date}:00", timezone="Asia/Seoul"), text=text, media=[B + f + "_v2.mp4"], threadsData=ai, descendants=[dict(text=reply, providers=[{"network": "threads"}], threadsData=ai)])
    P.append((f"2027-{date}:00+09:00", i))
thr("01-01T11:10", "reaper2027", "저승사자가 아흔여섯 할머니를 데리러 갔다가 떡국만 얻어먹고 돌아왔대요.\n명부랑 나이가 안 맞아서요.\n\n오늘 떡국 먹었어요?\n나이도 같이 먹었어요, 떡국만 먹었어요?\n\n#떡국",
    "조선 선비 이덕무는 떡국을 '첨세병', 나이를 더하는 떡이라고 불렀어요.\n내 생일로 보는 2027 흐름은 여기서 무료로 먼저 봐요.\nhttps://hongchaksa.kr/2027?ref=rp0101t\n영상 속 인물은 모두 가상인물이에요. 재미로 만든 이야기예요.")
thr("01-04T12:30", "meeting2027", "새해 첫 월요일이라 저승사자들도 회의를 열었대요.\n안건은 삼십 년째 못 데려온 할머니 한 분.\n갈 때마다 다들 밥을 얻어먹고 온대요.\n\n나라면 떡국, 팥죽, 수제비 중에 뭐에 넘어가요?\n\n#월요일",
    "내 생일로 보는 2027 흐름은 여기서 무료로 먼저 봐요.\nhttps://hongchaksa.kr/2027?ref=mt0104t\n영상 속 인물은 모두 가상인물이에요. 재미로 만든 이야기예요.")
if __name__ == "__main__":
    bad = re.compile("[\u00b7\u30fb\u2027\u2219\u2022\u2026\u2014\u2013\u203b\u2192\u2713\u2605!\U0001F000-\U0001FAFF]"); ng = "결론부터 핵심은 단순히 특히 효과적으로 혁신 획기 최적 강력 솔루션 시너지 인사이트 총정리 놓치지 보장 내년 최고 실화".split()
    for d, i in P:
        s = json.dumps(i, ensure_ascii=False); assert not bad.search(s), bad.findall(s); assert not [x for x in ng if x in s], [x for x in ng if x in s]; print(d, s)
