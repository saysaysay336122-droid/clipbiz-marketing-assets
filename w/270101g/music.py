"""선물 상자 음악(직접 작곡, 남의 음원 없음). 까치발 피치카토, 상자가 터지면 3박자 왈츠, 낡은 신발에서 오르골만 남았다가 다시 따뜻하게 차오른다."""
import subprocess, pathlib, sys, numpy as np, mido, soundfile as sf
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter, LowpassFilter, LowShelfFilter, HighShelfFilter
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1] / "tools")]; import sfx_cine as sc, sfx
SR, SF = 48000, "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"; T = H / "tmp"; rng = np.random.default_rng(27)
def play(name, prog, notes, total, drum=False, hum=.005):
    ev = []; ch = 9 if drum else 0
    for t, d, n, v in notes: t = max(0, t + rng.normal(0, hum)); ev += [(t, 1, int(n), int(np.clip(v * 127 + rng.normal(0, 4), 1, 127))), (t + d, 0, int(n), 0)]
    ev.sort(key=lambda e: (e[0], e[1])); m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0)); tr.append(mido.Message("program_change", channel=ch, program=prog)); last = 0
    for c in (91, 93): tr.append(mido.Message("control_change", channel=ch, control=c, value=0))
    for t, on, n, v in ev: k = int(round(t * 960)); tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=n, velocity=v, time=k - last)); last = k
    a, b = T / f"{name}.mid", T / f"{name}.wav"; m.save(a); subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-F", str(b), SF, str(a)], check=True, capture_output=True)
    x, _ = sf.read(b, dtype="float32"); n = int(SR * (total + 3)); return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def fx(x, *p): return Pedalboard(list(p))(x.T, SR).T
def make(F):
    P, S, D, O, T2, N, G, W, E, b = F.POP, F.SKY, F.SHO, F.OLD, F.TWO, F.END, F.GIVE, F.WHO, F.E, F.BT; pz, gl, mb, st, ss, hp, hn, fl, bs, dr, tr, ce = [[] for _ in range(12)]
    # 1. 까치발: 낮게 살금살금
    for i, n in enumerate((60, 61, 62, 63, 64, 65, 66)): pz += [(.06 + i * .205, .16, n, .50 + .05 * i), (.06 + i * .205, .16, n - 12, .42 + .04 * i)]
    # 2. 터짐과 하늘: F, Bb, Dm-Bb, C7  (왈츠 네 마디), 현관 일곱 박
    ch = [(41, (65, 69, 72)), (46, (65, 70, 74)), (50, (65, 69, 74)), (48, (64, 70, 72))]
    for m, (r, c) in enumerate(ch):
        o = P + m * 3 * b; bs += [(o, 2.6 * b, r, .80), (o, 2.6 * b, r - 12 if r > 45 else r, .6)]; st += [(o, 3 * b, n, .62) for n in c] + [(o, 3 * b, c[0] - 12, .55)]
        for k in (1, 2): pz += [(o + k * b, .2, n, .62) for n in c]; hn += [(o + k * b, .3 * b, n - 12, .42) for n in c[:2]]
        hp += [(o + k * b / 4, .5, (c * 3)[k % 9] + 12 * (k // 3 % 2) + (12 if k > 5 else 0), .46) for k in range(12)]
        dr += [(o, .1, 36, .62)] + [(o + k * b / 2, .05, 42, .34 if k % 2 else .46) for k in range(6)] + [(o + k * b, .1, 54, .34) for k in range(3)]
    mel = [(0, 2, 81), (2, 1, 84), (3, 2, 86), (5, .5, 84), (5.5, .5, 82), (6, 1.5, 81), (7.5, 1.5, 89), (9, 2, 88), (11, .5, 84), (11.5, .5, 88)]
    for s, d, n in mel: ss += [(P + s * b, d * b * 1.02, n, .88), (P + s * b, d * b * 1.02, n - 12, .74)]; fl.append((P + s * b, d * b, n, .58)); gl.append((P + s * b, d * b, n + (0 if n > 84 else 12), .52))
    gl += [(P + i * .042, .3, n, .62) for i, n in enumerate((77, 81, 84, 89, 93, 96, 101))]; dr += [(P, 1.5, 49, .74), (S, 1.4, 49, .48)]; hp += [(S - .30 + i * .03, .6, n, .58) for i, n in enumerate((60, 62, 64, 65, 67, 69, 70, 72, 74, 76))]
    # 현관: 둠 칫 칫, 선물이 들어갈 때마다 도 미 솔처럼 올라간다
    for k in range(7):
        t = D + k * b; c = ((65, 69, 72), (65, 69, 72), (65, 69, 72), (65, 70, 74), (65, 70, 74), (64, 67, 72), (64, 67, 72))[k]; r = (41, 48, 48, 46, 46, 48, 48)[k]; pz += [(t, .2, r + 12, .60)] + ([(t, .2, n, .44) for n in c] if k in (0, 2, 4, 6) else []); dr += [(t, .05, 42, .30), (t + b / 2, .05, 42, .22)]
    for q, ns in zip(F.SH, ((77, 81, 84), (82, 86, 89), (84, 88, 91))): gl += [(q + i * .045, .8, n, .74) for i, n in enumerate(ns)]; ce += [(q + i * .045, .8, n, .66) for i, n in enumerate(ns)]; ss += [(q, .5, ns[0], .40), (q, .5, ns[2] - 12, .36)]
    # 3. 낡은 신발: 오르골만
    for t, d, n, v in ((O + .10, 1.2, 81, .60), (O + .10, 1.2, 62, .42), (O + .55, 1, 79, .52), (O + .82, 1, 77, .54), (O + 1.10, 1, 74, .50), (O + 1.10, 1, 58, .40)): mb.append((t, d, n, v))
    st += [(O + .15, T2 - O + .1, n, .24) for n in (50, 57, 65)]
    for i, (t, n) in enumerate(((0, 72), (.30, 77), (.62, 81), (.95, 84), (1.30, 82), (1.62, 81), (1.85, 79))): mb.append((T2 + t, 1.3, n, .66)); ce.append((T2 + t, 1.0, n, .34))
    st += [(T2, 1.05, n, .46) for n in (53, 60, 65, 69)] + [(T2 + 1.0, N - T2 - .9, n, .44) for n in (46, 58, 65, 70)]; bs += [(T2, 1.0, 41, .42), (T2 + 1.0, .9, 46, .38)]
    # 4. 눈밭: 네 번 깡충, 건네기, 하나 더
    L = F.LAND; hops = [N + (L - N) * k / 4 for k in range(5)]
    for k, t in enumerate(hops[:4]): pz += [(t, .18, n, .46 + .07 * k) for n in ((60, 67), (62, 69), (64, 70), (65, 72))[k]]; gl.append((t, .2, (84, 86, 88, 89)[k], .30 + .05 * k))
    hp += [(G - .22 + i * .028, .8, n, .56) for i, n in enumerate((65, 67, 70, 72, 74, 77, 79, 82))]
    st += [(G, 1.82, n, .70) for n in (53, 60, 65, 69, 72)] + [(W, E - W + 1, n, .58) for n in (46, 58, 62, 65, 69)]; bs += [(G, 1.7, 41, .70), (W, E - W + 1, 46, .55)]; hn += [(G, 1.7, 65, .42), (G, 1.7, 69, .38)]
    for s, d, n, v in ((0, .7, 84, .84), (.70, .45, 82, .72), (1.15, .6, 81, .78)): ss += [(G + s, d, n, v), (G + s, d, n - 12, v * .8)]; gl.append((G + s, .8, n, .50)); fl.append((G + s, d, n, .42))
    for s, d, n, v in ((0, .42, 77, .66), (.42, .55, 81, .70), (1.0, 1.4, 86, .72)): ss.append((W + s, d, n, v * .8)); mb.append((W + s, 1.4, n, v)); gl.append((W + s, .8, n, .36))
    mb += [(W + 1.55, 1.2, 84, .54), (W + 1.95, 1.2, 89, .50)]
    R = Reverb(room_size=.55, wet_level=.20, dry_level=.85); y = play("st", 49, st, E) * .85 + play("ss", 48, ss, E) * .62 + play("pz", 45, pz, E) * 1.05 + play("gl", 9, gl, E) * .46 + play("mb", 10, mb, E) * 1.15 + play("hp", 46, hp, E) * .72 + play("hn", 60, hn, E) * .45 + play("fl", 73, fl, E) * .5 + play("bs", 43, bs, E) * .85 + play("ce", 8, ce, E) * .6 + play("dr", 0, dr, E, drum=True) * .42
    y = fx(y, HighpassFilter(38), LowShelfFilter(180, 1.5), HighShelfFilter(6000, 1.5), Compressor(-18, 2.2, 12, 140), R); n = int(E * SR); y = y[:n]; q0, q1 = int((P - .15) * SR), int(P * SR); y[q0:q1 - 400] *= .06; gp = [(0, 4), (P - .2, 4), (P - .1, 0), (D - .1, 0), (D + .05, 3.2), (O - .05, 3.2), (O + .05, 7), (T2 - .1, 7), (T2 + .3, 3.5), (G - .05, 4), (G, 0), (W - .1, 0), (W + .2, 2.5), (E, 2.5)]; y *= 10 ** (np.interp(np.arange(n) / SR, [p[0] for p in gp], [p[1] for p in gp]) / 20)[:, None]; f = int(.35 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** .7; return y / np.abs(y).max() * .8
def sound(F, out, extra=()):
    n = int(F.E * SR); y = make(F); g = np.random.default_rng(3)
    def put(s, t, v, dur=None, pan=0.):
        s = np.repeat(s[:, None], 2, 1) if s.ndim == 1 else s; s = s * v * np.array([min(1, 1 - pan), min(1, 1 + pan)])
        if dur: k = int(dur * SR); s = s[:k].copy(); f = int(min(k, len(s)) * .4); s[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(t * SR)
        if i < 0: s = s[-i:]; i = 0
        e = min(n, i + len(s)); y[i:e] += s[:e - i]
    def cin(name, t, v, dur=None, pan=0.): s = sc.sound(name); put(np.stack([np.interp(np.arange(0, len(s) / sc.SR, 1 / SR), np.arange(len(s)) / sc.SR, s[:, q]) for q in (0, 1)], 1), t, v, dur, pan)
    def old(fn, t, v, k=1., dur=None, pan=0.): s = getattr(sfx, fn)(g); put(np.interp(np.arange(0, len(s) / 44100 / k, 1 / SR), np.arange(len(s)) / 44100 / k, s), t, v, dur, pan)
    for t, v in ((.10, .5), (.19, .42), (.28, .36)): old("thunk", t, v, 1.5)           # 덜컹덜컹
    for t in (.42, .78, 1.10): old("thunk", t, .55, 1.9); old("pop", t + .01, .28, 1.5)   # 뚜껑 들썩
    for t in (.55, .95, 1.52): old("thunk", t, .5, 1.25)
    cin("suck", F.POP - .42, .20, .42); old("pop", F.POP, 1.1, .55); old("pop", F.POP + .012, .8, 1.0); cin("hit", F.POP, .30, .7); cin("shimmer", F.POP + .05, .42); cin("cascade", F.POP + .12, .20, 1.4)
    for a, t, v, p in (("swishl", .14, .30, -.5), ("swishr", .22, .30, .5), ("swishl", .36, .22, -.3)): cin(a, F.POP + t, v, .5, p)
    for i in range(16): old("pop", F.POP + .08 + i * .043, .17, g.uniform(1.3, 2.3), pan=g.uniform(-.7, .7))
    cin("swishr", F.POP + 1.10, .26, .5); cin("gust", F.TILT - .05, .30, .8)
    for a in sorted([a for a in F.FL if a["sky"]], key=lambda a: -a["s"])[:13]: old("pop", F.SKY + a["op"], .12 + .5 * a["s"] * .7, 1.25 - .5 * a["s"], pan=(a["x"] - 540) / 800)
    for i, t in enumerate(F.SH): old("pop", t, .62, 1.0 + .18 * i, pan=(-.45, 0, .45)[i]); cin("plink", t + .02, .22, .6, (-.45, 0, .45)[i])
    for k in range(3): old("thunk", F.TWO - .72 + .24 * (k + 1) - .02, .30, 1.7, pan=-.4 * (1 - k / 3)); old("thunk", F.TWO - .62 + .206 * (k + 1), .24, 1.9, pan=.4 * (1 - k / 3))
    cin("shimmer", F.TWO + .03, .26); [cin("paper", F.TWO + t, .13, .22, .25) for t in (.95, 1.20, 1.42)]
    for k in range(4): t = F.END + (F.LAND - F.END) * (k + 1) / 4; old("thunk", t, .18 + .07 * k, 1.6); cin("splash", t, .03 + .012 * k, .3)
    old("pop", F.GIVE, .55, .9); cin("shimmer", F.GIVE + .03, .42); old("pop", F.WHO, .42, 1.25, pan=.2); old("pop", F.WHO + .42, .46, 1.5, pan=.3); cin("plink", F.WHO + .44, .24, .7, .3)
    for s, t, v, p in extra: put(s, t, v, None, p)
    import pyloudnorm as pl; from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    for _ in range(4): y = y * 10 ** ((-14.3 - pl.Meter(SR).integrated_loudness(y)) / 20); pk = np.abs(y).max(1); q = 10 ** (-2.2 / 20); gg = np.minimum(1, q / np.maximum(maximum_filter1d(pk, 480), 1e-6)); y = y * np.minimum(gaussian_filter1d(gg, 120), q / np.maximum(pk, 1e-6))[:, None]
    f = int(.01 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(out, y, SR, subtype="PCM_24"); return y
if __name__ == "__main__":
    import film as F; y = sound(F, T / "mix.wav")
    for a, b in ((0, 1.55), (1.58, 1.71), (1.72, 2.2), (2.2, 4.3), (4.36, 7), (7, 10), (F.OLD, F.TWO - .1), (F.TWO, F.END), (F.END, F.GIVE), (F.GIVE, F.WHO), (F.WHO, F.E)): s = y[int(a * SR):int(b * SR)]; print(f"{a:5.2f}~{b:5.2f}  {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f} dB")
