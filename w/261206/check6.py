import re,sys
sys.path.insert(0,'.')
from th6 import P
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
