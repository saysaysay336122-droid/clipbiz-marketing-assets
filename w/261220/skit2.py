# 콩트 2 '추후 협의만 일곱 번 쓴 공고'(하이클립, 2027-01-20)
import json, subprocess
from lib import *  # noqa: F403
from film import film
SID = "K2_tbd"
v = {k: vlen(k)[1] for k in "s2_t1 s2_t2 s2_t3 s2_p1 s2_t4 s2_p2 s2_p3 s2_e1".split()}
A, B = 0.1, 0.1 + v["s2_t1"] + 0.15
C = B + v["s2_t2"] + 0.1
P = C + v["s2_t3"] + 0.45
Q = P + v["s2_p1"] + 0.2
R = Q + v["s2_t4"] + 0.5
X = R + v["s2_p2"] + 0.9
F0 = X + 0.35
Z = F0 + 7 * 0.5 + 0.5
T_END = round(Z + v["s2_p3"] + 0.75, 3)
E_LEN = round(v["s2_e1"] + 0.75, 2); TOTAL = round(T_END + E_LEN, 2)
V = [("s2_t1", A), ("s2_t2", B), ("s2_t3", C), ("s2_p1", P + 0.05), ("s2_t4", Q + 0.03), ("s2_p2", R + 0.03), ("s2_p3", Z + 0.05), ("s2_e1", T_END + 0.25)]
# 줄: 이름, '추후 협의'를 치기 시작하는 때, 걸리는 시간, 고친 내용
ROWS = [
    ("급여", -0.35, 1.5, "월급 금액과 지급일"), ("근무시간", B + 0.7, 0.5, "10시부터 17시"), ("근무지", B + 2.3, 0.5, "경사로, 엘리베이터 있음"),
    ("재택", B + 3.85, 0.5, "주 2일"), ("시작일", C + 0.2, 0.4, "3월 2일"), ("하는 일", C + 0.95, 0.4, "온라인 상품 등록"),
    ("회사 이름", C + 1.9, 0.9, "드디어 적음")]
RD = [dict(n=a, s=round(b, 3), d=c, x=x, r=round(F0 + i * 0.5, 3)) for i, (a, b, c, x) in enumerate(ROWS)]
CH = [dict(at=P, who="박 대리", text="팀장님, 저 다음 주 휴가 올렸습니다"), dict(at=Q, who="me", text="며칠이지?"), dict(at=R, who="박 대리", text="추후 협의입니다"),
      dict(at=X - 0.75, who="me", typ=1, end=X)]
HTML = """<!doctype html><html><head><meta charset=utf-8><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:#E9ECE7;font-family:'Noto Sans CJK KR',sans-serif;position:relative;overflow:hidden;color:#14202E}
.top{position:absolute;left:0;right:0;top:0;height:470px;background:#14202E;color:#F5F6F3}
.top h1{position:absolute;left:64px;top:170px;font-size:100px;letter-spacing:-4px;line-height:1.2;font-weight:900}
.top h1 em{font-style:normal;color:#FF9A6B}
.fic{position:absolute;left:68px;top:128px;font-size:22px;color:#93A1AE}
.form{position:absolute;left:44px;right:44px;top:430px;background:#fff;border-radius:34px;padding:14px 0;box-shadow:0 10px 40px rgba(20,32,46,.16)}
.r{display:flex;height:128px;align-items:center;margin:0 40px;border-bottom:2px solid #E6E9E4}.r:last-child{border:0}
.r span{width:232px;font-size:42px;color:#5B6875;font-weight:500}
.r div{flex:1;font-size:56px;font-weight:700;letter-spacing:-1.6px;white-space:nowrap}
.r.on div{color:#C64016}.r.ok div{color:#136B4A;font-size:52px}
.r i{display:inline-block;width:5px;height:60px;background:#C64016;vertical-align:-10px;margin-left:6px}
.btn{position:absolute;left:44px;right:44px;top:1394px;height:118px;border-radius:30px;background:#C9CFC6;color:#fff;font-size:46px;font-weight:700;display:flex;align-items:center;justify-content:center}
.dim{position:absolute;inset:0;background:rgba(12,18,26,.62)}
.pan{position:absolute;left:44px;right:44px;top:560px;height:760px;background:#DDE4EB;border-radius:40px;overflow:hidden}
.pan h3{height:104px;background:#F5F7F9;font-size:42px;padding:22px 44px;border-bottom:2px solid #CDD5DD}
.wr{position:absolute;left:0;right:0;top:104px;bottom:0;overflow:hidden}
.in{position:absolute;left:30px;right:30px;bottom:30px;display:flex;flex-direction:column}
.row{display:flex;margin-top:26px}.row.me{justify-content:flex-end}
.av{flex:0 0 100px;width:100px;height:100px;border-radius:38px;background:#7C9CBF;color:#fff;font-size:44px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-right:20px}
.nm{font-size:34px;color:#5A6672;margin:0 0 8px 6px}
.b{font-size:60px;line-height:1.32;padding:26px 36px;border-radius:40px;word-break:keep-all;letter-spacing:-1.2px;max-width:760px;background:#fff}
.o .b{border-top-left-radius:10px}.me .b{background:#CFE2FF;border-top-right-radius:10px}
.dots{display:flex;gap:14px;height:80px;align-items:center}.dots i{width:18px;height:18px;border-radius:50%;background:#5A6672}
</style></head><body><div class=top><div class=fic>등장인물은 가상 인물입니다</div><h1 id=h1></h1></div>
<div class=form id=f></div><div class=btn id=bt>공고 올리기</div><div id=ov></div>
<script>
const RD=__RD__,CH=__CH__,P=__P__,X=__X__,Z=__Z__,F0=__F0__;
const J=['','ㅊ','추','추ㅎ','추후','추후 ','추후 ㅎ','추후 혀','추후 협','추후 협ㅇ','추후 협의'];
const E=x=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
let last='';
function bub(m,t,first){const me=m.who==='me',a=E((t-m.at)/.16);let s=m.typ?'<div class=dots>'+[0,1,2].map(i=>`<i style="opacity:${i===Math.floor(t*5)%3?1:.3}"></i>`).join('')+'</div>':m.text;
 const st=`style="transform:scale(${(.86+.14*a).toFixed(3)});transform-origin:${me?'100% 100%':'0 100%'};opacity:${a.toFixed(2)}"`;
 return me?`<div class="row me"><div class=b ${st}>${s}</div></div>`:`<div class="row o"><div class=av>박</div><div><div class=nm>박 대리</div><div class=b ${st}>${s}</div></div></div>`}
function render(t){let h='',n=0,done=0;
 for(const r of RD){let c='r',x='';const p=(t-r.s)/r.d;
  if(t>=r.r){const q=Math.min(1,(t-r.r)/.3);x=r.x.slice(0,Math.ceil(r.x.length*q));c='r ok';if(q<1)x+='<i></i>';done++}
  else if(p>0){x=J[Math.min(J.length-1,Math.floor(p*(J.length-1)))];if(p<1||(r===RD[0]&&t<RD[1].s))x+='<i></i>';c='r'+(p<1?' on':'');if(p>=1)n++}
  h+=`<div class="${c}"><span>${r.n}</span><div>${x}</div></div>`}
 const t1=done?`팀장이 고친 공고<br><em>추후 협의 ${7-done}번</em>`:`팀장이 쓴 공고<br><em>추후 협의 ${Math.max(1,n)}번</em>`;
 let o='';
 const pan=(ms,a)=>`<div class=dim style="opacity:${a.toFixed(2)}"></div><div class=pan style="transform:translateY(${((1-a)*160).toFixed(0)}px);opacity:${a.toFixed(2)}"><h3>박 대리</h3><div class=wr><div class=in>${ms}</div></div></div>`;
 if(t>=P-.12&&t<X+.2){const a=t<X?E((t-P+.12)/.2):1-E((t-X)/.2);let m='';for(const c of CH)if(t>=c.at&&(c.end==null||t<c.end))m+=bub(c,t);o=pan(m,a)}
 if(t>=Z-.12){o=pan(bub({at:Z,who:'박 대리',text:'휴가는 사흘입니다'},t),E((t-Z+.12)/.2))}
 const bt=done>=7?'#C64016':'#B9C0B6';
 const s=h+t1+o+bt;if(s!==last){f.innerHTML=h;h1.innerHTML=t1;ov.innerHTML=o;document.getElementById('bt').style.background=bt;last=s}return s}
</script></body></html>"""
H_ = HTML
for k, x in dict(RD=json.dumps(RD, ensure_ascii=False), CH=json.dumps(CH, ensure_ascii=False), P=f"{P:.3f}", X=f"{X:.3f}", Z=f"{Z:.3f}", F0=f"{F0:.3f}").items():
    H_ = H_.replace(f"__{k}__", x)
body = TMP / f"{SID}_body.mp4"
n = film(H_, T_END, body, TMP / SID)
END = dict(title="하이클립", body="직무, 근무조건, 지원환경을 함께 적는 채용정보\n기업 공고 이용료 1월 31일까지 없음", url="hiclip.kr",
           small="문의 070-8098-9342\n카카오톡 채널 클립비즈")
ec = narr.endcard(dict(id=SID, brand="clip", end=END), E_LEN, TMP / f"{SID}_endc.mp4")
lst = TMP / f"{SID}_l.txt"; lst.write_text(f"file '{body}'\nfile '{ec}'\n"); vid = TMP / f"{SID}_v.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                "-r", "30", "-pix_fmt", "yuv420p", str(vid)], check=True)
ev = [(0.0, "whoosh", 0.5)]
for r in RD:
    for k in range(6):
        at = r["s"] + r["d"] * (k + 0.5) / 6
        if at > 0:
            ev.append((at, "click", 1.5))
    ev.append((max(0, r["s"] + r["d"]), "thunk", 0.35))
    ev += [(r["r"] + 0.05 * j, "click", 1.1) for j in range(5)] + [(r["r"] + 0.3, "pop", 0.35)]
ev += [(P - 0.1, "whoosh", 0.5), (P, "ding", 0.8), (Q, "pop", 0.7), (R, "bell", 0.5), (R, "pop", 0.7), (X, "whoosh", 0.4), (Z - 0.1, "whoosh", 0.4), (Z, "pop", 0.8),
       (T_END, "ding", 0.8), (T_END + 0.35, "logo", 0.5)]
wav = mix(SID, TOTAL, [(0, R - 0.45, "comedy", "F"), (X, T_END, "groove", "F"), (T_END, TOTAL, "office", "C")], V, ev, cuts=[(R - 0.45, X - 0.05)])
out = PUB / f"{SID}.mp4"; finish(vid, wav, out); remux(out, wav, 8.6); cover(out, P - 0.25)
print(SID, TOTAL, "shots", n, dict(B=round(B, 2), C=round(C, 2), P=round(P, 2), Q=round(Q, 2), R=round(R, 2), X=round(X, 2), Z=round(Z, 2), T=T_END))
