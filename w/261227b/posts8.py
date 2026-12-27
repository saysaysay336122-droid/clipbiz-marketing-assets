# 인스타 1월 첫 주 직언 3편 글(2026-12-27)
import glob, json, sys
sys.path[:0] = ["../261219b", "../261213", "../../tools"]
from posts3 import BAD, WORDS
B = "/tmp/claude-tool-results/9d3ef998-f3ab-573b-b8f4-849127c4674f/"
G = []
for f in ['toolu_01VesxGjRB6A51ouuL1gYvEH-1e396531.txt', 'toolu_01CLvH2t1D7rdQBA1JSB7kqs-dcc0f7d3.txt', 'toolu_01R4z1MGiCw4NJNWGYDkVPvE-194904a8.txt']: G += json.load(open(B + f))['data']
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261227b/jik/pub/"
Z = "1월생과 입춘 전 2월생은 앞 해 띠로 봐요."
X = {
 "D01_ox": (477669826, "소띠분들, 남들 다 옮길 때 혼자 그 자리 지켰죠?", "2027년은 양의 해, 소띠와 마주 보는 자리예요. 사주에서는 이 만남을 자리를 바꾸는 움직임으로 많이 풀어요.", "내가 하는 일을 종이 한 장에 다 적어 봐요", "그 자리 지킨 소띠한테 보내 주세요.", "#소띠", "올해로 그 자리 몇 년째예요? 숫자만 적어 주세요.", "홍책사가 61, 73, 85, 97년생 소띠에게 2027년 한 수를 전하는 영상"),
 "D02_tiger": (477669879, "호랑이띠분들, 잘된 건 다 같이, 안된 건 내 탓이었죠?", "2027년은 양의 해예요. 호랑이띠와 부딪히는 글자가 아니라서, 숨은 일을 꺼내 보이기 좋은 해로 풀어요.", "이번 주에 한 일 세 줄을 윗사람한테 먼저 보내요", "말없이 다 해낸 호랑이띠한테 보내 주세요.", "#호랑이띠", "이번 주에 내가 한 일, 한 줄만 자랑해 주세요.", "홍책사가 62, 74, 86, 98년생 호랑이띠에게 2027년 한 수를 전하는 영상"),
 "D03_goat": (477669915, "양띠분들, 거절 문자 썼다가 지웠죠?", "2027년은 양띠 본인의 해예요. 남 일정보다 내 일정을 먼저 놓는 해로 풀어요.", "이번 주 약속 하나는 다음에 보자고 보내요", "거절 못 하는 양띠한테 보내 주세요.", "#양띠", "보내려다 지운 거절 문자, 여기 한 줄 연습해 보세요.", "홍책사가 67, 79, 91, 03년생 양띠에게 2027년 한 수를 전하는 영상"),
}
R, bk = {}, []
for k, (i, hook, body, hs, send, tag, fc, alt) in X.items():
    o = next(g for g in G if g["id"] == i); bk.append(o); d = o["publicationDate"]["dateTime"]
    t = "\n\n".join((hook, body, f"홍책사 한 수: {hs}.", send, "내 생일로 보는 2027 흐름은 hongchaksa.kr/2027", Z, "영상 속 인물과 홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.", f"{tag} #2027운세 #홍책사"))
    R[k] = dict(id=str(i), uuid=o["uuid"], info={"autoPublish": True, "draft": False, "text": t, "firstCommentText": fc, "media": [RAW + k + ".mp4"], "mediaAltText": [alt], "videoThumbnailUrl": RAW + k + "_cover.jpg", "publicationDate": {"dateTime": d, "timezone": "Asia/Seoul"}, "providers": [{"network": "instagram"}], "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}})
    s = t + fc + alt; print("##", k, d, i, o["uuid"], o["text"].split("\n")[0], len(t), BAD.findall(s), [w for w in WORDS if w in s]); print(json.dumps(R[k]["info"], ensure_ascii=False))
json.dump(R, open("posts8.json", "w"), ensure_ascii=False, indent=1); json.dump(bk, open("restore_ig3.json", "w"), ensure_ascii=False, indent=1)
