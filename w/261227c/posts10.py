# 인스타 직언 자리 세 편 글(2026-12-27)
import json, sys
sys.path[:0] = ["../261219b", "../261213", "../../tools"]
from posts3 import BAD, WORDS
G = json.load(open("/tmp/hcs_jan.json"))
RAW = "https://raw.githubusercontent.com/saysaysay336122-droid/clipbiz-marketing-assets/main/w/261227c/jikf/pub/"
X = {
 "F03_listener": ("2027-01-23", "친구 고민은 다 들어 주고, 내 고민은 삼켰죠?", "사주에서는 듣는 힘을 물로 봐요. 물은 담기만 하면 넘쳐서, 내 얘기 비울 자리도 있어야 해요.", "오늘은 먼저 나도 할 말 있다고 해 봐요", "내 얘기 다 들어 준 친구한테, 너는 어때? 하고 보내 주세요.", "내 생일로", "친구", "친구 얘기 들어 주다 새벽까지 간 적 있어요?", "홍책사가 잘 들어 주는 친구에게 한 수를 건네는 영상"),
 "F02_youngest": ("2027-01-27", "막내들, 아직도 심부름은 내 몫이죠?", "사주에서는 형제를 비견이라고 불러요. 어깨를 나란히 한다는 뜻이라, 막내도 똑같이 한 자리예요.", "이번 설엔 심부름 말고 메뉴를 정해 봐요", "우리 집 막내한테 보내 주세요. 물은 내가 뜬다고요.", "내 생일로", "막내", "우리 집 막내는 올해 몇 살이에요?", "홍책사가 집안의 막내에게 한 수를 건네는 영상"),
 "F01_dad": ("2027-01-30", "아빠들, 나는 됐다는 말 오늘도 했죠?", "사주에서는 아빠를 편재라고 불러요. 재물과 같은 글자라, 늘 지갑부터 여는 사람으로 풀어요.", "이번 주 하루는 지갑 말고 숟가락부터 들어요", "아빠한테 보내고, 이번엔 내가 산다고 하세요.", "아빠 생신으로", "아빠", "아빠가 제일 좋아하는 음식, 바로 떠올라요?", "홍책사가 아빠에게 한 수를 건네는 영상"),
}
R, bk = {}, []
for k, (d, hook, body, hs, send, who, tag, fc, alt) in X.items():
    o = [g for g in G if g["publicationDate"]["dateTime"] == d + "T20:00:00" and [p["network"] for p in g["providers"]] == ["instagram"]]; assert len(o) == 1, (k, len(o)); o = o[0]; bk.append(o)
    t = "\n\n".join((hook, body, f"홍책사 한 수: {hs}.", send, f"{who} 보는 2027 흐름은 hongchaksa.kr/2027", "영상 속 인물과 홍책사는 가상인물, 재미와 자기 성찰을 위한 풀이예요.", f"#{tag} #2027운세 #홍책사"))
    R[k] = dict(id=str(o["id"]), uuid=o["uuid"], info={"autoPublish": True, "draft": False, "text": t, "firstCommentText": fc, "media": [RAW + k + ".mp4"], "mediaAltText": [alt], "videoThumbnailUrl": RAW + k + "_cover.jpg", "publicationDate": {"dateTime": d + "T20:00:00", "timezone": "Asia/Seoul"}, "providers": [{"network": "instagram"}], "instagramData": {"type": "REEL", "showReelOnFeed": True, "isAiGenerated": True}})
    s = t + fc + alt; print(k, d, o["id"], o["uuid"], "|", o["text"].split("\n")[0], "|", len(t), BAD.findall(s), [w for w in WORDS if w in s])
json.dump(R, open("posts10.json", "w"), ensure_ascii=False, indent=1); json.dump(bk, open("restore_ig3b.json", "w"), ensure_ascii=False, indent=1)
