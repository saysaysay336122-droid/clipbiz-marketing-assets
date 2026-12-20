# 콩트 공통: 글씨, 음성과 효과음 섞기, 끝 화면(2026-12-20)
import subprocess, sys
from pathlib import Path
import librosa, numpy as np, soundfile as sf
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "tools", ROOT / "w/261213"):
    sys.path.insert(0, str(p))
import narr, hcs_music, sfx  # noqa: E402
from narr import F, tw, fit, SERIF, SANS, SANS_B, W, H  # noqa: E402
TMP, PUB, VO = HERE / "tmp", HERE / "pub", HERE / "voice"
narr.TMP = TMP
SR = sfx.SR
BLUE, NAVY, WHITE = (92, 170, 255), (16, 28, 48), (255, 255, 255)


def vlen(name):
    y, sr = librosa.load(VO / f"{name}.mp3", sr=None)
    yt, ix = librosa.effects.trim(y, top_db=38)
    return ix[0] / sr, len(yt) / sr


def claps(sec, rng):
    n = int(sec * SR); b = np.zeros(n)
    for who in (0.21, 0.25):
        t = rng.uniform(0, 0.1)
        while t < sec - 0.05:
            m = int(0.05 * SR); x = rng.normal(0, 1, m) * np.exp(-np.arange(m) / (0.008 * SR))
            x = np.convolve(x, np.ones(6) / 6, "same") - np.convolve(x, np.ones(60) / 60, "same")
            i = int(t * SR); s = x[: n - i]; b[i:i + len(s)] += s * rng.uniform(0.5, 1)
            t += who * rng.uniform(0.9, 1.12)
    f = int(0.5 * SR); b[-f:] *= np.linspace(1, 0, f)
    return b / (np.abs(b).max() + 1e-6)


def mix(sid, total, music, voices, events, cuts=(), extra=(), bed_gain=0.30, speed=None):
    """voices=[(이름, 시작초)] extra=[(초, 배열, 크기)]"""
    mw, bed = TMP / f"{sid}_m.wav", TMP / f"{sid}_bed.wav"
    hcs_music.make(total, music, str(mw), room=0.25)
    sfx.mix(total, str(bed), music=str(mw), music_gain=0.45, events=events, cuts=cuts)
    yb, sr = sf.read(bed)
    n = int(total * sr); out = np.zeros(n); out[: min(n, len(yb))] += yb[:n] * bed_gain
    ev = np.zeros(n)
    for at, x, g in extra:
        i = int(at * sr); s = x[: n - i]; ev[i:i + len(s)] += s * g
    duck = np.ones(n)
    for name, at in voices:
        y, _ = librosa.load(VO / f"{name}.mp3", sr=sr)
        y, _ = librosa.effects.trim(y, top_db=38)
        if speed and name in speed:
            y = librosa.effects.time_stretch(y, rate=speed[name])
        y = y * (0.085 / (np.sqrt((y ** 2).mean()) + 1e-6))
        i = int(at * sr); s = y[: n - i]; out[i:i + len(s)] += s
        duck[i:i + len(s)] = 0.6
    k = int(0.06 * sr); duck = np.convolve(duck, np.ones(k) / k, "same")
    out = out + ev * duck
    out = np.tanh(out / 0.55) * 0.55
    w = TMP / f"{sid}_mix.wav"; sf.write(w, out, sr)
    return w


def finish(vid, wav, out):
    narr.loudnorm(vid, wav, out)


def cover(out, at):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", str(out), "-frames:v", "1", "-q:v", "2",
                    str(out).replace(".mp4", "_cover.jpg")], check=True)


def vtag(d, xy, text="가상인물"):
    f = F(SANS_B, 28); w = tw(d, text, f); x, y = xy
    d.rounded_rectangle((x, y, x + w + 28, y + 44), radius=22, fill=(0, 0, 0, 140))
    d.text((x + 14, y + 5), text, font=f, fill=(255, 255, 255, 235))


def remux(out, wav, db):
    """짧은 자판 소리가 많은 편은 기본 aac에서 최고 음량이 튀어 fast 방식으로 다시 묶는다."""
    t = str(out) + ".t.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", f"volume={db}dB,alimiter=limit=0.72:level=false,aresample=48000", "-ac", "2", "-c:a", "aac", "-aac_coder", "fast",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", "-map_metadata", "-1", t], check=True)
    Path(t).replace(out)
