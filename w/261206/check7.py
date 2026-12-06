import re,sys
sys.path.insert(0,'.')
from th7 import P
bad_sym=re.compile('[·・‧∙•…—–※!←-⇿✀-➿\U0001F300-\U0001FAFF★☆✓✔]')
bad=['결론부터','핵심은','최적','혁신','솔루션','시너지','인사이트','보장','확정','최초','실화','지금 바로','놓치지 마세요','총정리','단순히','반드시','무조건','확실히','효과적','강력한','획기적','완벽','취업지원','취업추천','취업상담','안전결제','대금 보관','검수 완료','AI']
n=0
for c,b,d,t,r,txt in P:
    rr=r.format(d=d[5:7]+d[8:10]) if '{d}' in r else r
    s=txt+rr; e=bad_sym.findall(s)+[w for w in bad if w in s]
    if b=='hcs' and ('습니다' in txt): e.append('말투')
    if b=='cb' and re.search(r'(해요|예요|어요)[.?]',txt): e.append('말투cb')
    n+=len(e); print(c,d,len(txt),e)
print('violations',n,len(P))
# 추가 점검: 날짜 중복, 쓰지 않는 말(개인 지침 4절), 질문 끝맺음
from collections import Counter
ban2=['결론부터 말씀드리면','특히 주목할 점은','종합적으로 보면','이러한 관점에서','중요한 시사점은','매우 중요합니다','효과적으로','새로운 차원','최적화된','한 단계 더','라고 볼 수 있습니다','좋은 질문입니다','완벽 가이드','단순한','을 넘어']
dup=[k for k,v in Counter((b,d) for c,b,d,t,r,x in P).items() if v>1]
print('dup',dup)
for c,b,d,t,r,x in P:
    s=x+r
    hit=[w for w in ban2 if w in s]
    if hit: print('ban2',c,hit)
    if not x.rstrip().endswith('?'): print('noq',c)
    if len(x)>500: print('long',c,len(x))
print('hcs',sum(1 for p in P if p[1]=='hcs'),'cb',sum(1 for p in P if p[1]=='cb'))
