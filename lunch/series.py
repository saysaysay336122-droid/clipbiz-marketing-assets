"""선 그림에 쓸 실제 값을 미국 연방준비은행 통계(FRED)에서 받아 series/이름.csv에 둔다. 지어낸 점이나 어림한 점은 넣지 않는다.
사용: python3 series.py NASDAQCOM NIKKEI225      받기
      python3 series.py peak NASDAQCOM 2000-01-01 2001-01-01     그 기간의 꼭대기, 그 뒤 바닥, 처음으로 꼭대기를 넘은 날
자주 쓰는 것: NASDAQCOM 나스닥, NIKKEI225 닛케이, SP500 미국 500대 회사(10년 치), CBBTCUSD 비트코인(달러), DEXKOUS 원달러 환율, QKRR628BIS 한국 집값(물가를 뺀 값, 석 달마다), SPASTT01KRM661N 한국 주가(달 평균, 2015년이 100), IRSTCI01KRM156N 한국 하루짜리 금리.
코스피 하루 값은 여기 없다. 한국거래소 값을 기사 두 곳에서 대조해 막대로 그린다."""
import sys, csv, pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent / "series"
def load(n): return [(r[0], float(r[1])) for r in list(csv.reader(open(H / f"{n}.csv")))[1:] if r[1] not in ("", ".")]
if __name__ == "__main__":
    if sys.argv[1] == "peak":
        d = load(sys.argv[2]); pk = max((x for x in d if sys.argv[3] <= x[0] < sys.argv[4]), key=lambda x: x[1]); a = [x for x in d if x[0] > pk[0]]; rec = next((x for x in a if x[1] > pk[1]), None); lo = min((x for x in a if not rec or x[0] < rec[0]), key=lambda x: x[1]); print("꼭대기", pk, "바닥", lo, f"{(lo[1] / pk[1] - 1) * 100:.1f}%", "처음 넘은 날", rec, "마지막 값", d[-1])
    else:
        H.mkdir(exist_ok=True)
        for n in sys.argv[1:]: subprocess.run(["curl", "-sSf", "--retry", "3", "-m", "40", "-o", str(H / f"{n}.csv"), f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}"], check=True); d = load(n); print(n, len(d), d[0], d[-1])
