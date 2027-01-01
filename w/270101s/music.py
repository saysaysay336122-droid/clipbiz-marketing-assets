"""양 세는 밤 음악(직접 작곡, 남의 음원 없음). 자장가 오르골, 대문이 열리면 태평소와 북, 아침에 다시 오르골."""
import subprocess, pathlib, numpy as np, mido, soundfile as sf, sys
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter, LowpassFilter, HighShelfFilter, Gain
SR, SF = 48000, "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"; T = pathlib.Path(__file__).resolve().parent / "tmp"; rng = np.random.default_rng(3)
def play(name, prog, notes, total, drum=False, hum=.007):
    ev = []; ch = 9 if drum else 0
    for t, d, n, v in notes: t = max(0, t + rng.normal(0, hum)); ev += [(t, 1, n, int(np.clip(v * 127 + rng.normal(0, 4), 1, 127))), (t + d, 0, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0)); tr.append(mido.Message("program_change", channel=ch, program=prog)); last = 0
    for c in (91, 93): tr.append(mido.Message("control_change", channel=ch, control=c, value=0))
    for t, on, n, v in ev: k = int(round(t * 960)); tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=n, velocity=v, time=k - last)); last = k
    a, b = T / f"{name}.mid", T / f"{name}.wav"; m.save(a); subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-F", str(b), SF, str(a)], check=True, capture_output=True)
    x, _ = sf.read(b, dtype="float32"); n = int(SR * (total + 2)); return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def fx(x, *p): return Pedalboard(list(p))(x.T, SR).T
def make(total, jump, step, cut, burst, morning, out):
    """jump 첫 착지, step 착지 사이, cut 자장가가 끊기는 때, burst 대문이 열리는 때, morning 아침"""
    b = step / 2; D5, E5, F5, A5, B5, D6, E6, F6 = 74, 76, 78, 81, 83, 86, 88, 90
    mel = [(0, A5), (1, F5), (2, B5), (3, A5), (4, F5), (4.5, A5), (5, E5), (6, D5), (6.5, E5), (7, F5)]; box, low = [], []
    for k, n in mel:
        t = jump + k * b
        if t < cut - .05: box.append((t, 1.6, n + 12, .62))
    for k in range(0, 9):
        t = jump + k * b
        if t < cut - .05: low.append((t, 1.4, [50, 57, 62, 57][k % 4] + 12, .34 if k % 2 else .46))
    e = morning + .25
    for k, n in ((0, A5), (1, F5), (2, B5), (3, A5), (4.5, F5), (5.5, E5)):
        t = e + k * b
        if t < total - .2: box.append((t, 1.8, n + 12, .5 if k else .56)); low.append((t, 1.6, [62, 69, 66, 69, 62, 64][min(int(k), 5)], .34))
    mb = fx(play("box", 10, box, total) * 1.0 + play("cel", 8, [(t, d, n - 12, v * .4) for t, d, n, v in box], total) * .5 + play("harp", 46, low, total) * .8, HighpassFilter(140), Reverb(room_size=.55, wet_level=.22, dry_level=.85))
    # 풍물 느낌: 덩 덩 덕쿵덕 으로 몰아가고 태평소가 위에서 부른다
    p = .152; n8 = int((morning - burst - .25) / p); big, small, kk = [], [], []
    pat = [1, 0, .45, .8, .35, .6, 1, .3, .5, .8, .4, .7]
    for i in range(n8):
        v = pat[i % 12]; t = burst + i * p
        if v > .55: big.append((t, .5, 45 if i % 6 == 0 else 52, min(1, v * .98)))
        if v: small.append((t, .2, 64 + (i % 3), .3 + .35 * v))
        if i % 3 != 1: kk.append((t, .15, 52 if i % 6 == 0 else 51 if i % 2 else 53, .26 + .2 * v))
    sh = []; line = [(0, 3, A5), (3, 1, B5), (4, 2, D6), (6, 2, E6), (8, 1, D6), (9, 1, B5), (10, 2, D6), (12, 3, F6), (15, 1, E6), (16, 2, D6), (18, 1, B5), (19, 1, D6), (20, 1, B5), (21, 1, A5), (22, 2, D6)]
    for s, d, n in line:
        t = burst + s * p
        if s + d <= n8: sh += [(t - .045, .05, n - 2, .5), (t, d * p * .93, n, .72)]
    fst = fx(play("taiko", 116, big, total) * 1.5 + play("tom", 117, small, total) * .55, HighpassFilter(38), Compressor(-16, 2.5, 6, 120), Reverb(room_size=.35, wet_level=.14, dry_level=.9)) + fx(play("kk", 0, kk, total, drum=True), HighpassFilter(700), Reverb(room_size=.3, wet_level=.12)) * .5 + fx(play("shn", 111, sh, total), HighpassFilter(300), LowpassFilter(7500), Reverb(room_size=.5, wet_level=.2, dry_level=.85)) * .42
    m = np.zeros_like(mb); i, j, q = (int(x * SR) for x in (cut, burst, morning)); f = int(.05 * SR)
    g = np.ones(len(mb)); g[i:q] = 0; g[i - f:i] = np.linspace(1, 0, f); m += mb * g[:, None]
    h = np.zeros(len(mb)); h[j - int(.06 * SR):q] = 1; h[q:q + int(.9 * SR)] = np.linspace(1, 0, int(.9 * SR)) ** 3; m += fst * h[:, None]
    x = m[:int(total * SR)]; x /= np.abs(x).max() * 1.05; sf.write(out, x, SR, subtype="PCM_16"); return x
if __name__ == "__main__": make(14.6, .35, 1.25, 4.95, 6.0, 10.2, T / "music.wav")
