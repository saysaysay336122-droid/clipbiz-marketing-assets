# 인스타 직언 6편 글(2026-12-24). 결과: posts_jik.json
import json, sys
sys.path[:0] = ["../261219b", "../261213", "../../tools"]
from posts3 import BAD, WORDS
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261224c/jik/pub/"
Z = "1월생과 입춘 전 2월생은 앞 해 띠로 봐요."
X = {
 "C01_first": ("2027-01-14", "집안일 생기면, 전화가 나한테 먼저 오죠?", "사주에는 책임을 뜻하는 글자가 따로 있어요. 관성이라고 하고, 직장이나 맡은 자리도 이 글자로 봐요.", "이번 설 장보기는 동생한테 먼저 시켜요", "우리 집 첫째한테 보내 주세요. 장은 내가 본다고요.", "", "#첫째", "우리 집은 첫째, 둘째, 막내 중에 누가 제일 바빠요?", "홍책사가 집안의 첫째에게 한 수를 건네는 영상."),
 "C02_rat": ("2027-01-16", "쥐띠분들, 작년에 괜찮다는 말, 몇 번 했어요?", "2026년은 말의 해, 쥐띠와 마주 보는 자리였어요. 입춘인 2월 4일부터는 양의 해로 넘어가요.", "이번 주엔 딱 한 사람한테만 힘들었다고 말해요", "작년에 고생한 쥐띠한테 보내 주세요.", Z, "#쥐띠", "작년에 제일 많이 한 말은 뭐였어요?", "홍책사가 72, 84, 96년생 쥐띠에게 한 수를 건네는 영상."),
 "C03_host": ("2027-01-19", "모임 날짜, 이번에도 내가 잡았죠?", "사주에서는 사람을 먹이고 챙기는 힘을 식신이라고 불러요. 모임이 오래가는 데는 이 힘이 들어가요.", "다음 모임은 날짜 정하는 사람만 바꿔 봐요", "우리 모임 총무한테 보내 주세요. 이번 밥값은 빼 준다고요.", "", "#모임총무", "우리 모임 총무는 몇 년째 하고 있어요?", "홍책사가 모임 총무에게 한 수를 건네는 영상."),
 "C04_rabbit": ("2027-01-22", "토끼띠분들, 분위기 깨질까 봐 또 참았죠?", "2027년은 양의 해예요. 토끼와 양은 사주에서 같은 편으로 묶는 띠예요.", "싫은 건 그 자리에서 한 문장만 말해요", "참는 게 버릇된 토끼띠한테 보내 주세요.", Z, "#토끼띠", "참았다가 집에 와서 후회한 적 있어요?", "홍책사가 63, 75, 87, 99년생 토끼띠에게 한 수를 건네는 영상."),
 "C05_mom": ("2027-01-24", "오늘도 식구들 입맛부터 물어봤죠?", "사주에서는 엄마를 인성이라고 불러요. 나를 낳고 키워 준 글자라는 뜻이에요.", "이번 주 하루는 내가 먹고 싶은 걸 먼저 말해요", "엄마한테 보내고, 뭐 드시고 싶은지 물어보세요.", "", "#엄마", "엄마가 제일 좋아하는 음식은 뭐예요?", "홍책사가 식구들 밥을 챙기는 엄마에게 한 수를 건네는 영상."),
 "C06_pig": ("2027-01-26", "돼지띠분들, 빌려준 돈보다 더 서운한 거 있죠?", "고맙다는 말 한마디요. 2027년은 양의 해이고, 돼지와 양은 사주에서 같은 편으로 묶는 띠예요.", "올해는 고맙다고 말한 사람부터 챙겨요", "늘 퍼 주는 돼지띠한테 보내 주세요.", Z, "#돼지띠", "고맙다는 말, 최근에 누구한테 들었어요?", "홍책사가 59, 71, 83, 95년생 돼지띠에게 한 수를 건네는 영상."),
}
A = {p["publicationDate"]["dateTime"]: p for p in json.load(open("/home/claude/up/after.json")) if [q["network"] for q in p["providers"]] == ["instagram"] and (p.get("instagramData") or {}).get("type") == "REEL"}
R, B, n = {}, [], 0
for k, (d, hook, body, hansu, send, z, tag, fc, alt) in X.items():
    who = "엄마 생신으로" if k == "C05_mom" else "내 생일로"
    t = "\n\n".join(q for q in (hook, body, f"홍책사 한 수: {hansu}.", send, f"{who} 보는 2027 흐름은 hongchaksa.kr/2027", z, "영상 속 인물과 홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.", f"{tag} #2027운세 #홍책사") if q)
    o = A[d + "T20:00:00"]; B.append({q: v for q, v in o.items() if not q.startswith("creator")})
    R[k] = dict(id=str(o["id"]), uuid=o["uuid"], old=o["text"].split("\n")[0], info={"autoPublish": True, "draft": False, "text": t, "firstCommentText": fc, "media": [RAW + k + ".mp4"], "mediaAltText": [alt], "videoThumbnailUrl": RAW + k + "_cover.jpg",
        "publicationDate": {"dateTime": d + "T20:00:00", "timezone": "Asia/Seoul"}, "providers": [{"network": "instagram"}], "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}})
    s = t + fc + alt; b = BAD.findall(s) + [w for w in WORDS if w in s]; n += len(b); print(k, d, o["id"], R[k]["old"], len(t), b)
json.dump(R, open("posts_jik.json", "w"), ensure_ascii=False, indent=1); json.dump(B, open("backup_jik6.json", "w"), ensure_ascii=False, indent=1); print("걸림", n)
