"""홍책사 짧은 표에 쓰는 이어지는 음악(직접 작곡, 남의 음원 없음). 악기는 MuseScore General 음원(MIT, 표본 일부 CC0).
7.0초 = 137.14BPM 네 마디. 세 번 이어 연주한 것에서 가운데 한 바퀴만 잘라 끝과 처음이 끊기지 않는다.
사용: python3 loop_music.py A|B|C 출력.wav
 A 설렘    피아노 펼침, 가야금 느낌 현, 현악, 부드러운 박. 으뜸화음으로 끝내지 않아 다음 바퀴로 넘어간다
 B 두근두근 손가락으로 뜯는 현, 시계 초침, 낮은 북. 끝에서 부풀어 올라 처음에서 풀린다
 C 따뜻함  나일론 기타, 실로폰, 가벼운 흔들이
"""
import sys, subprocess, pathlib, numpy as np, mido, soundfile as sf
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter, LowpassFilter, HighShelfFilter, LowShelfFilter, PeakFilter, Limiter, Chorus, Gain, Delay
SR, SF = 48000, "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
LOOP, BARS = 7.0, 4; BEAT = LOOP / (BARS * 4); BPM = 60 / BEAT; TPB = 480
T = pathlib.Path("/home/claude/wk/mus"); rng = np.random.default_rng(7)
def stem(name, prog, notes, bank=0, drum=False, loops=3, hum=.006, cc=()):
    """notes: (박 위치, 길이(박), 음, 세기). 세 바퀴를 연주한다"""
    ev = []
    ch = 9 if drum else 0
    for k in range(loops):
        for b, d, n, v in notes:
            t = (b + 16 * k) * BEAT + rng.normal(0, hum) * (0 if b == 0 else 1); t = max(0, t); vv = int(np.clip(v * 127 + rng.normal(0, 3), 1, 127))
            ev += [(t, 1, n, vv), (t + d * BEAT, 0, n, 0)]
    for k in range(loops):
        for b, c, v in cc: ev.append(((b + 16 * k) * BEAT, 2, c, v))
    ev.sort(key=lambda e: (e[0], e[1] != 0)); mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(120), time=0))
    tr.append(mido.Message("control_change", channel=ch, control=0, value=bank if not drum else 0)); tr.append(mido.Message("program_change", channel=ch, program=prog))
    tr.append(mido.Message("control_change", channel=ch, control=91, value=0)); tr.append(mido.Message("control_change", channel=ch, control=93, value=0)); last = 0
    for t, ty, a, b in ev:
        tk = int(round(t * 2 * TPB)); dt = tk - last; last = tk
        tr.append(mido.Message("control_change", channel=ch, control=a, value=int(b), time=dt) if ty == 2 else mido.Message("note_on" if ty else "note_off", channel=ch, note=int(a), velocity=int(b), time=dt))
    m, w = T / f"{name}.mid", T / f"{name}.wav"; mid.save(m)
    subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-F", str(w), SF, str(m)], check=True, capture_output=True)
    x, _ = sf.read(w, dtype="float32"); n = int(SR * LOOP * loops); x = np.pad(x, ((0, max(0, n + SR - len(x))), (0, 0)))[: n + SR]; return x
def fx(x, *p): return Pedalboard(list(p))(x.T, SR).T
def pan(x, p): g = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.414; return x * g
def kick(beats, f0=46, dec=.24, amp=.8, loops=3):
    y = np.zeros(int(SR * (LOOP * loops + 1))); t = np.arange(int(.45 * SR)) / SR; s = np.sin(2 * np.pi * np.cumsum(f0 + 90 * np.exp(-t * 42)) / SR) * np.exp(-t / dec) * np.minimum(1, t / .002)
    for k in range(loops):
        for b, v in beats:
            i = int((b + 16 * k) * BEAT * SR); y[i:i + len(s)] += s * v * amp
    return np.repeat(y[:, None], 2, 1).astype(np.float32)
def swell(b0, b1, lo, hi, amp=.05, loops=3):
    """처음으로 넘어가기 전에 부풀어 오르는 바람 소리"""
    y = np.zeros((int(SR * (LOOP * loops + 1)), 2), np.float32); n = int((b1 - b0) * BEAT * SR); z = rng.standard_normal((n, 2)).astype(np.float32); z = fx(z, HighpassFilter(lo), LowpassFilter(hi)); e = (np.linspace(0, 1, n) ** 2.6)[:, None]; z = z * e * amp; z[-240:] *= np.linspace(1, 0, 240)[:, None]
    for k in range(loops): i = int((b0 + 16 * k) * BEAT * SR); y[i:i + n] += z
    return y
def duck(beats, depth=.35, rel=.22, loops=3):
    g = np.ones(int(SR * (LOOP * loops + 1)), np.float32); t = np.arange(int(rel * 3 * SR)) / SR; c = 1 - depth * np.exp(-t / rel)
    for k in range(loops):
        for b in beats:
            i = int((b + 16 * k) * BEAT * SR); g[i:i + len(c)] = np.minimum(g[i:i + len(c)], c[: len(g) - i])
    return g[:, None]
def master(mix, out, lufs=-14.3, ceil=-2.0):
    import pyloudnorm as pl
    mix = fx(mix.astype(np.float32), HighpassFilter(32), LowShelfFilter(110, 1.0), PeakFilter(320, -2.0, .8), PeakFilter(3000, 1.0, .8), HighShelfFilter(9000, 2.0), Compressor(-18, 2.0, 12, 160)); a, n = int(SR * LOOP), int(.08 * SR)
    x = mix[a: 2 * a].copy(); w = np.linspace(0, 1, n)[:, None]; x[:n] = mix[2 * a: 2 * a + n] * (1 - w) + x[:n] * w  # 끝에서 이어지는 소리와 처음을 겹쳐 이음매를 없앤다
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4):
        x = x * 10 ** ((lufs - pl.Meter(SR).integrated_loudness(np.tile(x, (2, 1)))) / 20); c = 10 ** (ceil / 20); pk = np.tile(np.abs(x).max(1), 3); g = np.minimum(1, c / np.maximum(maximum_filter1d(pk, 480), 1e-6)); g = np.minimum(gaussian_filter1d(g, 120), c / np.maximum(pk, 1e-6)); x = x * g[a:2 * a, None]
    sf.write(out, x, SR, subtype="PCM_24"); return x
def A():
    # 파장조 느낌: Fmaj9, G6, Em7, Am9 (다장조의 4, 5, 3, 6도). 으뜸화음(C)이 나오지 않아 계속 이어지는 느낌
    ch = [(41, [57, 60, 64, 67]), (43, [55, 59, 62, 64]), (40, [55, 59, 62, 66 - 2]), (45, [55, 60, 64, 71])]
    pn, st, bs = [], [], []
    for b, (r, c) in enumerate(ch):
        o = 4 * b; arp = [c[0], c[1], c[2], c[3], c[2] + 12 if b % 2 == 0 else c[1] + 12, c[3], c[2], c[1]]
        for i, n in enumerate(arp): pn.append((o + i * .5, 1.4, n + 12, (.52 if i == 0 else .36 + .05 * (i % 4 == 0))))
        pn += [(o, 3.6, r + 12, .42), (o, 3.6, r, .3)]
        st += [(o, 4.05, n + (12 if n < 58 else 0), .44) for n in c]; bs += [(o, 1.7, r, .66), (o + 2.5, .45, r, .44), (o + 3, .9, r + (7 if b != 3 else -5), .5)]
    # 가야금 느낌 가락(다섯 음): 두 마디 물음, 두 마디 더 높은 대답. 마지막 음은 레에서 멈춰 다음 바퀴의 미로 풀린다
    ko = [(0, 1.5, 76, .78), (1.5, .5, 79, .6), (2, 1.4, 81, .74), (3.5, .5, 79, .52), (4, 1, 74, .7), (5, .5, 76, .56), (5.5, .5, 79, .6), (6, 1.8, 74, .66),
          (8, 1.5, 76, .8), (9.5, .5, 79, .62), (10, 1.0, 83, .8), (11, 1, 81, .64), (12, .75, 84, .84), (12.75, .75, 83, .64), (13.5, .5, 79, .6), (14, 1.9, 74, .74)]
    gr = [(b - .09, .1, n - 2 if n in (76, 81) else n - 3, v * .45) for b, d, n, v in ko if b in (2, 6, 10, 14)]
    kb = [0, 6.5, 8, 14.5]; cl = [(b, .3, 39, .34) for b in (2, 6, 10, 14)] + [(b, .3, 37, .22) for b in (2, 6, 10, 14)]; sh = [(i * .5, .2, 70, .30 if i % 4 == 2 else .17) for i in range(32)]
    d = duck([0, 4, 8, 12], .3)
    x = fx(stem("a_pn", 0, pn, 8), HighpassFilter(90), Reverb(.55, .45, .22, .85, 1)) * .8 * d
    x += fx(stem("a_st", 49, st, hum=0), HighpassFilter(180), LowpassFilter(7000), Chorus(.6, .12, 9, 0, .25), Reverb(.75, .5, .3, .7, 1)) * .55 * d
    x += pan(fx(stem("a_ko", 107, ko + gr, hum=.004), HighpassFilter(220), PeakFilter(2400, 1.5, .9), Delay(BEAT * 1.5, .22, .14), Reverb(.6, .4, .22, .9, 1)), .12) * .95
    x += fx(stem("a_bs", 32, bs), LowpassFilter(1400), Compressor(-20, 3, 8, 120)) * .42 * d
    x += kick([(b, .9 if b in (0, 8) else .55) for b in kb]) * .2
    x += pan(fx(stem("a_cl", 0, cl, drum=True, hum=.003), HighpassFilter(400), Reverb(.4, .5, .25, .8, 1)), -.08) * .5 + pan(fx(stem("a_sh", 0, sh, drum=True, hum=.004), HighpassFilter(3500)), .35) * .35
    return x + swell(13, 16, 1800, 9000, .035)
def B():
    # 가단조: Am, F, Dm, E7. 끝의 E7이 처음의 Am으로 강하게 당긴다
    ch = [(33, [57, 60, 64]), (29, [57, 60, 65]), (26, [57, 62, 65]), (28, [56, 59, 62, 64])]; pz, tr, bs, mb = [], [], [], []
    for b, (r, c) in enumerate(ch):
        o = 4 * b
        for i in range(8): pz.append((o + i * .5, .4, (r + 24 if i % 4 == 0 else c[(i * 2) % 3] - (12 if i % 2 == 0 else 0)), .74 if i % 4 == 0 else .5))
        tr += [(o, 4.05, n + 12, .30 + .08 * b) for n in c]; bs += [(o, 1.2, r + 12, .7), (o + 2, 1.2, r + 12, .5), (o + 3.5, .5, r + 12, .45)]; mb += [(o + .5 + i, .4, c[(i + 1) % 3] + 12, .42) for i in range(4)]
    # 줄마다 한 칸씩 올라가는 종소리 일곱 음(두 박마다), 끝은 솔샵에서 멈춘다
    up = [(2 + 2 * i, 1.6, n, .55 + .04 * i) for i, n in enumerate((76, 77, 79 - 2 + 2, 81, 83, 84, 80 + 0))]; up[2] = (6, 1.6, 81, .6); up[3] = (8, 1.6, 81, .64); up[4] = (10, 1.6, 86, .7); up[5] = (12, 1.6, 88, .78); up[6] = (14, 1.9, 92, .84)
    tk = [(i * 1.0, .1, 76, .5 if i % 2 == 0 else .34) for i in range(16)] + [(i * .5, .1, 42, .2) for i in range(1, 32, 2)]; ta = [(0, 1, 41, .85), (6, 1, 41, .5), (8, 1, 41, .7), (13, .5, 41, .45), (14, .5, 43, .55), (15, .5, 45, .68), (15.5, .5, 45, .74)]
    d = duck([0, 8], .3)
    x = fx(stem("b_pz", 45, pz, hum=.004), HighpassFilter(80), Reverb(.5, .4, .2, .9, 1)) * 1.25
    x += fx(stem("b_tr", 44, tr, hum=0), HighpassFilter(240), LowpassFilter(8000), Reverb(.7, .5, .25, .8, 1)) * .55 * (lambda n: np.tile(np.concatenate([.55 + .75 * np.linspace(0, 1, int(SR * LOOP)) ** 2.2]), 4)[:n, None])(int(SR * (LOOP * 3 + 1))).astype(np.float32)
    x += fx(stem("b_bs", 43, bs), LowpassFilter(1600), Compressor(-20, 3, 8, 120)) * .36 * d + pan(fx(stem("b_mb", 12, mb, hum=.004), HighpassFilter(200), Reverb(.4, .4, .16, .9, 1)), -.3) * .6
    x += pan(fx(stem("b_up", 9, up, hum=0), HighpassFilter(500), LowpassFilter(9000), Reverb(.65, .35, .3, .8, 1)), .15) * .42 + pan(fx(stem("b_tk", 0, tk, drum=True, hum=.001), HighpassFilter(900)), .25) * .30
    x += fx(stem("b_ta", 116, ta), LowpassFilter(3000), Reverb(.6, .5, .2, .9, 1)) * .38 + kick([(0, .9), (8, .7)], 42, .3) * .16
    return x + swell(12, 16, 1200, 8000, .06)
def C():
    ch = [(48, [60, 64, 67, 71]), (45, [57, 60, 64, 67]), (50, [57, 62, 65, 69]), (43, [55, 60, 62, 65])]; gt, bs, sg = [], [], []
    for b, (r, c) in enumerate(ch):
        o = 4 * b; pat = [0, 2, 1, 3, 2, 1, 3, 2]
        for i, k in enumerate(pat): gt.append((o + i * .5, 1.2, c[k], .62 if i in (0, 3, 6) else .44))
        gt.append((o, 2, r, .55)); bs += [(o, 1.4, r - 12, .6), (o + 1.5, .5, r - 12, .42), (o + 2, 1.6, r - 5 if b != 3 else r - 12, .5)]; sg += [(o, 4.05, n, .3) for n in c]
    gl = [(0, .5, 79, .55), (.5, .5, 76, .45), (1, 1, 79, .58), (2.5, .5, 84, .5), (3, 1, 83, .5), (4, .5, 81, .55), (4.5, .5, 76, .45), (5, 1.8, 72, .52), (8, .5, 77, .55), (8.5, .5, 81, .5), (9, 1, 84, .6), (10.5, .5, 83, .5), (11, 1, 81, .52), (12, .5, 79, .56), (12.5, .5, 77, .46), (13, .5, 74, .52), (14, 1.8, 74, .58)]
    sh = [(i * .5, .2, 70, .32 if i % 2 == 1 else .18) for i in range(32)] + [(b, .2, 37, .3) for b in (2, 6, 10, 14)]
    x = fx(stem("c_gt", 24, gt, hum=.007), HighpassFilter(90), HighShelfFilter(3500, 5), Reverb(.4, .5, .16, .9, 1)) * 1.1 + pan(fx(stem("c_gl", 108, gl, hum=.004), Reverb(.5, .4, .22, .9, 1)), .15) * 1.0
    x += fx(stem("c_bs", 32, bs), LowpassFilter(1500)) * .5 + fx(stem("c_sg", 49, sg, hum=0), HighpassFilter(220), Reverb(.7, .5, .25, .8, 1)) * .32 + pan(fx(stem("c_sh", 0, sh, drum=True, hum=.004), HighpassFilter(1200)), -.3) * .3 + kick([(0, .6), (8, .6), (6, .35), (14, .35)]) * .2
    return x
if __name__ == "__main__":
    y = master({"A": A, "B": B, "C": C}[sys.argv[1]](), sys.argv[2]); print(sys.argv[1], y.shape, "peak", round(float(20 * np.log10(np.abs(y).max())), 2), "seam", round(float(np.abs(y[-1] - y[0]).max()), 4))
