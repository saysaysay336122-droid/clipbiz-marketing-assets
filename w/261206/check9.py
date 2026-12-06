import re,sys
sys.path.insert(0,'.')
from th9 import P
bad_sym=re.compile('[·・‧∙•…—–※!←-⇿✀-➿\U0001F300-\U0001FAFF★☆✓✔]')
bad=['결론부터','핵심은','최적','혁신','솔루션','시너지','인사이트','보장','확정','최초','실화','지금 바로','놓치지 마세요','총정리','단순히','반드시','무조건','확실히','효과적','강력한','획기적','완벽','취업지원','취업추천','취업상담','안전결제','대금 보관','검수 완료','AI','삼재','특히 주목','종합적으로','이러한 관점','시사점','매우 중요','새로운 차원','한 단계 더','라고 볼 수 있습니다','단순한','을 넘어','좋은 질문']
from collections import Counter
n=0
for code,b,d,t,tag,txt,rep in P:
    s=txt+rep; e=bad_sym.findall(s)+[w for w in bad if w in s]
    if b=='hcs' and '습니다' in txt: e.append('말투')
    if b=='cb' and re.search(r'(해요|예요|어요)[.?]',txt): e.append('말투cb')
    if not txt.rstrip().endswith('?'): e.append('noq')
    lim=110 if b=='hcs' else 125
    L=len(txt)
    if L>lim: e.append(f'long{L}')
    n+=len(e); print(code,d,t,L,tag,e)
print('violations',n,'count',len(P),Counter(p[1] for p in P))
print('dup',[k for k,v in Counter((p[1],p[2]) for p in P).items() if v>1])
