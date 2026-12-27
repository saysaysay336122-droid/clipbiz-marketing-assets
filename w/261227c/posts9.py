# 인스타 직언 1월 나머지 여섯 띠 글(2026-12-27)
import json, sys
sys.path[:0] = ["../261219b", "../261213", "../../tools"]
from posts3 import BAD, WORDS
G = json.load(open("/tmp/hcs_jan.json"))
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261227c/jik/pub/"
Z = "1월생과 입춘 전 2월생은 앞 해 띠로 봐요."
X = {
 "D04_horse": ("2027-01-11", "말띠분들, 제일 먼저 뛰고 제일 늦게 쉬었죠?", "2027년은 양의 해예요. 말과 양은 사주에서 짝으로 묶는 띠라, 혼자 뛰던 일을 나눠 드는 해로 풀어요.", "이번 주 일 하나는 같이 하자고 말해요", "늘 먼저 뛰는 말띠한테 보내 주세요.", "말띠", "같이 하자고 말하고 싶은 일, 하나만 적어 볼까요?", "66, 78, 90, 02년생"),
 "D05_monkey": ("2027-01-13", "원숭이띠분들, 밖에서 분위기 다 살리고 집에 오면 말이 없죠?", "2027년은 양의 해예요. 양은 흙, 원숭이는 쇠로 보고 흙이 쇠를 받쳐 준다고 해요. 애쓰지 않아도 자리가 생기는 해로 풀어요.", "다음 모임에선 안 웃기고 그냥 앉아만 있어 봐요", "늘 웃겨 주는 원숭이띠한테 보내 주세요.", "원숭이띠", "우리 모임 분위기 담당은 무슨 띠예요?", "68, 80, 92, 04년생"),
 "D06_dragon": ("2027-01-18", "용띠분들, 큰소리도 내가 치고 뒷수습도 내가 했죠?", "2027년은 양의 해예요. 용과 양은 둘 다 흙이라, 내 힘이 남 일로 새기 쉬운 해로 풀어요.", "이번 주엔 일 하나를 통째로 넘겨 봐요", "우리 집 수습 담당 용띠한테 보내 주세요.", "용띠", "통째로 넘기고 싶은 일, 집안일이에요 회사 일이에요?", "64, 76, 88, 00년생"),
 "D07_rooster": ("2027-01-20", "닭띠분들, 남들이 놓친 거 내가 다 챙겼죠?", "2027년은 양의 해예요. 양은 흙, 닭은 쇠로 보고 흙이 많으면 쇠가 묻힌다고 해요. 그래서 덜어 낸 만큼 가벼워지는 해로 풀어요.", "이번 주엔 하나쯤 못 본 척 넘어가요", "눈에 다 보이는 닭띠한테 보내 주세요.", "닭띠", "알면서도 못 본 척 넘어간 일, 최근에 있었어요?", "69, 81, 93, 05년생"),
 "D08_snake": ("2027-01-25", "뱀띠분들, 말은 안 했는데 다 알고 있었죠?", "2027년은 양의 해예요. 뱀과 말과 양은 사주에서 같은 방향으로 묶는 띠라, 조용히 지켜본 게 힘이 되는 해로 풀어요.", "이번 주엔 하나만, 알고 있었다고 말해요", "알고도 넘어가 준 뱀띠한테 보내 주세요.", "뱀띠", "알고도 모르는 척해 준 일, 몇 개나 돼요?", "65, 77, 89, 01년생"),
 "D09_dog": ("2027-01-28", "개띠분들, 한번 내 편이면 끝까지 챙겼죠?", "2027년은 양의 해예요. 개와 양은 서로 걸리는 자리라, 바른말이 날카롭게 들리기 쉬운 해로 풀어요.", "이번 주엔 먼저 걸지 말고 연락 한 번 기다려 봐요", "의리로 버틴 개띠한테 보내 주세요.", "개띠", "늘 먼저 연락하는 쪽이에요, 기다리는 쪽이에요?", "58, 70, 82, 94년생"),
}
R, bk = {}, []
for k, (d, hook, body, hs, send, tag, fc, yr) in X.items():
    o = [g for g in G if g["publicationDate"]["dateTime"] == d + "T20:00:00" and [p["network"] for p in g["providers"]] == ["instagram"]]; assert len(o) == 1, (k, len(o)); o = o[0]; bk.append(o)
    alt = f"홍책사가 {yr} {tag}에게 2027년 한 수를 전하는 영상"
    t = "\n\n".join((hook, body, f"홍책사 한 수: {hs}.", send, "내 생일로 보는 2027 흐름은 hongchaksa.kr/2027", Z, "영상 속 인물과 홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.", f"#{tag} #2027운세 #홍책사"))
    R[k] = dict(id=str(o["id"]), uuid=o["uuid"], info={"autoPublish": True, "draft": False, "text": t, "firstCommentText": fc, "media": [RAW + k + ".mp4"], "mediaAltText": [alt], "videoThumbnailUrl": RAW + k + "_cover.jpg", "publicationDate": {"dateTime": d + "T20:00:00", "timezone": "Asia/Seoul"}, "providers": [{"network": "instagram"}], "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}})
    s = t + fc + alt; print(k, d, o["id"], o["uuid"], "|", o["text"].split("\n")[0], "|", len(t), BAD.findall(s), [w for w in WORDS if w in s])
json.dump(R, open("posts9.json", "w"), ensure_ascii=False, indent=1); json.dump(bk, open("restore_ig6.json", "w"), ensure_ascii=False, indent=1)
