"""Render afterglow.mp3: an instrumental 2020s-style pop song.

Needs: fluidsynth, musescore-general-soundfont, ffmpeg, numpy, scipy, soundfile.
"""
import os
import struct
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

SR = 44100
BPM = 102
BEAT = 60 / BPM
BAR = 4 * BEAT
SF = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
rng = np.random.default_rng(2024)
TMP = tempfile.mkdtemp()

# ---------------------------------------------------------------- harmony and melody
CHORDS = {  # bass, voicing
    "Am7": (33, [57, 60, 64, 67]), "Fmaj7": (29, [57, 60, 64, 65]), "Cmaj7": (36, [55, 59, 60, 64]),
    "G": (31, [55, 59, 62, 69]), "Dm7": (38, [57, 60, 62, 65]), "Em7": (28, [55, 59, 62, 64]),
}
PITCH = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def line(text):
    out = []
    for item in text.split():
        n, b = item.split(":")
        out.append((None if n == "r" else 12 * (int(n[-1]) + 1) + PITCH[n[0]], float(b)))
    assert sum(b for _, b in out) == 4, text
    return out


VERSE = [line(x) for x in [
    "A4:.5 C5:.5 E5:.5 r:.5 E5:.5 D5:.5 C5:1", "r:.5 A4:.5 C5:.5 C5:.5 D5:1 C5:1",
    "E4:.5 G4:.5 C5:.5 r:.5 C5:.5 B4:.5 G4:1", "r:.5 G4:.5 B4:.5 B4:.5 A4:1 G4:1"]]
PRE = [line(x) for x in ["C5:2 D5:2", "D5:2 E5:2", "E5:1 E5:1 F5:1 F5:1", "G5:2.5 r:1.5"]]
HOOK = [line(x) for x in [
    "E5:.75 E5:.75 D5:.5 C5:1 r:1", "D5:.75 D5:.75 C5:.5 D5:.5 E5:1.5",
    "E5:.75 E5:.75 D5:.5 C5:1 A4:1", "B4:1.5 G4:.5 r:2",
    "E5:.75 E5:.75 G5:.5 A5:1 r:1", "G5:.75 G5:.75 E5:.5 D5:.5 E5:1.5",
    "C5:.75 D5:.75 E5:.5 D5:1 C5:1", "B4:1 A4:3"]]
V_CH, P_CH, H_CH = ["Am7", "Fmaj7", "Cmaj7", "G"], ["Dm7", "Em7", "Fmaj7", "G"], ["Fmaj7", "G", "Am7", "Em7"]

FORM = [("intro", 4), ("verse", 8), ("pre", 4), ("chorus", 8), ("verse2", 8), ("pre", 4),
        ("chorus", 8), ("bridge", 8), ("drop", 4), ("final", 8), ("outro", 4)]
TOTAL = sum(n for _, n in FORM)
DUR = TOTAL * BAR + 5
N = int(DUR * SR)

# ---------------------------------------------------------------- drums and bass


def filt(x, kind, hz, order=2):
    return signal.sosfilt(signal.butter(order, hz, kind, fs=SR, output="sos"), x, axis=0)


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def kick():
    t = tt(.35)
    freq = 47 + 110 * np.exp(-t / .028)
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t / .13)
    click = filt(rng.standard_normal(len(t)), "high", 2000) * np.exp(-t / .003) * .25
    return np.tanh((body + click) * 1.8) / .95


def clap():
    t = tt(.4)
    env = sum(np.where(t >= d, np.exp(-(t - d) / .008), 0) for d in (0, .011, .022))
    env += np.where(t >= .03, np.exp(-(t - .03) / .09), 0)
    x = filt(rng.standard_normal(len(t)), "band", [900, 4500]) * env
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05)
    return (x / np.abs(x).max() + body * .35) * .8


def hat(decay):
    t = tt(decay * 5)
    x = filt(rng.standard_normal(len(t)), "high", 7500, 4) * np.exp(-t / decay)
    return x / np.abs(x).max()


def bass808(midi, sec, slide_from=None):
    t = tt(sec)
    f = 440 * 2 ** ((midi - 69) / 12) * np.ones(len(t))
    if slide_from:
        f += (440 * 2 ** ((slide_from - 69) / 12) - f) * np.exp(-t / .05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / .006) * np.exp(-t / 1.4) * np.minimum(1, (sec - t) / .03)
    return np.tanh(2.2 * np.sin(ph) * env) * .8  # saturation lets small speakers hear it


drums, low = np.zeros((N, 2)), np.zeros((N, 2))
kicks = []


def put(buf, x, t, gain, pan=.5):
    i = int(t * SR)
    x = x[: N - i] * gain
    buf[i:i + len(x), 0] += x * np.cos(pan * np.pi / 2) * 1.41
    buf[i:i + len(x), 1] += x * np.sin(pan * np.pi / 2) * 1.41


KICK, CLAP, HAT, OPEN = kick(), clap(), [hat(d) for d in (.016, .022, .019)], hat(.12)

# ---------------------------------------------------------------- arrangement
# name: (program, level dB, pan, reverb, delay, ducking)
INSTRUMENTS = {
    "keys": (4, -18, .45, .25, 0, .55), "pad": (89, -28, .5, .5, 0, .7),
    "strings": (48, -25, .55, .5, 0, .5), "guitar": (27, -22, .72, .3, .25, .3),
    "pluck": (24, -19, .28, .3, .2, .2), "lead": (53, -18, .5, .35, .22, .15),
    "double": (4, -23, .6, .4, .3, .15),
}
notes = {k: [] for k in INSTRUMENTS}


def note(inst, t, dur, pitch, vel):
    t = max(0, t + rng.normal(0, .004))
    notes[inst].append((t, t + dur, int(pitch), int(np.clip(vel + rng.integers(-4, 5), 1, 127))))


bar_no = 0
prev_bass = None
for name, length in FORM:
    chorus = name in ("chorus", "final")
    for i in range(length):
        t = bar_no * BAR
        if name in ("verse", "verse2", "intro", "outro"):
            chord = V_CH[i % 4]
        elif name == "pre":
            chord = P_CH[i % 4]
        elif name == "bridge":
            chord = ["Dm7", "Am7", "Fmaj7", "G"][i % 4]
        else:
            chord = H_CH[i % 4]
        root, voicing = CHORDS[chord]
        last = i == length - 1

        # keys
        if chorus or name == "drop":
            for at, d in [(0, 1.4), (1.5, 1), (2.5, 1.4)]:
                for p in voicing:
                    note("keys", t + at * BEAT, d * BEAT, p, 76)
        else:
            for k, p in enumerate(voicing):
                note("keys", t + k * .025, BAR * .95, p, 58)
        if chorus or name in ("pre", "bridge"):
            for p in voicing:
                note("pad", t, BAR, p, 60)
        if name in ("final", "bridge") or (name == "chorus" and bar_no > 30):
            for p in voicing[-2:]:
                note("strings", t, BAR, p + 12, 58 + (i * 5 if name == "bridge" else 10))
        # guitar arpeggio
        if name in ("intro", "verse2", "outro", "bridge") or chorus:
            order = [0, 2, 3, 1, 2, 3, 1, 2]
            for k in range(8):
                if chorus and k % 2 == 0:
                    continue
                note("guitar", t + k * BEAT / 2, BEAT * .45, voicing[order[k]] + 12, 60 + (k % 4 == 0) * 10)

        # melody
        melody, octave = None, 0
        if name in ("verse", "verse2"):
            melody, inst = VERSE[i % 4], "pluck"
        elif name == "pre":
            melody, inst = PRE[i % 4], "lead"
        elif chorus:
            melody, inst = HOOK[i], "lead"
        elif name == "bridge" and i % 2 == 0:
            melody, inst = PRE[(i // 2) % 4], "lead"
            octave = -12
        elif name == "drop":
            melody, inst = HOOK[i], "pluck"
        elif name == "intro" and i >= 2:
            melody, inst = HOOK[i - 2], "double"
        elif name == "outro" and i < 2:
            melody, inst = HOOK[i], "double"
        if melody:
            x = 0
            for p, b in melody:
                if p:
                    at = t + x * BEAT
                    note(inst, at, b * BEAT * .96, p + octave, 88 if chorus else 76)
                    if chorus:
                        note("pluck", at, b * BEAT * .8, p, 80)
                        note("double", at, b * BEAT * .9, p + (12 if name == "final" else -12), 60)
                x += b

        # rhythm section
        beat_on = name in ("verse", "verse2", "pre") or chorus
        build = name == "pre" and last
        if beat_on and not build:
            hits = [0, 2] if name == "pre" else [0, 1.75, 2.5] if not chorus else [0, 1, 2, 3]
            if name == "verse" and i < 4:
                hits = [0, 2.5]
            for b in hits:
                put(drums, KICK, t + b * BEAT, .85)
                kicks.append(t + b * BEAT)
            for b in (1, 3):
                put(drums, CLAP, t + b * BEAT, .5 if chorus else .34)
            steps = 16 if chorus else 8
            for k in range(steps):
                accent = 1 if k % (steps // 4) == 0 else .55
                put(drums, HAT[k % 3], t + k * BAR / steps + (BEAT * .03 if k % 2 else 0),
                    .17 * accent * rng.uniform(.8, 1.1), .62)
            if chorus:
                for b in (.5, 1.5, 2.5, 3.5):
                    put(drums, OPEN, t + b * BEAT, .07, .38)
            elif i % 4 == 3:  # trap roll
                for k in range(6):
                    put(drums, HAT[k % 3], t + 3.5 * BEAT + k * BEAT / 12, .07 + k * .018, .62)
        if build:
            for k in range(16):
                put(drums, CLAP, t + k * BEAT / 4, .06 + k * .022) if k < 14 else None
        if beat_on and not build and not (name == "verse" and i < 4):
            if chorus:
                for at, d in [(0, 1.5), (1.5, 1), (2.5, 1.5)]:
                    put(low, bass808(root, d * BEAT * .95, prev_bass if at == 0 else None), t + at * BEAT, .5)
            else:
                put(low, bass808(root, 2.4 * BEAT, prev_bass), t, .45)
                put(low, bass808(root, 1.4 * BEAT), t + 2.5 * BEAT, .42)
            prev_bass = root
        if name == "drop" and last:
            for k in range(8):
                put(drums, CLAP, t + 2 * BEAT + k * BEAT / 4, .08 + k * .05)
        # riser and crash at the joins
        if last and name in ("pre", "bridge", "drop"):
            n = int(BAR * SR)
            rise = filt(rng.standard_normal(n), "high", 2500) * np.linspace(0, 1, n) ** 3
            put(drums, rise, t, .07)
        if i == 0 and (chorus or name == "bridge"):
            put(drums, hat(.55), t, .22)
        bar_no += 1

end = bar_no * BAR
for p in CHORDS["Am7"][1]:
    note("keys", end, 4, p, 64)
    note("guitar", end + (p % 5) * .04, 4, p + 12, 56)


# ---------------------------------------------------------------- rendering
def vlq(v):
    out = [v & 0x7F]
    while v > 0x7F:
        v >>= 7
        out.append((v & 0x7F) | 0x80)
    return bytes(reversed(out))


def render(name):
    by_pitch, msgs = {}, []
    for a, b, p, v in sorted(notes[name]):
        by_pitch.setdefault(p, []).append((a, b, v))
    for p, played in by_pitch.items():
        for i, (a, b, v) in enumerate(played):
            if i + 1 < len(played):
                b = min(b, played[i + 1][0] - .004)
            if b > a:
                msgs.append((int(a * 1000), 1, bytes([0x90, p, v])))
                msgs.append((int(b * 1000), 0, bytes([0x80, p, 0])))
    track = bytearray(b"\x00\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))
    track += b"\x00" + bytes([0xC0, INSTRUMENTS[name][0]])
    last = 0
    for tick, _, data in sorted(msgs):
        track += vlq(tick - last) + data
        last = tick
    track += vlq(3000) + b"\xff\x2f\x00"
    mid, wav = f"{TMP}/{name}.mid", f"{TMP}/{name}.wav"
    with open(mid, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(track)) + track)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-R", "0", "-C", "0", "-r", str(SR),
                    "-O", "float", "-F", wav, SF, mid], check=True, stdout=subprocess.DEVNULL)
    x = sf.read(wav, dtype="float32")[0]
    out = np.zeros((N, 2))
    out[:min(N, len(x))] = x[:N]
    return out


# sidechain: everything melodic dips when the kick lands
duck = np.zeros(N)
shape = np.exp(-tt(.4) / .11)
for k in kicks:
    i = int(k * SR)
    seg = shape[: N - i]
    duck[i:i + len(seg)] = np.maximum(duck[i:i + len(seg)], seg)
duck = filt(duck, "low", 120, 1)

mix, verb, echo = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
for name, (_, db, pan, rv, dl, dk) in INSTRUMENTS.items():
    x = render(name)
    m = x.mean(axis=1)
    r = np.sqrt(np.mean(m[: N // SR * SR].reshape(-1, SR) ** 2, axis=1))
    x *= 10 ** (db / 20) / np.percentile(r[r > 1e-4], 80)
    x *= np.array([np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]) * 1.41
    x = filt(x, "high", 140) * (1 - dk * duck)[:, None]
    mix += x
    verb += x * rv
    echo += x * dl

d = int(BEAT * .75 * SR)  # dotted-eighth ping-pong echo
for k, g in enumerate((.5, .3, .18, .1), 1):
    mix[k * d:] += filt(echo[: N - k * d, ::-1 if k % 2 else 1], "low", 3500) * g
n = int(1.8 * SR)
ir = filt(rng.standard_normal((n, 2)), "band", [300, 8000]) * np.exp(-6.9 * tt(1.8) / 1.8)[:, None]
ir /= np.sqrt((ir ** 2).sum(axis=0))
verb += filt(drums, "high", 500) * .1
mix += np.stack([signal.oaconvolve(verb[:, k], ir[:, k])[:N] for k in range(2)], 1) * .5
mix += drums * .75 + low * (.42 * (1 - .6 * duck))[:, None]

# master: gentle glue, brighter top, soft limiting
mix = filt(mix, "high", 28)
mix += filt(mix, "high", 6000) * .25
mix *= .62 / np.percentile(np.abs(mix[::3]), 99.5)
mix = np.tanh(mix * 1.15)
mix[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None]
mix *= .88 / np.abs(mix).max()

master = f"{TMP}/master.wav"
sf.write(master, mix.astype(np.float32), SR, subtype="FLOAT")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "afterglow.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-b:a", "256k",
                "-metadata", "title=Afterglow", out], check=True)
os.remove(master)
t0, marks = 0, []
for name, length in FORM:
    marks.append(f"{name} {int(t0 // 60)}:{int(t0 % 60):02d}")
    t0 += length * BAR
print("wrote", out, f"{DUR:.0f}s", marks)
