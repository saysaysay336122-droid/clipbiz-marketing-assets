from datetime import date,timedelta
from korean_lunar_calendar import KoreanLunarCalendar as K
Z="쥐 소 호랑이 토끼 용 뱀 말 양 원숭이 닭 개 돼지".split()
GZ="자축인묘진사오미신유술해"; GAN="갑을병정무기경신임계"
def dayidx(d): return (54+(d-date(2000,1,1)).days)%60   # 2000-01-01 무오(54)
assert dayidx(date(2027,2,14))==0, dayidx(date(2027,2,14))
def son(y,m):
    d=date(y,m,1);o=[]
    while d.month==m:
        k=K();k.setSolarDate(d.year,d.month,d.day)
        if k.lunarDay in(9,10,19,20,29,30): o.append((d.month,d.day,"월화수목금토일"[d.weekday()],k.lunarMonth,k.lunarDay,k.isIntercalation))
        d+=timedelta(1)
    return o
for y,m in((2027,1),(2027,2)): print(y,m,son(y,m))
k=K();k.setSolarDate(2027,2,7);print('설',k.LunarIsoFormat())
YH={0:1,1:0,2:11,11:2,3:10,10:3,4:9,9:4,5:8,8:5,6:7,7:6}
SH=[{8,0,4},{11,3,7},{2,6,10},{5,9,1}]; BH=[{11,0,1},{2,3,4},{5,6,7},{8,9,10}]
WJ={0:7,7:0,1:6,6:1,2:9,9:2,3:8,8:3,4:11,11:4,5:10,10:5}
def sc(s,b):
    if YH[s]==b: return 3
    if (s-b)%12==6: return -3
    if s==b: return 1
    if any(s in g and b in g for g in SH): return 2
    if WJ[s]==b: return -1
    if any(s in g and b in g for g in BH): return 1
    return 0
BASE="말 토끼 돼지 양 뱀 호랑이 원숭이 닭 용 쥐 개 소".split()
def week(a):
    ds=[a+timedelta(i) for i in range(7)]
    bs=[dayidx(d)%12 for d in ds]
    r=[]
    for i,z in enumerate(Z): r.append((sum(sc(i,b) for b in bs),max(sc(i,b) for b in bs),z,[ds[j].day for j,b in enumerate(bs) if sc(i,b)>=2]))
    r.sort(key=lambda t:(-t[0],-t[1],BASE.index(t[2])))
    print(a,''.join(GZ[b] for b in bs)); 
    for t in r: print('  ',t[2],t[0],t[3])
for a in(date(2026,12,28),date(2027,1,4),date(2027,1,11),date(2027,1,18),date(2027,1,25)): week(a)
