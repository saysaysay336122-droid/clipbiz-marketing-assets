# 1월 10일과 31일이 일요일이라는 안내를 넣는 클립비즈 예약 글 5건(2026-12-27)
import json, sys
sys.path[:0] = ["../261219b", "../261213", "../../tools"]
from posts3 import BAD, WORDS
C = json.load(open("/tmp/cb_sched.json")); C = C if isinstance(C, list) else C["data"]; M = {g["id"]: g for g in C}
S10 = "2027년 1월 10일은 일요일이라, 금요일인 1월 8일까지 내 두는 편이 안전합니다."
ED = {
 456055370: [("text", "1월 10일이 먼저입니다. 넘겨도", "1월 10일이 먼저입니다. 내년 1월 10일은 일요일이라 금요일인 8일까지 내 두는 편이 안전합니다. 넘겨도")],
 485486567: [("text", "연계고용 감면 서류 마감은 1월 10일입니다.\n", "연계고용 감면 서류 마감은 1월 10일입니다.\n" + S10 + "\n")],
 477440295: [("text", "연계고용 감면 서류 마감은 1월 10일입니다.\n", "연계고용 감면 서류 마감은 1월 10일입니다.\n" + S10 + "\n")],
 485487657: [("desc", "나눠 낼 수 있습니다.\n", "나눠 낼 수 있습니다.\n2027년 1월 31일은 일요일이라 금요일인 29일까지 내 두는 편이 안전합니다.\n")],
 456056879: [("text", "1월 31일까지 신고합니다.\n", "1월 31일까지 신고합니다. 올해 그날은 일요일이라 금요일인 29일까지 끝내 두는 편이 안전합니다.\n")],
}
K = "autoPublish descendants draft firstCommentText hasNotReadNotes media mediaAltText providers publicationDate shortener smartLinkData text videoThumbnailUrl videoCoverMilliseconds facebookData instagramData threadsData youtubeData".split()
bk, out = [], {}
for i, es in ED.items():
    g = json.loads(json.dumps(M[i])); bk.append(M[i])
    for w, a, b in es:
        t = g if w == "text" else g["descendants"][0]; assert t["text"].count(a) == 1, (i, t["text"][:80]); t["text"] = t["text"].replace(a, b)
    s = g["text"] + "".join(x["text"] for x in g.get("descendants") or [])
    inf = {k: g[k] for k in K if g.get(k) not in (None, [], {}, "")}; inf["providers"] = [{"network": p["network"]} for p in g["providers"]]
    if inf.get("descendants"): inf["descendants"] = [{k: v for k, v in x.items() if k in K and v not in (None, [], "")} for x in inf["descendants"]]
    out[i] = inf; print("\n##", i, g["uuid"], len(g["text"]), BAD.findall(s), [w for w in WORDS if w in s]); print(json.dumps(inf, ensure_ascii=False))
json.dump(bk, open("restore_cb5.json", "w"), ensure_ascii=False, indent=1); json.dump(out, open("cb5.json", "w"), ensure_ascii=False, indent=1)
