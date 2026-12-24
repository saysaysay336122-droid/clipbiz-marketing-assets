from datetime import date,timedelta
from week import *
B="자축인묘진사오미신유술해"
def rk(score,tie=BASE): return sorted(Z,key=lambda z:(-score[z],tie.index(z)))
MB={1:1,2:2,3:3,4:4,5:5,6:6,7:7,8:8,9:9,10:10,11:11,12:0}
mbase=sorted(range(1,13),key=lambda m:BASE.index(Z[MB[m]]))
S=lambda i,b:sc(i,b)
print('BASE달',mbase)
# 상하반기: 2~7월(인~미), 8~1월(신~축)
for i,z in enumerate(Z):
    a=[S(i,b) for b in range(2,8)]; c=[S(i,b) for b in (8,9,10,11,0,1)]
    mo=lambda L,base:[m for m,b in zip(base,L) if b>=2]
    print(z,'상',sum(a),mo(a,range(2,8)),'하',sum(c),mo(c,(8,9,10,11,12,1)))
# 작년 대비
y26={z:S(i,6) for i,z in enumerate(Z)}; y27={z:S(i,7) for i,z in enumerate(Z)}
r26=rk(y26); print('2026',r26,[y26[z] for z in r26]); print('2027',BASE,[y27[z] for z in BASE])
print('상승',sorted([(r26.index(z)-BASE.index(z),z,r26.index(z)+1,BASE.index(z)+1) for z in Z],reverse=True))
def span(a,n):
    ds=[a+timedelta(i) for i in range(n)]; bs=[dayidx(d)%12 for d in ds]
    r={z:sum(S(i,b) for b in bs) for i,z in enumerate(Z)}; mx={z:max(S(i,b) for b in bs) for i,z in enumerate(Z)}
    o=sorted(Z,key=lambda z:(-r[z],-mx[z],BASE.index(z)))
    print(a,n,''.join(B[b] for b in bs),[(z,r[z],[ds[j].day for j,b in enumerate(bs) if S(Z.index(z),b)>=2]) for z in o])
span(date(2027,2,1),7); span(date(2027,2,22),7); span(date(2027,2,6),4)
print('봄',[(z,sum(S(Z.index(z),b) for b in (3,4,5)),[S(Z.index(z),b) for b in (3,4,5)]) for z in sorted(Z,key=lambda z:(-sum(S(Z.index(z),b) for b in (3,4,5)),BASE.index(z)))])
print('인월',[(z,S(Z.index(z),2)) for z in Z]); print('묘월',[(z,S(Z.index(z),3)) for z in Z])
print('달과 묘',[(m,S(MB[m],3)) for m in sorted(range(1,13),key=lambda m:(-S(MB[m],3),mbase.index(m)))])
# 간생지 생년
G5={0:0,1:0,2:1,3:1,4:2,5:2,6:3,7:3,8:4,9:4}; J5=[4,2,0,0,2,1,1,2,3,3,2,4]
for y in range(1943,2003):
    g,j=(y-4)%10,(y-4)%12
    if (G5[g]+1)%5==J5[j]: print(y,GAN[g]+GZ[j],Z[j],end=' / ')
print()
# 지장간
JJ={0:'임계',1:'계신기',2:'무병갑',3:'갑을',4:'을계무',5:'무경병',6:'병기정',7:'정을기',8:'무임경',9:'경신',10:'신정무',11:'무갑임'}
def el(g): return G5[GAN.index(g)]
def yin(g): return GAN.index(g)%2
print('식신',[(z,JJ[i],[g for g in JJ[i][:-1] if el(g)==(el(JJ[i][-1])+1)%5 and yin(g)==yin(JJ[i][-1])]) for i,z in enumerate(Z)])
print('재성',[(z,[g for g in JJ[i][:-1] if el(g)==(el(JJ[i][-1])+2)%5]) for i,z in enumerate(Z)])
GI={'갑':[1,7],'무':[1,7],'경':[1,7],'을':[0,8],'기':[0,8],'병':[11,9],'정':[11,9],'임':[3,5],'계':[3,5],'신':[2,6]}
cn={z:sum(i in v for v in GI.values()) for i,z in enumerate(Z)}; print('귀인',[(z,cn[z]) for z in rk(cn)])
print('귀인달',[(m,cn[Z[MB[m]]]) for m in sorted(range(1,13),key=lambda m:(-cn[Z[MB[m]]],mbase.index(m)))])
