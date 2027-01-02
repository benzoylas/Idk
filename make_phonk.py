"""Render nightshift.mp3: an original drift phonk track. Needs ffmpeg, numpy, scipy, soundfile."""
import os
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
BEAT = 60 / 130
BAR = 4 * BEAT
STEP = BEAT / 4  # a sixteenth
rng = np.random.default_rng(808)

FORM = [("intro", 4), ("drop", 16), ("break", 8), ("verse", 8), ("build", 4), ("drop2", 24), ("outro", 4)]
N = int((sum(n for _, n in FORM) * BAR + 3) * SR)


def filt(x, kind, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, kind, fs=SR, output="sos"), x, axis=0)


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def drive(x, g):
    return np.tanh(x * g) / np.tanh(g)


# ---------------------------------------------------------------- the sounds
def cowbell(midi, sec):
    """The 808 cowbell: two clashing square waves through a band-pass, retuned per note."""
    t = tt(max(sec, .22))
    f = hz(midi)
    x = signal.square(2 * np.pi * f * t) + .8 * signal.square(2 * np.pi * f * 1.4815 * t)
    x = filt(x, "band", [f * .8, min(f * 5, 12000)])
    env = .65 * np.exp(-t / .045) + .35 * np.exp(-t / .22)
    return drive(x * env * np.minimum(1, t / .001) * np.minimum(1, (t[-1] - t) / .01), 2.2)


def kick():
    t = tt(.3)
    body = np.sin(2 * np.pi * np.cumsum(50 + 130 * np.exp(-t / .022)) / SR) * np.exp(-t / .11)
    click = filt(rng.standard_normal(len(t)), "high", 2500) * np.exp(-t / .002) * .35
    return drive(body + click, 3.5)


def clap():
    t = tt(.35)
    env = sum(np.where(t >= d, np.exp(-(t - d) / .007), 0) for d in (0, .009, .019))
    env += np.where(t >= .025, np.exp(-(t - .025) / .075), 0)
    x = filt(rng.standard_normal(len(t)), "band", [800, 5000]) * env
    return drive(x / np.abs(x).max(), 2.5)


def hat(decay):
    t = tt(decay * 5)
    x = filt(rng.standard_normal(len(t)), "high", 7000, 4) * np.exp(-t / decay)
    return x / np.abs(x).max()


def bass(midi, sec, bend=0):
    """Overdriven 808."""
    t = tt(sec)
    f = hz(midi) * 2 ** (bend * np.clip(t / sec, 0, 1) ** 3 / 12 + (7 / 12) * np.exp(-t / .018))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    env = np.minimum(1, t / .004) * np.exp(-t / 1.1) * np.minimum(1, (sec - t) / .015)
    return filt(drive(x * env, 5.5), "low", 2600) * .9


def pad(midis, sec):
    t = tt(sec)
    x = sum(signal.sawtooth(2 * np.pi * hz(m) * d * t + rng.uniform(0, 6)) for m in midis for d in (.994, 1, 1.006))
    env = np.minimum(1, t / .4) * np.minimum(1, (sec - t) / .4)
    return filt(x * env, "low", 900) / (len(midis) * 2)


# ---------------------------------------------------------------- the notes
# F# minor. Each bar: (sixteenth, midi, length in sixteenths)
RIFF = [
    [(0, 78, 2), (3, 78, 2), (6, 81, 2), (8, 78, 2), (10, 76, 2), (12, 73, 2), (14, 76, 2)],
    [(0, 78, 2), (3, 78, 2), (6, 81, 2), (8, 83, 3), (11, 81, 2), (14, 76, 2)],
    [(0, 74, 2), (3, 74, 2), (6, 78, 2), (8, 74, 2), (10, 73, 2), (12, 71, 2), (14, 73, 2)],
    [(0, 73, 3), (3, 76, 3), (6, 73, 2), (8, 69, 2), (10, 71, 2), (12, 73, 4)],
]
LIFT = [
    [(0, 85, 2), (3, 85, 2), (6, 83, 2), (8, 81, 2), (11, 78, 2), (14, 81, 2)],
    [(0, 83, 2), (3, 81, 2), (6, 78, 4), (10, 76, 2), (12, 78, 4)],
    [(0, 86, 2), (3, 85, 2), (6, 81, 2), (8, 78, 2), (10, 81, 2), (12, 85, 2), (14, 83, 2)],
    [(0, 85, 3), (3, 83, 3), (6, 80, 2), (8, 77, 4), (12, 73, 4)],
]
ROOTS = [30, 30, 26, 25]  # F#, F#, D, C#
CHORDS = [[54, 57, 61], [54, 57, 61], [50, 54, 57], [49, 53, 56]]

drums, low, lead, air = (np.zeros((N, 2)) for _ in range(4))
kicks = []


def put(buf, x, t, gain, pan=.5):
    i = int(t * SR)
    if i >= N:
        return
    x = x[: N - i] * gain
    buf[i:i + len(x), 0] += x * np.cos(pan * np.pi / 2) * 1.41
    buf[i:i + len(x), 1] += x * np.sin(pan * np.pi / 2) * 1.41


KICK, CLAP, HAT, OPEN = kick(), clap(), [hat(d) for d in (.014, .02, .017)], hat(.1)

bar_no = 0
for name, length in FORM:
    for i in range(length):
        t = bar_no * BAR
        k = i % 4
        full = name in ("drop", "drop2")
        last = i == length - 1

        bars = LIFT if (name == "drop" and i >= 8) or (name == "drop2" and (i // 4) % 2 == 1) else RIFF
        if name != "build" or i < 3:
            for s, m, ln in bars[k]:
                if name == "break" and s % 8 not in (0, 3):
                    continue
                shift = -12 if name in ("break", "verse") else 0
                note = cowbell(m + shift, ln * STEP)
                if name == "intro":
                    note = filt(note, "low", 500 + i * 450)
                if name == "outro":
                    note = filt(note, "low", 2600 - i * 650)
                put(lead, note, t + s * STEP, .42)
                if name == "drop2":
                    put(lead, cowbell(m - 12, ln * STEP), t + s * STEP, .2, .3)

        if name in ("intro", "break", "verse", "outro", "build") or name == "drop2":
            put(air, pad(CHORDS[k], BAR), t, .16 if not full else .08)

        if full or (name == "verse"):
            for s in ([0, 3, 6, 8, 11, 14] if full else [0, 10]):
                put(drums, KICK, t + s * STEP, .9)
                kicks.append(t + s * STEP)
            for s in (4, 12):
                put(drums, CLAP, t + s * STEP, .55)
            for s in range(0, 16, 1 if full else 2):
                put(drums, HAT[s % 3], t + s * STEP, .2 if s % 2 == 0 else .11, .62)
            if full:
                for s in (2, 6, 10, 14):
                    put(drums, OPEN, t + s * STEP, .11, .38)
                if k == 3:  # triplet roll
                    for r in range(6):
                        put(drums, HAT[r % 3], t + 14 * STEP + r * STEP / 3, .12 + r * .025, .62)
            r = ROOTS[k]
            put(low, bass(r, 3 * STEP), t, .62)
            put(low, bass(r, 3 * STEP), t + 3 * STEP, .56)
            put(low, bass(r, 5 * STEP), t + 6 * STEP, .58)
            put(low, bass(r, 5 * STEP, 12 if k == 3 else 0), t + 11 * STEP, .58)

        if name == "build":
            every = [4, 2, 1, 1][i]
            for s in range(0, 16 if not last else 12, every):
                put(drums, CLAP, t + s * STEP, .15 + i * .1 + s * .008)
            n = int(BAR * SR)
            ramp = np.linspace(i / 4, (i + 1) / 4, n) ** 2
            noise = filt(rng.standard_normal(n), "high", 1800) * ramp
            if last:
                noise[int(12 * STEP * SR):] = 0  # a breath of silence before the drop
            put(drums, noise, t, .16)
        if i == 0 and full:  # impact
            put(drums, hat(.6), t, .4)
            put(low, bass(30, BAR, -12), t, .35)
        bar_no += 1

# ---------------------------------------------------------------- mix
duck = np.zeros(N)
shape = np.exp(-tt(.3) / .08)
for at in kicks:
    i = int(at * SR)
    seg = shape[: N - i]
    duck[i:i + len(seg)] = np.maximum(duck[i:i + len(seg)], seg)
duck = filt(duck, "low", 150, 1)[:, None]

# tunnel reverb and echo on the bells and pad
n = int(1.6 * SR)
ir = filt(rng.standard_normal((n, 2)), "band", [400, 6000]) * np.exp(-6.9 * tt(1.6) / 1.6)[:, None]
ir /= np.sqrt((ir ** 2).sum(axis=0))
send = lead * .3 + air * .5
wet = np.stack([signal.oaconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
d = int(3 * STEP * SR)
for rep, g in enumerate((.28, .14, .06), 1):
    wet[rep * d:] += filt(lead[: N - rep * d, ::-1 if rep % 2 else 1], "low", 3000) * g

mix = (lead * (1 - .35 * duck) + air * (1 - .6 * duck) + wet * .5
       + low * .6 * (1 - .7 * duck) + drums * .8)
mix = filt(mix, "high", 30)
mix += filt(mix, "high", 5000) * .15
# the phonk crunch: push hard into a clipper
mix *= 1 / np.percentile(np.abs(mix[::3]), 99)
mix = drive(mix, 1.6)
mix[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None]
mix = filt(mix, "low", 15000)
mix *= .87 / np.abs(mix).max()

tmp = os.path.join(tempfile.mkdtemp(), "m.wav")
sf.write(tmp, mix.astype(np.float32), SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nightshift.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-b:a", "256k",
                "-metadata", "title=Nightshift", out], check=True)
os.remove(tmp)
t = 0
for name, length in FORM:
    print(name, f"{int(t // 60)}:{int(t % 60):02d}")
    t += length * BAR
print(f"{N / SR:.0f}s")
